import sys
import asyncio

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

import streamlit as st
from orchestrator import Orchestrator

st.set_page_config(page_title="AI Web Data Miner", layout="wide")
st.title("🧠 AI Web Data Miner")
st.markdown("Extract structured data from any website using natural language.")

st.session_state.orchestrator = Orchestrator()

with st.form("scraper_form"):
    col1, col2 = st.columns(2)
    with col1:
        url = st.text_input("Website URL", placeholder="https://example.com/products")
        fields = st.text_area("Fields to extract", placeholder="e.g., product name, price, rating, image link")
    with col2:
        pages = st.number_input("Number of pages to scrape", min_value=1, max_value=50, value=1)
        output_format = st.selectbox("Output format", ["CSV", "JSON", "Excel"])
        use_js = st.checkbox("Dynamic Website (Use Playwright)", value=False, help="Enable this if the site requires JavaScript to load data. Uses more CPU.")
        visible_browser = st.checkbox("Visible Browser", value=False, help="Uncheck 'headless' to see the browser. Useful for solving CAPTCHAs manually.")

    submitted = st.form_submit_button("Start Mining")

if submitted:
    if not url or not fields:
        st.error("Please provide URL and fields.")
    else:
        st.session_state.orchestrator.run(url, fields, pages, output_format, use_js, visible_browser)

st.markdown("---")
st.caption("Powered by local Ollama, BeautifulSoup, Playwright, and Streamlit. Respects robots.txt.")