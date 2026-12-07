# TAAT Care V2 project progress

## Milestone status

Voice Intelligence PR #1 and Dharmini's Facial Dashboard PR #2 are merged into `develop`. The Windows voice checkpoint confirmed typed mode, English voice, and Tamil voice routing on retry. Tamil recognition and answer quality remain limitations. The integrated dashboard is ready for a live bilingual microphone check before Raspberry Pi deployment. Facial expression generation stays in scope. Facial recognition and camera-based personal identification are excluded.

## Current Git state

- Integration work is on `feature/voice-dashboard-integration`. The starting working tree was clean. This branch, local `develop`, and `origin/develop` all pointed to `a633afa`, the PR #2 merge commit. The earlier PR #1 merge `4754e5a` is in its history.
- The prior voice experiments remain in the existing stash. The user approved the eight-file integration checkpoint for `feature/voice-dashboard-integration`. The pull request target is `develop`.

## December 7 integration readiness

| Area | Verified in this inspection | Blocker or next check |
| --- | --- | --- |
| Voice checkpoint | The accepted voice modules and launcher are available in `develop` through PR #1. | Keep generated files, local models, private data, and unrelated prototype snapshots out of the integration checkpoint. |
| Raspberry Pi 4 | The modular path uses SoundDevice and does not import the older Windows-only playback API. The project has a Windows lockfile but no verified Linux environment or deployment script. | Confirm Pi OS release, 64-bit userspace and CPU architecture, Python version, memory, and audio hardware. Use a Linux virtual environment and verify the selected ARM64 packages, including SoundDevice with system PortAudio, Faster Whisper/CTranslate2/PyAV, Piper, Edge TTS and miniaudio. |
| Assets and services | The Windows workspace has the Piper ONNX model and companion JSON. Whisper starts with `local_files_only=True`. The modular launcher keeps the Tamil prompt when local examples are unavailable or invalid. The Ollama base URL defaults to loopback. | When Pi work resumes, provision or verify Whisper assets and the Piper model plus JSON outside Git. Verify the configured Ollama model at `/api/tags` and with a real reply, choose a Pi or reachable LAN host, and confirm outbound access for online Saranya synthesis. |
| Facial dashboard | Dharmini's implementation is available under `facial_dashboard/` through PR #2. The integrated dashboard runs the voice worker separately from Tk and receives lifecycle and transcript events through a queue. | Verify the face, conversation panel, and microphone together in a live English and Tamil session. |
| Rover and original Phase 5 checklist | No rover firmware, wiring diagram, Pi-to-ESP32 implementation, or numbered Phase 5.1–5.9 checklist was found in the inspected materials. Individual task completion remains unverified. | Obtain the task list, source, board and motor driver models, wiring and power details, and protocol definition. Verify emergency stop, startup motor disable, and the watchdog before powered movement. |

The dashboard acceptance list includes Standby, Listening, Thinking, Speaking, Happy, Concerned, automatic blinking, eye movement, mouth animation tied to actual playback, live English and Tamil conversation display, text input, and fullscreen display. Use explicit app events for state changes and queue text input to the conversation path. Facial recognition and camera-based personal identification remain out of scope.

The Pi coordinates the application and a dedicated, validated rover interface. The ESP32 owns motor control and safety independently. Keep LLM output outside the motor and GPIO control path. Before considering movement, verify the rated power and actual wiring, emergency stop, disabled outputs on startup and reset, and a watchdog that stops on stale commands or link loss. Start interface testing with motors disabled. The transport, message format, acknowledgment behavior, and timeout values remain unverified.

## Existing features confirmed in source

