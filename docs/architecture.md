# P2 – Auto Camera and Captions

# System Architecture Document



**Project:** P2 – Automated Live Video Production System

**Version:** 0.1 – Initial Architecture

**Status:** Proposed Design



---



## 1. Project Overview



P2 is an automated live video production system that combines computer vision, microphone activity detection, speech recognition, automatic camera direction, and live caption generation.



The system aims to reduce manual video production by automatically identifying people, detecting speaking positions, selecting suitable camera shots, and generating synchronized captions.



GodwinMix will serve as the video production and output integration platform.



The system will use locally executable AI models wherever practical to minimize dependence on cloud inference during live production.



## 2. Project Objectives



- Detect and track people across camera feeds.

- Identify active speaking positions using microphone activity.

- Associate microphone inputs with physical seating positions.

- Automatically select appropriate camera shots.

- Generate real-time speech transcripts.

- Display captions during live production.

- Export synchronized SRT and WebVTT files.

- Support English and a configurable second language.

- Measure system performance, latency, and reliability.



## 3. High-Level System Architecture



The system consists of six independent development lanes connected through shared interfaces.



### Input Layer



- Camera feeds

- Microphone feeds

- Configuration files



### Processing Layer



- Lane 1: Person Follow and Framing

- Lane 2: Who Is Speaking

- Lane 4: Captions on Air

- Lane 5: Caption Files and Second Language



### Decision Layer



- Lane 3: Shot Director



### Production Layer



- GodwinMix integration

- Video switching

- Caption output

- Live production stream



### Validation Layer



- Lane 6: Show Tests and Measurements



## 4. Responsibilities of the Six Lanes



### Lane 1 – Person Follow and Framing



**Purpose:** Detect, track, and frame people in camera feeds.



Responsibilities:

- Process incoming camera frames.

- Detect people using a compatible computer vision model.

- Track detected individuals across consecutive frames.

- Estimate suitable framing positions.

- Generate close-up, two-person, and wide-shot information.

- Provide tracking metadata to the Shot Director.



Proposed technologies:

- Python or Rust

- YOLOX Nano or a verified compatible detector

- Tracking algorithms

- OpenCV, subject to compatibility testing



Output:

- Person detection metadata

- Tracking identifiers

- Bounding boxes

- Framing recommendations



### Lane 2 – Who Is Speaking



**Purpose:** Identify the active microphone and corresponding speaking position.



Responsibilities:

- Monitor microphone inputs.

- Detect speech activity.

- Map microphone channels to configured seating positions.

- Identify active and simultaneous speaking positions.

- Handle silence and overlapping speech.



Proposed technologies:

- Python

- Voice Activity Detection

- Audio processing libraries



Output:

- Active microphone identifiers

- Associated seat identifiers

- Speech activity timestamps

- Confidence or activity scores



Note: Microphone activity identifies an active microphone, not necessarily a person's identity. Physical microphone-to-seat mapping is required.



### Lane 3 – Shot Director



**Purpose:** Make automatic camera selection decisions.



Responsibilities:

- Receive person tracking information from Lane 1.

- Receive active speaking positions from Lane 2.

- Select appropriate camera shots.

- Handle multiple simultaneous speakers.

- Apply configurable switching rules.

- Prevent unnecessary rapid switching.

- Record shot-selection events.



Output:

- Selected camera identifier

- Shot type

- Switching decision

- Decision timestamp

- Event logs



### Lane 4 – Captions on Air



**Purpose:** Generate real-time speech transcription.



Responsibilities:

- Receive audio input.

- Process audio for speech recognition.

- Generate transcript segments.

- Attach timestamps.

- Associate speaker labels when reliable speaker-position information is available.

- Deliver caption segments to the live caption pipeline.



Proposed technology:

- Whisper.cpp

- Local inference

- Audio processing modules



Output:

- Recognized text

- Start and end timestamps

- Speaker or seat label when available

- Transcription status



### Lane 5 – Caption Files and Second Language



**Purpose:** Manage captions and transcript exports.



Responsibilities:

- Receive transcript segments from Lane 4.

- Maintain caption timestamps.

- Generate SRT files.

- Generate WebVTT files.

- Support configurable second-language translation.

- Maintain synchronization with live production output.

- Store transcript metadata.



Output:

- Live caption data

