import re
from typing import Dict, List
from bs4 import Tag

class FieldDetector:
    # Common patterns for fields
    PATTERNS = {
        "title": [
            r"title",
            r"name",
            r"product",
            r"heading"
        ],
        "price": [r'[₹$€£]\s*\d+\.?\d*', r'price', r'cost'],
        "rating": [r'\d+\.?\d*\s*out of\s*5', r'\d+\.?\d*\s*stars', r'rating'],
        "discount": [r'\d+%\s*off', r'discount', r'save'],
        "author": [r'by\s+[A-Z]', r'author', r'user', r'creator'],
        "size": [r'\d+\.?\d*\s*(kB|MB|GB|bytes|file)'],
        "dataset name": [r'dataset', r'title', r'name'],
        "image": [
            r"img",
            r"image",
            r"photo",
            r"picture"
        ],
        "link": [
            r"href",
            r"url",
            r"link"
        ],
        "date": [
            r"date",
            r"published",
            r"time",
            r"\d{4}-\d{2}-\d{2}"
        ],
        "author": [
            r"author",
            r"by ",
            r"writer"
        ]
    }

    def __init__(self, fields_to_extract: List[str]):
        self.fields = fields_to_extract

    def extract_from_container(self, container: Tag) -> Dict[str, str]:
        """Extract requested fields from a single container element."""
        result = {}
        for field in self.fields:
            value = self._find_field(container, field)
            # print(f"[DEBUG] Extracted '{field}': '{value}'")
            result[field] = value
        return result

    def _is_nav_label(self, text: str) -> bool:
        """Check if text is a common UI navigation label (e.g. 'Competitions')."""
        nav_labels = [
            'home', 'competitions', 'datasets', 'code', 'discussions', 'courses', 'leaderboard', 'models',
            'more_horiz', 'expand_more', 'share', 'filter', 'sort', 'sign up', 'login',
            'arrow_drop_up', 'bronze', 'silver', 'gold', 'updated'
        ]
        return text.lower().strip().rstrip('0123456789') in nav_labels

    def _is_icon(self, text: str, elem: Tag) -> bool:
        """Check if an element or text is likely a UI icon rather than real data."""
        if not text:
            return True
        # Common icon classes
        icon_classes = ['google-symbols', 'material-icons', 'icon', 'symbol', 'MuiIcon-root', 'MuiSvgIcon-root']
        cls = elem.get('class', [])
        if any(ic in " ".join(cls).lower() for ic in icon_classes):
            return True
        # One-word lowercase underscore patterns are often icon IDs (e.g., 'emoji_events', 'arrow_drop_up')
        if re.fullmatch(r'[a-z0-9_]+', text) and len(text.split()) == 1 and '_' in text:
            return True
        # Very short text that matches common icon labels
        if text.lower() in ['more_horiz', 'expand_more', 'star', 'favourite', 'bookmark', 'share']:
            return True
        return False

    def extract_from_container(self, container: Tag) -> Dict[str, str]:
        """Extract all requested fields from a single container Tag."""
        result = {}
        # First pass to find author (needed for title disambiguation)
        author_val = self._find_field(container, "author")
        
        for field in self.fields:
            if field == "author":
                result[field] = author_val
            else:
                result[field] = self._find_field(container, field, author_hint=author_val)
        return result

    def _find_field(self, container: Tag, field: str, author_hint: str = "") -> str:
        # Strategy: try specific selectors, then keyword matching, then regex.
        field_lower = field.lower()
        
        # Helper to validate a title candidate
        def is_valid_title(t, e):
            if not t or len(t) < 4: return False
            if self._is_icon(t, e) or self._is_nav_label(t): return False
            if author_hint and t.lower() == author_hint.lower(): return False
            return True

        # 1. Try common selectors based on field name
        if "title" in field_lower or "name" in field_lower or "heading" in field_lower:
            # Layer 1: Standard headings (h1-h4, strong)
            candidates = container.find_all(['h1', 'h2', 'h3', 'h4', 'strong'])
            for c in candidates:
                text = c.get_text(strip=True)
                if is_valid_title(text, c):
                    return text
            
            # Layer 2: Leaf-most elements with 'title' or 'name' in their CSS class
            named_elems = container.find_all(attrs={'class': re.compile(r'title|name|product.*name', re.I)})
            for elem in named_elems:
                if not elem.find(attrs={'class': re.compile(r'title|name', re.I)}):
                    text = elem.get_text(strip=True)
                    if is_valid_title(text, elem):
                        return text

            # Layer 3: Leaf-most significant anchor text
            anchors = container.find_all('a')
            for a in anchors:
                if not a.find('a'):
                    text = a.get_text(strip=True)
                    if 8 < len(text) < 200 and is_valid_title(text, a):
                        return text
            
            # Layer 4: First text node that isn't too short and isn't an icon/nav
            for text_node in container.stripped_strings:
                if 10 < len(text_node) < 150 and is_valid_title(text_node, container):
                    return text_node
            
            # Layer 5: Fallback to shortest meaningful valid anchor
            if anchors:
                valid_anchors = []
                for a in anchors:
                    t = a.get_text(strip=True)
                    if 5 < len(t) < 200 and is_valid_title(t, a):
                        valid_anchors.append(t)
                if valid_anchors:
                    return min(valid_anchors, key=len)
        elif "image" in field_lower or "photo" in field_lower or "img" in field_lower:
            img = container.find('img')
            if img:
                return img.get('src', '')
        elif "link" in field_lower or "url" in field_lower or "href" in field_lower:
            a = container.find('a')
            if a:
                return a.get('href', '')
        elif "price" in field_lower or "cost" in field_lower:
            # Look for elements containing explicit currency symbols
            for elem in container.find_all(string=True):
                text = elem.strip()
                if len(text) < 100 and re.search(r'[₹$€£]\s*\d+', text):
                    return text
            
            # Or exactly matches class="price" and is short
            for attr in ['class', 'id', 'itemprop', 'property']:
                for elem in container.find_all(attrs={attr: re.compile(r'price', re.I)}):
                    text = elem.get_text(strip=True) or elem.get('content', '')
                    if text and len(text) < 100:
                        return text
            return "" # Strict stop to prevent titles falling back as empty prices
        elif "rating" in field_lower or "score" in field_lower:
            # First look for elements with rating/star in their CSS class (most reliable)
            stars = container.find_all(class_=re.compile(r'star|rating', re.I))
            for star_elem in stars:
                text = star_elem.get_text(strip=True)
                if text and len(text) < 50:
                    return text
            # Then look for "X out of Y" pattern in short text nodes
            for text_node in container.stripped_strings:
                text = str(text_node)
                if len(text) < 100 and re.search(r'\d+\.?\d*\s*out of\s*\d+', text, re.I):
                    return text
            return ""  # Strict stop to prevent fallback pollution
        elif "discount" in field_lower or "off" in field_lower or "save" in field_lower or "deal" in field_lower:
            # Look for percentage-off patterns like "75% off", "Save 25%", etc.
            for text_node in container.stripped_strings:
                text = str(text_node)
                if len(text) < 100 and re.search(r'\d+%\s*(off|discount|save)?', text, re.I):
                    return text
            # Look for elements with discount/off/save in their CSS class
            for cls_pattern in [r'off', r'discount', r'save', r'deal', r'percent']:
                elems = container.find_all(attrs={'class': re.compile(cls_pattern, re.I)})
                for elem in elems:
                    text = elem.get_text(strip=True)
                    if text and len(text) < 100:
                        return text
            return ""  # Strict stop
        elif "size" in field_lower:
            # Look for data size patterns: 55 kB, 1.2 MB, 10 GB
            # Prioritize MB/GB/kB over 'file'
            size_patterns = [
                r'\d+\.?\d*\s*(kB|MB|GB|bytes|KB|kilobytes)', 
                r'\d+\s*file'
            ]
            for text_node in container.stripped_strings:
                text = str(text_node)
                if len(text) < 200:
                    for pattern in size_patterns:
                        match = re.search(pattern, text, re.I)
                        if match:
                            # For compound strings, try splitting by bullet points
                            segments = re.split(r'[·|•\n\t]', text)
                            for seg in segments:
                                if re.search(pattern, seg, re.I):
                                    return seg.strip()
                            return match.group(0).strip()
            return ""

        # 1b. Author/creator field: look for short-text links or elements near/after the title
        if "author" in field_lower or "creator" in field_lower or "by" == field_lower:
            # Check for elements with author/creator/owner in CSS class
            for cls_pattern in [r'author', r'creator', r'owner', r'user', r'by']:
                elems = container.find_all(attrs={'class': re.compile(cls_pattern, re.I)})
                for elem in elems:
                    text = elem.get_text(strip=True)
                    if text and 2 < len(text) < 80:
                        return text
            # Look for author-like anchors (short text, profile-like href)
            anchors = container.find_all('a')
            for a in anchors:
                atext = a.get_text(strip=True)
                ahref = a.get('href', '')
                if atext and 2 < len(atext) < 50:
                    if any(x in ahref.lower() for x in ['/user', '/profile', '/people', '/author', 'github.com']):
                        return atext
            # Last resort: first very short anchor text
            for a in anchors:
                atext = a.get_text(strip=True)
                if atext and 2 < len(atext) < 25:
                    return atext
            return ""

        # 2. Keyword matching on class/id/attributes
        for attr in ['class', 'id', 'itemprop', 'property']:
            for elem in container.find_all(attrs={attr: re.compile(re.escape(field_lower), re.I)}):
                text = elem.get_text(strip=True) or elem.get('content', '')
                if text and len(text) < 150:
                    return text

        # 2.5. Compound text keyword scanner: handles sites like Kaggle where metadata
        # is in a single text node like "· 55 kB · 10.9K downloads · 23 notebooks"
        field_keywords = field_lower.replace("number of ", "").replace("num ", "").replace("# of ", "").split()
        for elem in container.find_all(string=True):
            raw_text = elem.strip()
            if not raw_text or len(raw_text) > 500:
                continue
            # Split compound text by common separators
            segments = re.split(r'[·|•\n\t]', raw_text)
            for segment in segments:
                segment = segment.strip()
                for kw in field_keywords:
                    if kw in segment.lower() and len(segment) < 100:
                        return segment

        # 3. Regex on all text
        patterns = self.PATTERNS.get(field_lower, [])
        for pattern in patterns:
            matches = container.find_all(string=re.compile(pattern, re.I))
            if matches:
                text = matches[0].strip()
                if len(text) < 200:  # Avoid matching giant JS config blocks
                    return text

        return ""  # not found