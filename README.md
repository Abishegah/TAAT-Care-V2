
# TAAT Care V2

### An Intelligent AI Companion Robot

TAAT Care is an AI-powered companion robot project designed to provide natural voice interaction, conversational assistance, contextual understanding, and future autonomous robotic capabilities.

The project combines local artificial intelligence, speech recognition, voice activity detection, wake-word detection, and speech synthesis to create an interactive AI companion.

## Project Objectives

- Develop a natural and interactive AI companion.
- Enable hands-free voice interaction.
- Support continuous and context-aware conversations.
- Perform AI processing locally wherever possible.
- Reduce dependency on cloud-based AI services.
- Establish a foundation for future robotic hardware integration.

## Current Development Status

TAAT Care V2 is currently under active development.

The current implementation focuses on the voice interaction and conversational intelligence system within a Windows development environment.

Robotic movement, Raspberry Pi deployment, and hardware integration are separate development stages.

## Implemented Features

### Conversational Intelligence

- Local AI inference using Ollama.
- Llama 3.2 3B language model.
- Context-aware conversational responses.
- Temporary conversation history.
- Configurable AI assistant personality.
- Conversation memory clearing through voice commands.

### Voice Interaction

- Automatic speech recording.
- Speech-to-text using Faster Whisper.
- Silero Voice Activity Detection (VAD).
- Wake-word detection using OpenWakeWord.
- Text-to-speech using Piper.
- Streaming AI response processing.
- Sentence-based speech playback.
- Continuous conversation mode.

### Conversation Management

- Standby and active conversation modes.
- Automatic greeting after wake-word detection.
- Natural-language standby commands.
- Conversation inactivity timeout.
- Voice command normalization.
- Conversation memory reset commands.

## System Architecture

