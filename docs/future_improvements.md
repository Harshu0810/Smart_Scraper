# Future Improvements

The AI Web Data Miner is fully production-ready for personal, low-resource scale. Here are key improvements for moving to larger enterprise-scale scraping deployments:

## 1. Cloud & Proxy Integration
- **Rotating Proxies**: Integrate libraries like `scrapy-rotating-proxies` or external APIs to avoid getting IP-banned. Pass proxy settings directly into the Playwright browser launch config and `requests.get` arguments.

## 2. Advanced AI Capabilities
- **Visual Node Selection**: Instead of relying solely on HTML DOM structure strings for `dom_analyzer.py`, we can feed Playwright-generated screenshots into `LLaVA` or `gpt-4-vision` to bounding-box data targets purely visually.
- **Zero-Shot Selector generation feedback loops**: If extraction rules yield null outputs, loop the AI Agent back in to suggest alternate CSS selectors rather than immediately skipping to the next container.

## 3. Storage and Delivery
- **Cloud Database Support**: Replace CSV/JSON drop buttons with direct hooks into AWS S3, Google BigQuery, or a remote PostgreSQL instance. 
- **Webhook Callbacks**: Send payloads via POST requests to zapier/make.com once scraping runs finish.

## 4. Headless CAPTCHA Solvers
- **Anti-Captcha Services**: Remove the human-in-the-loop Streamlit requirement by hooking the `captcha_handler.py` module into `2captcha` or `DeathByCaptcha` APIs. Playwright can inject solving scripts directly into the challenge pages.

## 5. Parallel Processing
- **Distributed Scraping**: Instead of iterating over URLs sequentially in `orchestrator.py`, wrap the process in Python's `asyncio.gather` for Playwright runs, or `ThreadPoolExecutor` for the CPU-friendly `requests` runs, to scrape 10-20 pages simultaneously.