- `main.py` defaults to the typed app. It checks Ollama for the configured model, keeps up to ten recent exchanges, and supports `clear` and `exit`. `--voice` loads the standalone voice launcher, and `--dashboard` starts the voice launcher with the facial expression dashboard.
- The voice prototype uses microphone capture and Silero voice activity detection to start recording when it hears speech and stop after silence. Faster Whisper uses automatic language detection by default and supports a language override. It logs the detected language and confidence.
- The reference voice prototype keeps up to five exchanges and speaks a complete reply. The modular voice launcher uses `ConversationMemory` with the same five-exchange limit and streams replies into a queue for sentence-by-sentence playback. Both voice paths use a multilingual Ollama prompt and add up to four local examples for Tamil-script input.
- Playback stops when it receives a cancellation signal. The modular streaming helper discards pending speech and leaves prior conversation history intact when cancelled.
- `taat_voice_assistant.py` now uses `audio/recording.py` for capture, `speech/recognition.py` for transcription, `speech/synthesis.py` for bilingual playback, `intelligence/voice_response.py` for streamed replies, and `speech/streaming.py` to queue sentences and store completed replies. Model loading occurs when the voice launcher starts. The typed app and reference prototype are unchanged.
- The voice launcher keeps the existing “Hey TAAT” phrase matching, greeting, standby commands, memory-clear commands, and 30-second active listening timeout. Its wake loop uses English-only transcription. Active conversation retains automatic language detection by default.
- The separate audio pipeline provides stateful resampling, audio delay alignment, and echo cancellation. The repository contains unit and integration tests for these audio components.

## English and Tamil voice architecture

| Stage | English | Tamil |
| --- | --- | --- |
| Listen and transcribe | SoundDevice captures the microphone, Silero detects speech, and Faster Whisper transcribes with automatic language detection by default. | The same recorder and recognizer handle Tamil speech. |
| Generate the reply | Ollama receives the multilingual prompt and recent voice history. | Tamil-script input also receives Sri Lankan Tamil style guidance and examples from the local JSON file. |
| Synthesize and play | Offline Piper uses `en_US-lessac-medium.onnx` and produces WAV audio for SoundDevice playback. | A reply containing Tamil script goes to online Edge TTS with `ta-LK-SaranyaNeural`. `miniaudio` decodes the MP3 to mono 24 kHz WAV audio for SoundDevice playback. |

The untracked `audio/multilingual_tts.py` is an alternate implementation. It uses PyAV and maps Tamil to `ta-LK-KumarNeural` and Sinhala to `si-LK-SameeraNeural`. The current prototype uses the Saranya path described above. Keep that path as the integration baseline.

## Test evidence and performance

### Voice and dashboard integration

- The original standalone dashboard opened and ran its Tk event loop. The original standalone voice launcher initialized the installed Silero VAD, Whisper Base, and Piper models and then exited at a controlled break before microphone input.
- The integrated Tk window passed a scripted check with mocked microphone, Ollama, and audio output. It covered “Hey TAAT,” English and Tamil transcripts, sentence order, standby, queued dashboard text input with shared memory, recovery from a failed reply, and shutdown. The test verified that Tk updates ran on the UI thread.
- Focused checks verified the default typed CLI and `--voice` dispatch. For both Piper and Saranya routing, the playback event started when the first PCM audio block was submitted and stopped when the mocked output stream closed.
- Live dashboard smoke tests sent typed English and Tamil prompts to local Ollama. Both replies appeared in the panel, played through SoundDevice, and returned the face to listening. For English, Ollama took 26.10 s to first token and 26.32 s total, and Piper synthesis took 2.39 s. For Tamil, Ollama took 18.69 s to first token and 20.82 s total, and Saranya synthesized two chunks in 5.50 s and 2.33 s. The integrated live microphone check still needs a user to speak the wake phrase and both languages.
- The user approved the dashboard behavior in live use and reported poor Tamil speech capture. The supplied automatic-mode log showed an English classification at 61.72% and a repetitive English transcript. It did not establish whether the microphone clipped the original speech. Added a dashboard Speech input selector for Auto, English, and Tamil so the user can compare the same Tamil utterance in Auto and Tamil mode. The selected language applies to conversation transcription, and the wake phrase still uses English. The existing model, microphone settings, and VAD thresholds were retained.
- A real Tk selector check with a simulated recognizer verified switching from Auto to Tamil and back, and confirmed that the standalone voice setting and English wake configuration are preserved. Ctrl+C now uses the dashboard's normal shutdown path. Live Tamil transcription with the new selector remains to be verified.
- On Windows, run `.\.venv\Scripts\python.exe -X utf8 .\main.py --dashboard` for the integrated app. Set `$env:TAAT_STT_LANGUAGE = "auto"` first if the terminal has a language override. Use F11 for fullscreen and Esc to leave fullscreen or close the window. The standalone dashboard remains available through `python -m facial_dashboard.dashboard`.

