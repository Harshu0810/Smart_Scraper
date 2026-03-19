import time
from typing import List, Dict, Optional
import pandas as pd
from bs4 import BeautifulSoup
import streamlit as st
from urllib.parse import urlparse

from modules.scraper import Scraper
from modules.dom_analyzer import DOMAnalyzer
from modules.field_detector import FieldDetector
from modules.pagination import PaginationDetector
from modules.ollama_agent import OllamaAgent
from modules.captcha_handler import CaptchaHandler
from modules.pattern_memory import PatternMemory
from modules.utils import logger

class Orchestrator:
    def __init__(self):
        self.scraper = None
        self.memory = PatternMemory()
        self.ollama = OllamaAgent()
        self.results = []

    def run(self, url: str, fields_input: str, num_pages: int, output_format: str, use_js: bool, visible_browser: bool):
        st.write("Starting extraction...")
        progress_bar = st.progress(0)
        status_text = st.empty()

        # Parse fields using Ollama
        status_text.text("Parsing your instructions...")
        fields = self.ollama.parse_instruction(fields_input)
        if not fields:
            st.error("Could not understand fields. Please enter a comma-separated list.")
            return
        st.info(f"Detected fields: {fields}")

        # Initialize scraper
        headless = not visible_browser
        self.scraper = Scraper(use_playwright=use_js, headless=headless)

        domain = urlparse(url).netloc

        try:
            current_url = url
            all_records = []

            for i in range(num_pages):
                status_text.text(f"Scraping page {i+1}/{num_pages}...")
                
                html = self.scraper.fetch(current_url)
                soup = BeautifulSoup(html, 'html.parser')

                # Handle CAPTCHA if Playwright is used
                if use_js and self.scraper.page:
                    captcha_handler = CaptchaHandler(self.scraper.page)
                    if captcha_handler.detect_captcha():
                        solved = captcha_handler.handle_captcha(current_url)
                        if not solved:
                            st.error("CAPTCHA not solved. Aborting.")
                            break
                        else:
                            html = self.scraper.page.content()
                            soup = BeautifulSoup(html, 'html.parser')

                # Detect repeating containers
                analyzer = DOMAnalyzer(soup)
                candidate_groups = analyzer.find_repeating_containers()
                
                if not candidate_groups:
                    if i == 0:
                        st.error("No repeating data blocks found on the first page.")
                        return
                    else:
                        st.warning(f"No containers found on page {i+1}. Stopping pagination.")
                        break

                field_detector = FieldDetector(fields)
                
                # Intelligent Group Selection: Pick the group that yields the highest holistic field density
                best_group = []
                best_score = -1
                best_records = []
                
                for group in candidate_groups:
                    group_records = []
                    group_score = 0
                    
                    for container in group:
                        record = field_detector.extract_from_container(container)
                        found_fields = sum(1 for v in record.values() if v)
                                
                        if found_fields > 0:
                            group_records.append(record)
                            # Exponentially reward containers that have multiple requested fields together
                            # ^5 ensures that high-density cards mathematically obliterate massive volumes of sparse nodes
                            group_score += (found_fields ** 5)
                    
                    if len(group) > 0 and len(group_records) > 0:
                        if group_score > best_score:
                            best_score = group_score
                            best_group = group
                            best_records = group_records
                
                # Enforce dataset alignment pruning
                if best_records:
                    # Drop layout padding like 'Related Searches' or 'Page 1 of 10' which usually only score 1 field (Title)
                    # while the true product cards score max_density (e.g. Title + Price)
                    max_density = max(sum(1 for v in r.values() if v) for r in best_records)
                    best_records = [r for r in best_records if sum(1 for v in r.values() if v) == max_density]
                    
                    # Statistical Outlier Pruning: Drop records where the primary field length is suspiciously short
                    # compared to the median body of data (e.g. "Filters" vs "Lenovo Ideapad Slim 3...")
                    if len(best_records) > 2 and len(fields) > 0:
                        primary_field = fields[0]  # Usually the Title/Name
                        lengths = sorted([len(str(r.get(primary_field, ""))) for r in best_records])
                        median_len = lengths[len(lengths)//2]
                        
                        # Keep records that are at least 30% of the median length to aggressively discard UI padding buttons
                        min_allowed_len = median_len * 0.30
                        best_records = [r for r in best_records if len(str(r.get(primary_field, ""))) >= min_allowed_len]
                
                containers = best_group
                all_records.extend(best_records)
                page_records = len(best_records)
                
                if i == 0 and containers:
                    st.success(f"Algorithm selected optimal structure with {len(containers)} containers on page 1.")

                st.write(f"Extracted {page_records} records from page {i+1}.")
                progress_bar.progress((i + 1) / num_pages)

                # Store pattern if not found and this is the first page
                if page_records > 0 and i == 0 and containers:
                    container_sig = analyzer.get_container_signature(containers[0])
                    self.memory.store_pattern(domain, container_sig, fields, {})

                # Pagination
                if i < num_pages - 1:
                    paginator = PaginationDetector(current_url, soup)
                    next_url = paginator.detect_next_url()
                    if not next_url:
                        st.write("No 'Next' page found. Finishing early.")
                        break
                    current_url = next_url
                    time.sleep(2) # Politeness delay

            if not all_records:
                st.warning("No data was extracted.")
                return

            df = pd.DataFrame(all_records)
            st.success(f"Successfully extracted {len(df)} overall records.")
            st.dataframe(df)
            self._export(df, output_format)

        except Exception as e:
            logger.exception("Scraping failed")
            st.error(f"Error during scraping: {e}")
        finally:
            self.scraper.close()

    def _export(self, df: pd.DataFrame, format: str):
        if format.lower() == "csv":
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button("Download CSV", csv, "data.csv", "text/csv")
        elif format.lower() == "json":
            json_str = df.to_json(orient="records")
            st.download_button("Download JSON", json_str, "data.json", "application/json")
        elif format.lower() == "excel":
            import io
            output = io.BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df.to_excel(writer, index=False)
            excel_data = output.getvalue()
            st.download_button("Download Excel", excel_data, "data.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")