import requests
import json
import re
from typing import List, Dict, Optional
from .utils import logger

OLLAMA_API = "http://127.0.0.1:11434/api/generate"
MODEL = "llama3"  # Use standard highly capable local model

class OllamaAgent:
    def __init__(self, model=MODEL):
        self.model = model

    def _call_ollama(self, prompt: str) -> str:
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False
        }
        try:
            resp = requests.post(OLLAMA_API, json=payload, timeout=60)
            resp.raise_for_status()
            data = resp.json()
            return data.get("response", "").strip()
        except Exception as e:
            logger.error(f"Ollama call failed: {e}")
            return ""

    def _clean_json_response(self, text: str) -> str:
        """Extract clean JSON from LLM response, handling preamble text and markdown blocks."""
        text = text.strip()
        # Strip markdown code blocks
        if text.startswith("```json"):
            text = text[7:]
        elif text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()
        
        # Try to extract a JSON array [...] from anywhere in the text
        match = re.search(r'\[.*?\]', text, re.DOTALL)
        if match:
            return match.group(0)
        
        return text

    def parse_instruction(self, user_fields: str) -> List[str]:
        with open("prompts/instruction_parser.txt", "r") as f:
            template = f.read()
        prompt = template.format(user_input=user_fields)
        response = self._call_ollama(prompt)
        
        cleaned = self._clean_json_response(response)
        try:
            fields = json.loads(cleaned)
            if isinstance(fields, list):
                return [str(f).strip() for f in fields if str(f).strip()]
        except Exception:
            pass
        
        # Ultimate fallback: just split by comma from user's raw input
        fields = [f.strip().strip('"').strip("'") for f in user_fields.split(",") if f.strip()]
        if fields:
            return fields
        return []

    def suggest_selectors(self, container_html: str, fields: List[str]) -> Dict[str, str]:
        with open("prompts/selector_suggester.txt", "r") as f:
            template = f.read()
        fields_str = ", ".join(fields)
        prompt = template.format(html=container_html, fields=fields_str)
        response = self._call_ollama(prompt)
        
        cleaned = self._clean_json_response(response)
        try:
            selectors = json.loads(cleaned)
            if isinstance(selectors, dict):
                return selectors
        except:
            logger.warning("Failed to parse selector suggestions as JSON")
        return {}