- **Project-reported successes:** Automatic recording, voice activity detection, Faster Whisper recognition, English and Tamil language detection, Tamil AI replies, offline English Piper speech, and Sri Lankan Tamil audio generation and playback. Cancellation was reported as implemented in the prototype. The notes give no measured cancellation latency or integrated voice interruption result.
- **Confirmed during inspection:** The code paths above are present. Local Piper model and configuration files and generated Tamil audio files were present. The audio files were neither played nor regenerated during this task.
- **Stage-one checks passed:** The six changed Python files and `main.py` passed syntax and import checks using the existing virtual environment. Edge TTS and miniaudio imports passed. Mocked checks covered wake phrase matching, wake versus conversation transcription settings, Tamil voice routing, ordered sentence playback, and five-turn memory behavior for both completed and cancelled replies.
- **Live verification:** The user ran the modular launcher on their system and supplied terminal screenshots and listening observations. The future `main.py` voice mode, interruption by speaking over a reply, and the separate echo cancellation pipeline were outside this live test.
- **Configured timing:** The recorder uses roughly 200 ms input blocks by default, requires 0.4 seconds to confirm speech, stops after 1 second of silence, and limits recordings to 30 seconds. The voice launcher waits 30 seconds for speech to begin during active listening. Playback uses roughly 20 ms blocks. These are code settings rather than benchmark results.

### Voice checkpoint verification

- Syntax checks passed for `main.py` and `intelligence/voice_response.py`. Mocked CLI checks passed for typed startup, history, `clear`, `exit`, `--help`, and dispatch to the voice launcher. The typed path did not import the voice launcher in those checks.
- Mocked Tamil checks passed for missing files, invalid JSON, invalid example structure, and the existing four-example limit. A simulated Ollama stream confirmed that the built-in Sri Lankan Tamil prompt and sentence callback still work when the file is missing. The test ran with UTF-8 output so redirected Windows output could display Tamil.
- **Typed live check passed.** The default `main.py` launch connected to Ollama, answered a simple arithmetic question correctly, confirmed `clear`, and returned to PowerShell after `exit`.
- **English voice live check passed with `--voice`.** The wake phrase was recognized in 1.81 s. The English question transcribed in 3.07 s, Ollama returned its first token after 15.99 s and finished in 16.82 s, and Piper completed playback. Listening resumed and the idle timeout returned the app to standby.
- **Tamil voice routing worked on retry. Tamil answer quality did not pass.** With automatic detection enabled, the first Tamil attempt was labeled Malayalam (`ml`) at 31.88% confidence in 3.14 s. Ollama guessed Sinhala from the resulting Latin-script transcript and replied in English. The retry was labeled Tamil (`ta`) at 61.52% confidence in 3.40 s. Saranya played the first chunk and started the next. Ollama took 18.52 s to the first token and 22.67 s to finish. The displayed synthesis times were 4.71 s and 1.47 s. The user flagged that the answer assumed meaning instead of clarifying. The screenshot does not show completion of the entire reply or confirm a correct answer. This live run used the local examples file. The missing-file case was covered by the focused check above.
- Implementation and focused verification took about 2 minutes 10 seconds of elapsed time from the initial inspection to the recorded checks, including the test-run approval step. Total live testing time was not measured. No standalone benchmarks were repeated.

### Stage 1 live regression results

Initial English attempts produced Tamil because the effective `TAAT_STT_LANGUAGE` setting was `ta`. The live tests continued with `auto` set for that launch, with no project configuration change.

| Check | Result | Evidence |
| --- | --- | --- |
| Wake phrase | Passed | Whisper captured “Hey TAAT,” Piper reported the greeting complete, and active listening opened. Transcription took 1.76 s and greeting synthesis took 0.69 s on the first recorded wake. |
| English conversation | Passed with `auto` | The user confirmed English speech. Piper completed playback and TAAT returned to listening. One English reply took 21.76 s for full AI text generation. |
| Tamil conversation | Passed with `auto` | Whisper detected `ta` at 68.93% confidence, Saranya played the response, and the user confirmed Tamil speech. |
| Automatic language switching | Passed with a transcript issue | In the same `auto` process, the launcher switched from Tamil to English and selected Piper. Whisper detected English at 86.34% confidence and captured only part of the question. |
| Conversation memory | Passed on retry | The first prompt and follow-up had recognition problems. In the retry, TAAT correctly recalled the supplied favorite color without the follow-up repeating it. The stored count reached and stayed at five. |
| Sentence streaming | Passed with a playback defect | Piper began speaking before Ollama finished the reply and played multiple queued chunks. The user heard Markdown asterisks read aloud. |
| Standby and reactivation | Passed | The log showed “Go to sleep,” farewell playback, standby, and a subsequent “Hey TAAT” with the greeting. A later active turn completed, and the idle timeout returned the launcher to standby. |
| Response time | Partially measured | Terminal logs show transcription, first token, full AI generation, and synthesis. Actual time from the end of speech to first audible audio and to playback completion was not reported. |

