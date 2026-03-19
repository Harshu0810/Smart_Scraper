# Setup Instructions

## Prerequisites
- **Python 3.9+** installed.
- **Node.js** (Optional, depending on Playwright installation methods on your system)
- **Local LLM**: [Ollama](https://ollama.com/) must be installed and running.

## Step-by-Step Installation

1. **Install Ollama & Pull the Model**
   - Download and install Ollama from `ollama.com`.
   - Start the Ollama server (usually runs on `http://localhost:11434`).
   - Pull the required model:
     ```bash
     ollama run llama3:8b
     ```
     Once it drops you into the REPL, type `/bye` to exit. The model is now available locally.

2. **Setup Python Virtual Environment (Recommended)**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Mac/Linux
   source venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Install Playwright Browsers**
   This downloads the Chromium browser required for rendering JavaScript-heavy or CAPTCHA-protected websites.
   ```bash
   playwright install chromium
   ```

5. **Run the Application**
   ```bash
   streamlit run app.py
   ```
   
   The interface will automatically open at `http://localhost:8501`.