```mermaid
flowchart TD
    A[Microphone] --> B[Wake Word Detection]
    B --> C[Active Conversation]
    C --> D[Silero VAD]
    D --> E[Faster Whisper STT]
    E --> F[Command Processing]
    F --> G{Command Type}
    G -->|Standby| B
    G -->|Clear Memory| H[Reset Conversation History]
    H --> C
    G -->|Conversation| I[Ollama Llama 3.2]
    I --> J[Streaming Response Processing]
    J --> K[Piper Text to Speech]
    K --> L[Audio Output]
    L --> C
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13.9 | Core programming language |
| Ollama | Local AI inference |
| Llama 3.2 3B | Conversational intelligence |
| Faster Whisper | Speech recognition |
| Silero VAD | Voice activity detection |
| OpenWakeWord | Wake-word detection |
| Piper TTS | Speech synthesis |
| ONNX Runtime | Model inference |
| CTranslate2 | Optimized model execution |
| SoundDevice | Microphone audio capture |
| NumPy | Audio processing |
| SciPy | Audio resampling |
| Requests | HTTP communication |
| Python-dotenv | Environment configuration |
| Winsound | Windows audio support |

## Key Project Files

```text
TAAT-Care-V2/
|
|-- intelligence/
|   |-- conversation_memory.py
|   |-- ollama_service.py
|
|-- config.py
|-- taat_voice_assistant.py
|-- full_voice_conversation_test.py
|-- taat_wake_word.py
|-- requirements.txt
|-- requirements-windows-lock.txt
|-- README.md
```

This is a simplified representation of the main application files. Additional development, testing, and backup scripts may exist.

## Core Components

### Voice Assistant

`taat_voice_assistant.py`

Manages wake-word detection, active conversations, standby commands, conversation timeouts, and memory-clearing commands.

### Voice Processing

`full_voice_conversation_test.py`

Provides speech recording, speech recognition, AI response generation, streaming response processing, and speech playback.

### Ollama Service

`intelligence/ollama_service.py`

Provides local AI model connection checking and conversational response generation.

### Conversation Memory

`intelligence/conversation_memory.py`

Provides a bounded conversation history implementation for the core intelligence module.

The current voice application maintains its own temporary conversation history.

### Configuration

`config.py`

Provides environment-based application configuration, including Ollama connection settings and language preferences.

## Installation

### Prerequisites

- Windows operating system
- Python 3.13.9
- Ollama
- Microphone
- Speaker or headphones
- Required local speech and wake-word models

### 1. Create a Virtual Environment

```powershell
python -m venv .venv
```

### 2. Activate the Virtual Environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

For the Windows voice development environment:

```powershell
python -m pip install -r requirements-windows-lock.txt
```

For the basic core intelligence dependencies:

```powershell
python -m pip install -r requirements.txt
```

### 4. Install the Ollama Model

```powershell
ollama pull llama3.2:3b
```

Ensure that the Ollama service is running before starting the application.

### 5. Prepare Local Speech Models

The voice application requires:

- Whisper Base speech recognition model
- OpenWakeWord Hey Jarvis model
- Piper voice model and associated configuration

The current Whisper implementation uses locally available model files.

Model assets must be prepared before launching the application.

### 6. Start TAAT Care

```powershell
python taat_voice_assistant.py
```

Note: A complete clean installation on a separate computer has not yet been verified. Audio device settings and model paths may require adjustment.

## Using TAAT Care

### Activate the Assistant

The current temporary wake word is:

**Hey Jarvis**

After successful detection, TAAT enters active conversation mode.

### Start a Conversation

Example questions:

- Hello, how are you?
- Tell me a story.
- Explain artificial intelligence.
- Can you remember what I just told you?

### Return to Standby

Example commands:

- Goodbye
- Go to sleep
- Stop listening
- See you later
- Return to standby
- That's all for now

### Clear Conversation Memory

Example commands:

- Clear memory
- Forget our conversation
- Reset conversation memory
- Clear our conversation

## Conversation Memory

The current voice application uses temporary, in-memory conversation history to support contextual follow-up questions.

Conversation history can be cleared using supported voice commands.

The current implementation does not provide persistent long-term user memory.

## Audio Configuration

| Parameter | Current Configuration |
|---|---|
| Microphone sample rate | 44,100 Hz |
| Wake-word processing rate | 16,000 Hz |
| Wake-word threshold | 0.5 |
| VAD start threshold | 0.75 |
| VAD continuation threshold | 0.45 |
| Minimum speech duration | 0.4 seconds |
| Silence detection duration | 1 second |
| Maximum recording duration | 30 seconds |
| Conversation recording timeout | 30 seconds |

## Privacy and Local Processing

TAAT Care is designed to perform conversational AI and speech processing locally where supported.

The current implementation uses local AI inference through Ollama and locally available speech models.

Initial dependency installation and model downloads may require internet access.

## Current Limitations

- The current voice implementation is Windows-focused.
- Windows-specific audio playback requires adaptation for Raspberry Pi OS.
- The temporary wake word is Hey Jarvis.
- Voice interaction is currently English-focused.
- Tamil and Sinhala language configuration exists, but full multilingual voice functionality has not been verified.
- Persistent long-term memory is not currently implemented.
- Real-time voice interruption is not fully integrated.
- Some configuration settings remain duplicated across modules.
- Physical robot control is not integrated into the current voice application.

## Future Development

- Raspberry Pi deployment.
- ESP32-based rover hardware integration.
- Safe robotic movement control.
- Autonomous movement capabilities.
- Custom Hey TAAT wake-word model.
- Multilingual voice interaction.
- Improved voice interruption handling.
- Cross-platform audio processing.
- Centralized application configuration.

## Development Approach

TAAT Care is being developed incrementally through individual component implementation, testing, and system integration.

Each development stage focuses on establishing reliable functionality before introducing additional capabilities.

## Project Status

**Version:** 2.0.0

**Status:** Active Development

**Current Platform:** Windows

**Target Platform:** Raspberry Pi with ESP32-based robotic hardware.
## Current Development Status — December 2026

### Implemented Software Features

- Bilingual Tamil and English voice interaction
- Wake-word detection
- Automatic language detection
- Speech-to-text and text-to-speech
- AI-powered conversational responses
- Conversation memory
- Animated robotic facial dashboard
- Real-time conversation subtitles
- Computer vision and face detection
- Experimental facial recognition
- Encrypted biometric profile storage
- Personalized greetings with generic fallback
- 480 × 320 display support

### Current Development

- Raspberry Pi 4 deployment
- Touchscreen configuration
- Hardware and software integration
- Facial recognition accuracy improvements
- Arduino Uno-based six-wheel rover movement
- Obstacle detection and autonomous navigation

### Project Vision

TAAT Care aims to provide an accessible, interactive and intelligent personal assistance experience by combining artificial intelligence, computer vision, voice technology and robotics in a unified system.

---

TAAT Care — An intelligent companion designed to listen, understand, respond, and eventually interact with the physical world.
