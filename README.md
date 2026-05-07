# ⚖️ VerdictLens: The AI-Powered Legal Intelligence Engine
*(Local, Secure, and Precision-Driven)*

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Ollama](https://img.shields.io/badge/Powered%20by-Ollama-black?logo=ollama)](https://ollama.ai/)
[![Docker Support](https://img.shields.io/badge/Docker-Supported-2496ED?logo=docker)](https://www.docker.com/)

**VerdictLens** is an advanced, privacy-first AI application engineered to extract structured insights, critical deadlines, and specific department directives from complex legal documents and Court Judgments. 

What sets VerdictLens apart? **100% Local Processing.** By combining state-of-the-art Dual-OCR architecture with locally hosted Large Language Models (Mistral / Llama 3) via Ollama, VerdictLens guarantees that highly sensitive legal data never leaves your machine. 

---

## 🏆 Why VerdictLens Stands Out (The Competitive Edge)

- 🔒 **Absolute Data Privacy**: Zero API calls to external cloud providers (No OpenAI, No Gemini). Everything runs locally on your hardware.
- ⚡ **Zero-Cost Scaling**: Since models run locally via Ollama, you avoid the unpredictable costs of proprietary APIs.
- 🎯 **Dual-Engine OCR**: 
  - **English Documents**: Handled by **PaddleOCR** for incredibly high-precision English text extraction, even on scanned, noisy court documents.
  - **Kannada Documents**: Processed via **Tesseract OCR**, dynamically supporting regional legal systems.
- 🧠 **Intelligent Structuring**: The LLM doesn't just summarize; it strictly enforces a rigid JSON schema to identify Government Departments, extract exact "Section 28-B" penalties, calculate "Comply vs. Appeal" logic, and extract verbatim quotes for fuzzy UI search.
- 📊 **Dynamic Dashboard UI**: Real-time SQLite database tracking that instantly renders the "Top 5 Recent Extractions" as soon as a document finishes processing.

---

## ⚙️ The Core Architecture Pipeline

```mermaid
graph TD;
    A[User Uploads PDF] --> B{Language Check};
    B -->|English| C[PaddleOCR Extraction];
    B -->|Kannada| D[Tesseract OCR Extraction];
    C --> E[Data Preprocessing & Cleanup];
    D --> E;
    E --> F[Ollama API: Local LLM];
    F -->|Strict JSON Schema| G[Extracted Legal Intelligence];
    G --> H[(SQLite Database)];
    H --> I[Web Dashboard Render];
```

---

## 📁 Repository Structure

- `main.py`: The robust FastAPI backend orchestrating the entire system.
- `processor.py`: The crucial LLM bridge formatting raw OCR data, injecting the strict system prompt, and handling the Ollama local API requests.
- `english_extract.py`: PaddleOCR integration for English text extraction.
- `kannada_extract.py`: Tesseract OCR integration for Kannada text extraction.
- `database.py`: SQLAlchemy setup for persistent SQLite tracking (`verdictlens.db`).
- `templates/` & `static/`: The aesthetic, responsive frontend dashboard files.
- `Dockerfile`: Multi-stage Docker setup ensuring all complex C++ OCR dependencies (like OpenCV and Tesseract) build perfectly across different environments.

---

## 🚀 Setup & Installation

### Option 1: The Docker Way (Recommended)
Docker completely eliminates the headache of installing Tesseract and OpenCV on your host machine.

1. **Install Ollama** on your host machine from [ollama.com](https://ollama.com/) and pull your preferred model:
   ```bash
   ollama pull mistral
   # or
   ollama pull llama3
   ```
2. **Configure Environment Variable**:
   Ensure your `.env` file reflects your model. *(Note: If using Docker on Windows/Mac, you may need to use `http://host.docker.internal:11434` to hit your host's Ollama instance).*
   ```env
   OLLAMA_MODEL="mistral"
   OLLAMA_URL="http://host.docker.internal:11434/api/generate"
   ```
3. **Build and Run**:
   ```bash
   docker build -t verdictlens .
   docker run -p 7860:7860 verdictlens
   ```
4. Access the UI at `http://localhost:7860`.

### Option 2: Local Development Setup

If you prefer running directly on your OS:

1. **Install System Dependencies**:
   - Install **Tesseract OCR** (and the `kan` language pack).
   - Ensure you have **C++ Build Tools** (for PaddleOCR/OpenCV).
2. **Install Ollama** and pull the model (`ollama pull mistral`).
3. **Set up the Python Environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```
4. **Configure `.env`**:
   ```env
   OLLAMA_MODEL="mistral"
   OLLAMA_URL="http://localhost:11434/api/generate"
   ```
5. **Start the Application**:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 7860
   ```

---

## 💡 How the AI Prompt Engineering Works

VerdictLens uses an **ultra-refined System Prompt** instructing the LLM to act as an "elite Supreme Court Legal Data Architect". 

It chunks the OCR'd text, pairs it with page numbers (e.g., `[START_OF_PAGE_1]`), and strictly enforces JSON keys like:
- `exact_highlight_quote`: Verbatim sentences for verifiable grounding.
- `deadline_raw`: Identifying limitation periods.
- `decision_intelligence`: Formulating strategic "Comply vs. Appeal" recommendations based on deadline reasonableness.

---
*Built to transform how the legal sector processes documents—fast, private, and precise.*
