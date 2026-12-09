# TAAT Care V2 contributor guide

## Project objectives and scope

TAAT Care V2 is a robotics and AI companion project. Its goal is to provide natural English and Tamil conversations, show the assistant's state through an animated face, and integrate the assistant with a Raspberry Pi and ESP32-based rover. The immediate priority is to finish essential voice testing and prepare the `feature/voice-intelligence` checkpoint for approval. Keep typed mode as the default. Raspberry Pi, facial dashboard, and rover integration are deferred until class. Voice optimization and advanced voice-triggered interruption stay in the roadmap.

The project includes:

- English and Tamil voice conversations, automatic language detection and switching, the “Hey TAAT” wake phrase, standby and automatic reactivation, and typed and voice modes in `main.py`.
- Local Ollama intelligence, conversation memory, sentence-by-sentence response streaming, and natural text-to-speech output.
- Voice activity detection and noise filtering, natural interruption when the user speaks over a reply, faster responses, and more accurate transcription.
- An animated facial expression dashboard with Standby, Listening, Thinking, Speaking, Happy, and Concerned states or expressions. It also needs automatic blinking, eye movement, mouth animation during playback, live conversation display, text input, and fullscreen display. Drive it from real app events. Keep rendering and UI state on the UI thread or event loop and exchange events with voice workers through a queue or another nonblocking interface.
- Raspberry Pi 4 deployment, ESP32 and rover integration, and final system integration and testing. The Pi coordinates the application. The ESP32 independently controls the motors and enforces safety. Keep LLM output outside the motor and GPIO control path.

Facial expressions remain part of the standard dashboard. Abigayil's reviewed face-recognition prototype may run in the opt-in Windows integration. Use consent-based profiles stored locally, show generic greetings for uncertain or multiple faces, and keep recognition separate from rover control. Verify camera and secure storage compatibility before enabling vision on the Pi.

Keep each change within the documented project scope and the task the user approved. Use `PROJECT_PROGRESS.md` for feature status, evidence, and the roadmap. Protect other team members’ modules and in-progress changes. Discuss any required change to another team member’s area with the user before editing it. Additional languages and capabilities beyond this scope require approval.

## Architecture and technologies

- `main.py` starts typed mode by default and loads the modular voice launcher with `--voice`. `intelligence/ollama_service.py` handles typed Ollama requests, and `intelligence/conversation_memory.py` stores a limited number of recent exchanges. `config.py` defines application, model, microphone, wake, and voice settings and loads local environment configuration.
- `taat_voice_assistant.py` is the modular voice launcher for “Hey TAAT,” standby, and active conversation. `audio/recording.py` uses SoundDevice and Silero VAD to record speech. `speech/recognition.py` uses Faster Whisper to transcribe it, and `intelligence/voice_response.py` streams Ollama replies. `speech/streaming.py` queues sentences for playback and saves completed exchanges.
- `speech/synthesis.py` uses Piper for offline English and Edge TTS with `ta-LK-SaranyaNeural` for online Sri Lankan Tamil. Miniaudio decodes Tamil audio for playback. `full_voice_conversation_test.py` remains the reference prototype, and `taat_wake_word.py` is a separate English-only implementation.
- `audio/` also contains NumPy and SciPy audio processing, speaker-reference delay compensation, and SpeexDSP echo cancellation. The live conversation path and the echo cancellation pipeline currently have different audio input requirements. `tests/` contains coverage for these audio components.
- `dashboard/` has starter directories. The animated dashboard, Raspberry Pi deployment, and ESP32 rover connection are planned milestones.

## Development and coding standards

- Before changing code, inspect Git status, existing source, its callers, and relevant tests. Use the current working tree and preserve existing uncommitted work.
- Preserve existing working functionality, including typed commands and memory, English and Tamil recognition and playback, and cancellation behavior. Reuse existing code where it fits. Make small, readable changes and verify them through the normal entry point.
- Keep basic typed startup independent of voice models, microphone access, and online speech dependencies. Keep voice settings centralized as integration proceeds.
- Explain each implementation in beginner-friendly English. Describe what changed, why it matters, and how it was verified. Label source findings, reported test results, and assumptions clearly.
- Run focused checks that cover the change. For manual tests, give the exact launch command, test one behavior at a time, state the expected result, and record the tester's actual observations before marking it passed. Avoid repeating previous tests without a reason. Use the existing environment and models. Get approval before reinstalling dependencies or downloading models.
- Protect credentials and environment secrets. Keep `.env` contents, tokens, keys, private conversation data, and recordings out of tool output, documentation, and Git.
- Prepare Git checkpoints at meaningful milestones. Review the intended files and test evidence, then record the branch and commit hash once the checkpoint exists. Never commit, push, merge, or switch branches without explicit user approval.
- Integrate teammate implementations through reviewed GitHub pull requests. Keep the voice checkpoint on `feature/voice-intelligence` until a merge is explicitly approved.
- On Raspberry Pi, verify the OS, CPU architecture, Python environment and Linux dependencies, microphone and speaker, local model assets, Ollama endpoint, and both speech paths. Confirm the required packages on the target before treating a Windows setup or lockfile as portable.
- The deployment target is a Raspberry Pi 4 with a 3.5-inch display marked 480 × 320, XPT2046 resistive touch, and a 26-pin GPIO connector. Treat SPI as likely until verified. Keep the desktop layout and test 480 × 320 on Windows. On the Pi, verify the LCD controller, driver compatibility, effective resolution, landscape orientation, touch calibration, Tamil rendering, and fullscreen exit. Keep compact motion updates limited to frames that change.
- Inspect teammate branches and existing implementations before creating or integrating dashboard or rover code. Verify power, wiring, emergency stop, motor disable on startup or faults, and watchdog behavior with motors disabled before any movement test. Obtain the original Phase 5.1–5.9 checklist and audit against its actual wording.
- Update `PROJECT_PROGRESS.md` after every completed task. Record what changed, the verification performed and its result, any remaining limitations, and the next step. Track actual development and test time for each remaining task when observed. Keep effort separate from test timings such as response speed. Leave dates and durations unspecified when evidence is unavailable.
