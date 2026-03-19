# AI Web Data Miner 🧠💎

An intelligent, autonomous web scraper that extracts structured data from any website using natural language, powered by LLMs and Playwright.

## 🚀 Overview

The **AI Web Data Miner** is a modern, high-performance data extraction tool designed to handle the complexity of the modern web. From e-commerce sites like boAt Lifestyle to deep data platforms like Kaggle, it automatically identifies the most relevant data containers and extracts fields like prices, ratings, authors, and compound metadata with human-like precision.

## ✨ Key Features

- **Natural Language Extraction**: Simply describe the fields you want (e.g., "product name, price, rating"), and the AI handles the rest.
- **Advanced Field Detection**:
    - **Leaf-most Element Priority**: Precision targeting of titles and names, avoiding large wrapper containers.
    - **Compound Text Parsing**: Expertly splits multi-data strings (e.g., "10.9K downloads · 23 notebooks").
    - **Unit Prioritization**: Intelligently prefers actual data units (kB, MB, GB) over generic text.
- **Dynamic Site Support**: Uses Playwright to render JavaScript-heavy SPAs and handle complex UI interactions.
- **Robust Navigation**: 
    - **Smart Pagination**: Proactive URL fallback and aria-label detection for multi-page scraping.
    - **CAPTCHA Resilience**: Intelligent filtering of background tracking scripts to reduce false positives.
- **Pattern Memory**: Remembers successful extraction patterns for recurring sites to improve speed and reliability.

## 🛠️ Architecture

- **Streamlit Frontend**: A clean, intuitive liquid-glass UI for configuring scrapes.
- **Orchestrator**: Manages the scraping lifecycle, from fetching to pattern matching.
- **Field Detector Layer**: A multi-layered heuristic engine that finds the best match for every field.
- **Ollama Integration**: Uses local LLMs for intelligent field mapping and semantic understanding.

## 📦 Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/ai-web-data-miner.git
   cd ai-web-data-miner
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   playwright install
   ```

3. **Start Ollama** (required for intelligent mapping):
   ```bash
   ollama serve
   ```

4. **Run the application**:
   ```bash
   streamlit run app.py
   ```

<img width="1090" height="327" alt="image" src="https://github.com/user-attachments/assets/2eed4e9e-2dc6-4f17-b034-4bf32b8f5c1c" />

<img width="1087" height="329" alt="image" src="https://github.com/user-attachments/assets/bb8de976-4b95-4890-b921-0219d3ed5b48" />
