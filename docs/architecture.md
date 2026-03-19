# AI Web Data Miner: System Architecture & Folder Structure

## Architecture Overview
The system is built on a modular architecture to split scraping, analysis, extraction, AI logic, and memory completely:

1. **User Interface (`app.py`)**: A Streamlit application that handles user inputs (URL, instructions, toggles) and maintains session state.
2. **Orchestrator (`orchestrator.py`)**: The central brain. It receives the fields, fetches pages via Scraper, handles CAPTCHA pauses, analyzes DOM patterns, queries memory, runs extraction, handles pagination, and builds the final dataset.
3. **Scraper Engine (`modules/scraper.py`)**: A unified wrapper around `requests` (for fast, CPU-friendly static scraping) and `Playwright` (for JS-heavy dynamic scraping).
4. **DOM Analyzer (`modules/dom_analyzer.py`)**: Parses the DOM tree, counts child signatures, and precisely identifies repeating structural components like "Product Cards".
5. **Field Detector (`modules/field_detector.py`)**: Uses regex, keyword matching, and heuristics to locate the exact values (Price, Title, Image) inside the detected repetitive components.
6. **AI Agent (`modules/ollama_agent.py`)**: Connects to a local `llama3` instance, transforming natural language like "Get me the prices and titles" into a structured `["price", "title"]` array without any external API costs.
7. **Pattern Memory (`modules/pattern_memory.py`)**: A SQLite engine that stores successful scraping routines and structural signatures. If the system encounters a DOM layout similar to a past success (e.g., an identical e-commerce layout), it recalls it.
8. **CAPTCHA Handler (`modules/captcha_handler.py`)**: Pauses the `Playwright` scraping flow, notifies the Streamlit user, and waits for a human to solve the CAPTCHA in a visible browser.
9. **Pagination (`modules/pagination.py`)**: Extracts the subsequent page URL dynamically using heuristics (e.g., "Next" buttons, rel="next" links).

## Folder Structure

```
d:/ai-web-data-miner/
├── app.py                      # Streamlit UI Entrypoint
├── orchestrator.py             # Main application flow
├── requirements.txt            # Python dependencies
├── data/
│   └── patterns.db             # SQLite pattern memory (auto-created)
├── docs/                       # Project Documentation
│   ├── architecture.md
│   ├── setup.md
│   ├── examples.md
│   └── future_improvements.md
├── logs/                       # Application logs
│   ├── scraper.log             
│   └── error_screenshot.png    # Playwright timeouts/captchas
├── modules/
│   ├── __init__.py
│   ├── captcha_handler.py      # Streamlit-assisted CAPTCHA solving
│   ├── dom_analyzer.py         # Record container detection
│   ├── field_detector.py       # Heuristic extraction
│   ├── ollama_agent.py         # Local LLM wrapper
│   ├── pagination.py           # Next-page detector
│   ├── scraper.py              # Requests & Playwright wrapper
│   ├── utils.py                # Logging, Retry, Rate Limiting
│   └── pattern_memory.py       # Pattern learning & reuse
└── prompts/
    ├── instruction_parser.txt  # LLM constraint templates
    └── selector_suggester.txt
```