Selected measurements from the live launcher, in seconds. Synthesis values are for individual spoken chunks and can overlap with AI generation.

| Sample | Transcription | First Ollama token | Full AI reply | Speech synthesis |
| --- | ---: | ---: | ---: | ---: |
| Tamil conversation | 3.66 | 19.71 | 23.66 | 2.47 |
| English turn after Tamil | 3.40 | 5.22 | 9.82 | 0.97 |
| English streamed list | 3.31 | 15.30 | 30.59 | 2.35, 1.52, 0.06, 0.74, 0.10, 0.71 |
| Final timing sample, detected `ta` at 24.58% | 3.21 | 21.47 | 23.90 | 1.98, 1.59 |

### Historical Tamil manual test

These results were observed during the prior ChatGPT development conversation and supplied in the project handoff. They are from a historical manual test. No new test was run to obtain them.

| Observation | Result |
| --- | --- |
| Detected language | `ta` |
| Language detection confidence | 100% |
| Recording duration | 3.80 seconds |
| Transcription time | 2.05 seconds |
| Ollama time to first token | 20.45 seconds |
| Total AI response time | 22.99 seconds |
| Tamil speech generation | 1.59 seconds |
| Total response time including playback | 29.68 seconds |
| Stored conversation turns | 5 |
| Voice engine | Sri Lankan Tamil - Saranya |
| Playback | Completed successfully |
| Automatic return to listening | Completed successfully |

## Known issues and limitations

- The `main.py --voice` entry point passed focused checks and started the launcher in the live test. The separate reference prototype still begins listening immediately and retains its original behavior.
- The modular transcription function accepts `wake_mode=True`, and “Hey TAAT” worked in the live launcher. The README still describes the earlier “Hey Jarvis” setup.
- Automatic recognition occasionally clipped words or selected another language. One sample was labeled Malayalam (`ml`) at 61.05% with no visible transcript and 34.05 s of transcription time. The final timing sample selected Tamil at 24.58% confidence. The observed results do not establish the cause of those recognition problems.
- The recognizer logs the detected language and confidence, then returns only the transcript. The conversation sends any nonempty transcript to Ollama, which can guess the meaning of unclear input. A follow-up can carry the recognition result into conversation handling and ask the user to repeat when the language is unsupported or the transcription is unreliable.
- Response times varied, and the user reported that replies felt slow. The spoken output also included Markdown asterisks from a formatted Ollama reply.
- The active timeout measures the wait for speech in each recording call. A false trigger or an empty transcription can start another wait. Standby and timeout preserve conversation history. The clear command resets it.
- The typed and streamed voice Ollama entry points are separate. The reference prototype and older wake script also keep their original implementations.
- The Tamil examples file exists locally and is Git-ignored. The modular voice path now uses the built-in Tamil prompt if the file cannot supply valid examples. The separate reference prototype still relies on the local file. The modular English path leaves Edge TTS and miniaudio unloaded. Both dependency manifests declare the Tamil playback dependencies. Tamil synthesis requires a network connection.
- The current voice launcher has no live source for the cancellation signal during playback. The modular playback and streaming functions accept an event, and the worker checks it. The cancellation check exercised a simulated signal.
- The live voice path does not feed the echo cancellation pipeline. That pipeline expects matched 48 kHz microphone and speaker frames. The current recorder defaults to 44.1 kHz and playback uses a separate output stream. Speaking over the assistant to interrupt it and Sinhala voice support remain unverified.

## Pending integration and next step

### Feature status

**Completed** means the core feature works at the current milestone. **Partially Completed** means a working piece or a measurement baseline exists and specific work remains. **Pending** means implementation on the relevant target has yet to be verified. **Removed from Scope** means the feature has no planned implementation. The live test and historical measurement tables above remain the evidence for the voice baseline.

