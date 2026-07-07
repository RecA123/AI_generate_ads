from typing import Dict, List
from bs4 import BeautifulSoup
from requests_html import HTMLSession
import time


def _extract_field(elem, sel: str):
    if '@' in sel:
        css, attr = sel.split('@', 1)
    else:
        css, attr = sel, None
    target = elem.select_one(css) if css else elem
    if not target:
        return None
    if attr:
        return target.get(attr)
    return target.get_text(separator=' ', strip=True)


def scrape_with_requests_html(url: str, item_selector: str, fields: Dict[str, str], render: bool = False, sleep: float = 1.0) -> List[Dict]:
    session = HTMLSession()
    r = session.get(url)
    if render:
        try:
            r.html.render(sleep=sleep)
        except Exception:
            pass
    soup = BeautifulSoup(r.html.html or r.text, 'html.parser')
    out = []
    for el in soup.select(item_selector):
        d = {}
        for k, sel in fields.items():
            d[k] = _extract_field(el, sel)
        out.append(d)
    return out
