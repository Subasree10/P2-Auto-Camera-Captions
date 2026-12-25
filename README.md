# P2 – Auto Camera and Captions

## Project Overview

P2 is an automated live video production system designed to detect people, identify the active speaking position, automatically select appropriate camera shots, and generate synchronized live captions.

The system aims to reduce manual video direction by integrating person tracking, microphone activity detection, automatic shot selection, speech recognition, and caption generation with GodwinMix.

## Project Objectives

- Detect and track people in camera frames.
- Identify active speaking positions using microphone activity.
- Automatically select and switch camera shots.
- Generate real-time speech captions.
- Support English and a second configurable language.
- Export synchronized SRT and WebVTT caption files.
- Measure system performance and reliability.

## Six Development Lanes

### Lane 1 – Person Follow and Framing
Person detection, tracking, and automatic framing for close-up, two-person, and wide shots.

### Lane 2 – Who Is Speaking
Speech activity detection, microphone-to-seat mapping, and active speaker-position identification.

### Lane 3 – Shot Director
Automatic camera selection, multi-speaker handling, switching decisions, and event logging.

### Lane 4 – Captions on Air
Real-time speech-to-text transcription, timestamps, and speaker labels.

### Lane 5 – Caption Files and Second Language
SRT/WebVTT export, transcript generation, translation, and caption synchronization.

### Lane 6 – Show Tests and Measurements
Integration testing, CPU and memory monitoring, latency measurements, and long-duration reliability testing.

## Planned Technology Stack

- Python
- Rust
- YOLOX Nano or a verified compatible person detector
- Person tracking
- Voice Activity Detection
- Whisper.cpp
- GodwinMix
- Git and GitHub

Final technology choices will be confirmed after compatibility and performance testing.

## Architecture

The system will use separate modules for person tracking, microphone activity, shot direction, transcription, caption management, and GodwinMix integration.

Interfaces will be designed to support both Windows ARM64 development and Windows x64 deployment.

## Repository Structure

- lane1-person-follow/
- lane2-speaker-detection/
- lane3-shot-director/
- lane4-live-captions/
- lane5-caption-files/
- lane6-testing/
- integration/
- shared/
- tests/
- docs/
- configs/
- scripts/
- models/

## Development Status

- [x] Initial project workspace created
- [x] Initial repository structure created
- [x] Git ignore configuration created
- [ ] Architecture design
- [ ] Lane 1 implementation
- [ ] Lane 2 implementation
- [ ] Lane 3 implementation
- [ ] Lane 4 implementation
- [ ] Lane 5 implementation
- [ ] Lane 6 implementation
- [ ] GodwinMix integration
- [ ] College PC validation
- [ ] Final demonstration

## Safety and Portability

- Keep dependencies isolated.
- Avoid storing credentials in source control.
- Keep large model files outside Git.
- Verify dependencies on ARM64 and x64.
- Test hardware-dependent features before deployment.

## Project Goal

Deliver a tested, modular, and portable automated camera and captioning system.