| Feature | Status | Evidence or work remaining |
| --- | --- | --- |
| English and Tamil voice conversations | Completed | Both worked in the live standalone launcher. Piper supplies offline English speech and Edge TTS Saranya supplies online Sri Lankan Tamil speech. The modular Tamil examples fallback passed focused checks. |
| Automatic language detection and switching | Completed | Whisper switched languages in the live `auto` process. The `ta` override forces Tamil when present. Clipped or misclassified speech is tracked under recognition accuracy. |
| “Hey TAAT” wake phrase | Completed | The modular launcher recognized the phrase and entered active conversation during live testing. |
| Ollama intelligence | Completed | The typed app uses the local Ollama service and the voice launcher streamed live replies. |
| Conversation memory | Completed | The typed app keeps ten recent exchanges in memory. Voice keeps five and demonstrated recall on retry. |
| Natural voice interruption | Partially Completed | Playback can stop on a cancellation signal, and mocked checks confirmed the interrupted turn is discarded. Live microphone speech still needs to trigger cancellation during playback. |
| Voice activity detection and noise filtering | Partially Completed | The live recorder uses Silero and a volume threshold to detect speech and reject low-level sound. The separate echo cancellation pipeline still needs live wiring and verification. |
| Response speed optimization | Partially Completed | Streaming overlaps text generation with speech. Live component timings show variable delays. Time to first audible word, total playback time, and target response times remain open. |
| Speech recognition accuracy improvements | Partially Completed | The current recorder, VAD, and Whisper work in both languages. Live tests showed missing words and language misclassification. Establish repeatable accuracy checks and measure changes against them. |
| Natural text-to-speech output | Partially Completed | Both voices played successfully. A live formatted reply caused Piper to read Markdown asterisks aloud. Clean spoken text and verify natural playback in both languages. |
| Sentence-by-sentence response streaming | Completed | A live English reply began playing while Ollama was still generating text. Playback used multiple queued chunks. Spoken formatting is tracked under text-to-speech quality. |
| Standby and automatic reactivation | Completed | Live tests showed spoken standby, idle timeout, and wake-phrase reactivation without restarting the process. |
| Typed and voice modes in `main.py` | Completed | Both modes launched successfully in the live checkpoint. Tamil routing worked on retry and answer quality remains an open voice reliability issue. |
| Animated facial expression dashboard | Partially Completed | The dashboard is connected to actual voice and transcript events. Focused checks and live English and Tamil dashboard-text smoke tests passed. A live bilingual microphone test remains open. |
| Raspberry Pi deployment | Pending | The README names Raspberry Pi as the target. No deployment or on-device test evidence was found in this checkout. |
| ESP32 and rover integration | Pending | The README lists rover hardware integration. No firmware or live assistant-to-rover link was found in this checkout. |
| Final system integration and testing | Pending | Stage 1 tested the Windows voice launcher. Final verification will cover both application modes, the dashboard, and the hardware together. |
| Facial recognition | Removed from Scope | Identity recognition by face is excluded from the roadmap. |
| Camera-based personal identification | Removed from Scope | Identifying people from camera input is excluded from the roadmap. The animated facial expression dashboard stays in scope. |

### Roadmap and manual checkpoints

| Milestone | Next work and verification |
| --- | --- |
| Complete · Voice checkpoint | PR #1 merged Voice Intelligence into `develop`. Carry the existing Tamil recognition and answer-quality limitations into integration testing. |
| Now · Voice and facial dashboard integration | Verify the integrated Windows launcher with wake, one English and one Tamil turn, standby, and dashboard text input. Review the integration through its own pull request. |
| On hold · Raspberry Pi 4 bring-up | Wait for Abigayil to join the deployment. When the team resumes, identify the OS and hardware, establish a compatible Linux environment, and test audio capture and playback with motors disabled. Verify model assets, Ollama, Piper offline, and Saranya online, then test the integrated app on the Pi. |
| Later · ESP32 rover | Audit Phase 5.1–5.9 and verify Pi-to-ESP32 communication and safety behavior with motors disabled. Power, wiring, emergency stop, and watchdog must be verified before movement. |
| Deferred · Voice reliability and speed | Keep advanced interruption, echo handling, recognition improvements, speech formatting, and speed optimization in scope. Use the existing test evidence as a baseline and track real audible response timings when work resumes. |
| Final · System integration and testing | Run the approved end-to-end checklist on the target hardware. Record each result, retest fixes, and prepare the final Git checkpoint for approval. |

### Requirements to settle before each milestone

