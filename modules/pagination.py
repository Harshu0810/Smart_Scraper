from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, parse_qs, urlencode
import re
from typing import Optional

class PaginationDetector:
    def __init__(self, base_url: str, soup: BeautifulSoup):
        self.base_url = base_url
        self.soup = soup

    def detect_next_url(self) -> Optional[str]:
        """Find the URL of the 'next' page dynamically from current soup."""
        next_selectors = [
            'a:contains("Next")',
            'a:contains("next")',
            'a:contains("»")',
            'a[rel="next"]',
            'a[aria-label*="Next"]',
            'a[aria-label*="next"]',
            '[aria-label*="Next Page"]',
            '[aria-label*="Next page"]',
            'li.pagination a:last-child',
            'a.next',
            'a.next-page',
            'li.next a',
            'button.pagination-next',
            'button[aria-label*="Next"]'
        ]
        
        # 1. Try CSS Selectors
        for selector in next_selectors:
            try:
                if ':contains' in selector:
                    text_to_find = selector.split('("')[1].split('")')[0]
                    links = self.soup.find_all('a', string=re.compile(text_to_find, re.I))
                    if links:
                        return urljoin(self.base_url, links[0].get('href', ''))
                else:
                    link = self.soup.select_one(selector)
                    if link and link.get('href'):
                        return urljoin(self.base_url, link['href'])
            except:
                continue

        # 2. Look for page links in pagination block
        pagination_block = self.soup.find(['ul', 'div', 'nav'], class_=re.compile(r'pagination|pager|nav-links', re.I))
        if pagination_block:
            links = pagination_block.find_all('a')
            for i, a in enumerate(links):
                classes = a.get('class', [])
                if 'current' in classes or 'active' in classes or a.has_attr('aria-current'):
                    if i+1 < len(links):
                        return urljoin(self.base_url, links[i+1].get('href'))

        # 3. Try URL pattern fallback: page=2 or /page/2/ or ?p=2
        parsed = urlparse(self.base_url)
        query_params = parse_qs(parsed.query)
        
        # Look for common page parameters
        page_params = ['page', 'p', 'pg', 'start', 'offset']
        found_param = None
        for p in page_params:
            if p in query_params:
                found_param = p
                break
        
        if found_param is not None:
            try:
                current_val = int(query_params[found_param][0])
                # Handle offset-based pagination (e.g. start=20)
                increment = 10 if found_param in ['start', 'offset'] else 1
                query_params[found_param] = [str(current_val + increment)]
                new_query = urlencode(query_params, doseq=True)
                return parsed._replace(query=new_query).geturl()
            except ValueError:
                pass
        else:
            # If no page param found, try adding page=2 as a desperate fallback
            # but only if we are on Page 1 (no param)
            new_params = query_params.copy()
            new_params['page'] = ['2']
            new_query = urlencode(new_params, doseq=True)
            return parsed._replace(query=new_query).geturl()

        return None