- SRT files

- WebVTT files

- Transcript files



### Lane 6 – Show Tests and Measurements



**Purpose:** Validate the complete system.



Responsibilities:

- Test individual lanes.

- Test communication between lanes.

- Measure processing latency.

- Monitor CPU and memory usage.

- Test long-duration operation.

- Validate error handling and recovery.

- Test on supported Windows ARM64 and x64 environments.



Output:

- Test reports

- Performance measurements

- Reliability results

- Integration test results



## 5. Inter-Lane Communication



Each lane should operate as an independent module with clearly defined input and output interfaces.



The initial design will use structured messages containing:



- Event identifier

- Source module

- Event type

- Timestamp

- Payload

- Status



Communication mechanisms will be selected after evaluating performance and compatibility.



The architecture should avoid tightly coupling one lane to another.



## 6. End-to-End Data Flow



1. Cameras provide video frames.

2. Lane 1 detects and tracks people.

3. Microphones provide audio streams.

4. Lane 2 detects microphone activity and identifies configured speaking positions.

5. Lane 3 combines visual and audio information to select a suitable camera.

6. GodwinMix receives the validated camera-switching commands.

7. Lane 4 transcribes speech and produces timestamped text.

8. Lane 5 manages live captions and transcript exports.

9. Lane 6 measures performance and validates the complete workflow.



Video and audio processing should operate concurrently.



## 7. GodwinMix Integration



GodwinMix will be the video production integration layer.



The integration module will be responsible for:



- Discovering available video sources.

- Reading the current production state.

- Selecting or switching configured sources.

- Handling scene and source configuration.

- Monitoring switching results.

- Detecting integration failures.



The exact API, MCP tools, and supported caption interfaces must be verified against the installed GodwinMix version before implementation.



The architecture must not assume that an AI agent or MCP connection automatically provides continuous real-time automation.



## 8. Error Handling and Recovery



The system should handle:



- Camera disconnection.

- Microphone disconnection.

- Model initialization failures.

- Audio processing errors.

- Transcription delays.

- Communication failures.

- GodwinMix integration errors.

- Unexpected application shutdown.



Each module should report errors with timestamps and meaningful diagnostic information.



A safe fallback production state should be maintained when automated switching is unavailable.



## 9. Platform Compatibility



Initial development environment:



- Windows 11 ARM64

- Snapdragon X processor

- 16 GB RAM



Target validation environment:



- Windows x64

- Intel or AMD processors



Development principles:



- Keep modules platform-independent wherever possible.

- Use isolated dependency environments.

- Verify model and library compatibility before installation.

- Avoid unnecessary hardware-specific dependencies.

- Separate platform-specific integrations from core processing logic.

- Document all validated configurations.



ARM64 development does not automatically prove x64 compatibility, and vice versa.



## 10. Testing Strategy



Testing will take place at three levels.



### Unit Testing

Test individual functions and components.



### Integration Testing

Test communication between lanes and GodwinMix.



### System Testing

Validate complete live production workflows.



Key measurements:



- Person detection and tracking performance

- Speaking-position detection accuracy

- Camera-switching latency

- Speech transcription latency

- Caption synchronization accuracy

- CPU and memory usage

- Long-duration stability



All performance claims must be based on measured results.



## 11. Security and Data Management



- Do not commit API keys, passwords, or credentials.

- Keep model weights and datasets outside Git.

- Use isolated development environments.

- Avoid unnecessary system configuration changes.

- Preserve test recordings and outputs separately.

- Do not expose private recordings without authorization.



## 12. Development Roadmap



1. Complete system architecture.

2. Validate platform and dependency compatibility.

3. Develop and test Lane 1.

4. Develop and test Lane 2.

5. Develop Lane 3 using outputs from Lanes 1 and 2.

6. Develop Lane 4.

7. Develop Lane 5.

8. Develop Lane 6.

9. Integrate all lanes with GodwinMix.

10. Perform full-system validation.

11. Prepare the final demonstration.



## 13. Expected Final Outcome



A modular automated live production system capable of detecting and tracking people, identifying active speaking positions, selecting camera shots, generating synchronized captions, exporting caption files, and operating with verified GodwinMix integration.



**Document status:** Initial proposed architecture. Technical interfaces and implementation choices remain subject to validation.
