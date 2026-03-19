from bs4 import BeautifulSoup, Tag
from collections import Counter, defaultdict
from typing import List, Optional
import hashlib

class DOMAnalyzer:
    def __init__(self, soup: BeautifulSoup):
        self.soup = soup

    def find_repeating_containers(self, min_repetitions=2) -> List[List[Tag]]:
        """
        Identify candidate record containers by looking for repeated patterns.
        Returns a list of groups of container elements.
        """
        # Strategy: Build a signature for each element based on its tag and classes.
        # Count occurrences of each signature; pick the most common among likely containers.
        element_signatures = []
        for elem in self.soup.find_all(True):  # all tags
            # Only consider elements that are likely containers (have children)
            if not list(elem.children):
                continue
            # Create signature: tag + sorted class list
            classes = sorted(elem.get('class', []))
            
            # Skip completely unclassed generic divs/spans
            if not classes and elem.name in ['div', 'span', 'li', 'td', 'tr']:
                continue
                
            sig_str = f"{elem.name}|{','.join(classes)}"
            sig_hash = hashlib.md5(sig_str.encode()).hexdigest()
            element_signatures.append((elem, sig_hash))

        # Count signature frequencies
        sig_counter = Counter(sig for _, sig in element_signatures)
        if not sig_counter:
            return []

        # Find all signatures meeting repetitions
        most_common = sig_counter.most_common()
        candidate_groups = []
        for sig, count in most_common:
            if count >= min_repetitions:
                # Group all elements with that signature
                containers = [elem for elem, s in element_signatures if s == sig]
                
                # STRICT NON-OVERLAPPING FILTER:
                # Drop any container that structurally wraps another container from this same group.
                # This guarantees we extract down to the individual item record level,
                # preventing an "outer grid row" from cross-pollinating extraction across multiple child products.
                leaf_containers = []
                for c1 in containers:
                    is_parent = False
                    for c2 in containers:
                        if c1 != c2 and c1 in c2.parents:
                            is_parent = True
                            break
                    if not is_parent:
                        leaf_containers.append(c1)
                        
                if len(leaf_containers) >= min_repetitions:
                    candidate_groups.append(leaf_containers)
                
        return candidate_groups

    def get_container_signature(self, container: Tag) -> dict:
        """Generate a signature for a container to use in pattern matching."""
        classes = set()
        tags = set()
        for elem in container.find_all(True):
            tags.add(elem.name)
            classes.update(elem.get('class', []))
        return {"classes": list(classes), "tags": list(tags)}