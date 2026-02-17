# Enterprise AI Engine v2 - SERENOVA

## Overview
The SERENOVA AI Chatbot has been upgraded to an **Enterprise-Grade** architecture. This system is designed for high reliability, safety, and evidence-based therapeutic support.

## Core Components

### 1. Multi-Layered Safety Protocol
A robust 3-layer safety net ensures user wellbeing:
- **Layer 1 (Sanitization)**: All inputs are cleaned of HTML/JS and harmful injection attempts using `bleach`.
- **Layer 2 (Crisis Guard)**: Real-time regex-based detection of suicidal ideation or self-harm, triggering immediate emergency resources.
- **Layer 3 (Output Eraser)**: Validates AI outputs to prevent hallucinated phone numbers or misinformation.

### 2. Specialized Personas (The 6 Elements)
The engine dynamically switches between 6 specialized personas based on detected emotion:
- **Ember (Anger)**: Focuses on boundary setting and healthy channeling of frustration.
- **Luna (Sadness)**: Provides quiet, moonlit validation and grief support.
- **Sunny (Joy)**: Focuses on resilience, gratitude, and neurological savoring.
- **River (Disgust)**: Aids in ethical clarity and clearing "toxic" influences.
- **Sage (Fear)**: Acts as a grounding anchor for anxiety and panic.
- **Zara (Surprise)**: Facilitates adaptation and curiosity during unexpected changes.

### 3. Integrated Therapeutic Modules
Every response is supplemented with evidence-based techniques:
- **CBT**: Thought records, Socratic questioning, and cognitive reframing.
- **DBT**: DEAR MAN boundaries, Validation, and Mindfulness exercises.

### 4. Enterprise Features
- **Hallucination Detection**: Checks if the AI makes up medical history or diagnoses not previously shared by the user.
- **Memory System**: Context-aware retrieval of recent and relevant session history.
- **Evaluation & Drift Metrics**: Latency logging and sentiment monitoring to detect model performance degradation over time.

### 5. Voice Interface
Full **STT (Speech-to-Text)** and **TTS (Text-to-Speech)** capabilities are integrated into the frontend using the Web Speech API.