- **Voice checkpoint:** Voice mode is selected with `--voice`, and a missing examples file uses the built-in Tamil prompt. The live checkpoint verified both entry points. Align the README launch instructions and wake phrase with the current entry point in a documentation follow-up.
- **Voice quality:** Agree on representative English and Tamil prompts, background-noise conditions, what counts as a correct transcript, how quickly an interruption should stop speech, and acceptable response time on the target hardware.
- **Dashboard:** Confirm which expressions and assistant states belong in the first version, where the dashboard runs, and how its state follows the assistant.
- **Deployment and rover:** Confirm the Raspberry Pi model and OS, audio hardware and Ollama location, ESP32 board and rover interfaces, and required stop and disconnect behavior.
- **Final testing:** Agree on the end-to-end acceptance checklist, test hardware, and evidence required to mark the project ready.

### Development time and Git checkpoints

For each remaining task, log the task, actual development and manual test time when measured, the exact check and observed result, unresolved issues, and the next step. Development effort and response measurements describe different things and use separate records. No historical development durations were supplied. At each milestone, review the Git diff and test notes, then record the branch and commit hash after the user approves the checkpoint.

## Development activity log

| Activity | Outcome and evidence |
| --- | --- |
| Initial project development | Git records `6ff8f9b` as the initial TAAT Care V2 voice-assistant commit and development history. |
| Audio processing work | Git records `8435433` for resampling, echo cancellation, and reference delay. Dedicated tests are present. |
| Multilingual voice prototyping | Project handoff reports successful English and Tamil speech features. The working tree contains the Saranya playback path, Tamil prompt guidance, and the separate unfinished wake integration. |
| Read-only repository review | Inspected Git status, entry points, configuration, and audio and intelligence modules. Identified the wake call mismatch and the missing connection to `main.py`. No runtime tests were repeated. |
| Persistent project context | Created `AGENTS.md` and `PROJECT_PROGRESS.md`. Voice integration awaits user approval. |
| Historical test evidence | Recorded the supplied Tamil language, timing, memory, playback, and return-to-listening results from the prior manual test. |
| Modular voice integration, stage one | Extracted the voice components and wired the standalone voice launcher to them. Restored the wake-only transcription option and declared the Tamil playback dependencies from the existing environment. Syntax and import checks and focused mocked checks passed. Stage two awaits user review. |
| Stage 1 live regression | Verified the modular launcher with user-run microphone and playback tests. Recorded the forced-Tamil setting, successful automatic English and Tamil use, recall on retry, streaming, standby and reactivation, and available timings. Captured recognition and speech formatting issues for follow-up. |
| Scope and roadmap update | Compared repository source, README, and existing test evidence with the revised requirements. Removed identity recognition from the roadmap and retained the animated dashboard. This documentation review introduced no new runtime test results. |
| December 7 integration readiness review | Inspected project documentation, the working tree and GitHub branch tips, and Linux compatibility guidance. Recorded the revised checkpoint, Pi, dashboard, and rover priorities. No deployment, runtime test, or hardware movement was performed during this review. |
| Voice entry point and checkpoint preparation | Added `--voice` and optional Tamil examples, passed focused checks, and reviewed the modified and untracked file list. Live tests and Git approval are pending. |
| Voice checkpoint live testing | Recorded the passed typed and English voice checks and the Tamil recognition failure followed by successful Tamil routing on retry. Tamil answer quality remains open. |
| Voice checkpoint approval | User approved the reviewed 12-file checkpoint for commit and push to `feature/voice-intelligence`. No merge was approved. |
| Dashboard integration baseline | Verified Voice Intelligence PR #1 (`4754e5a`) and Facial Dashboard PR #2 (`a633afa`) in local and remote-tracking `develop`. The integration branch was clean and the existing stash was preserved. |
| Voice and facial dashboard integration | Added `--dashboard`, real lifecycle and transcript events, queued text input, fullscreen, and worker shutdown. Standalone startup, focused integration checks, and live dashboard text-to-speech tests in English and Tamil passed. |
| Dashboard microphone follow-up | Recorded the user's Tamil recognition issue, added an optional input-language selector, and verified its wiring and Ctrl+C shutdown. |
| Raspberry Pi deployment handoff | The user reported that Abigayil finished her separate facial-recognition function and asked to wait for her before deployment. Her implementation was not reviewed during this update. The current voice-and-dashboard build scope still excludes facial recognition. |
