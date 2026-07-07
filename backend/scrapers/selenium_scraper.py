from typing import Dict, List
from bs4 import BeautifulSoup
from webdriver_manager.chrome import ChromeDriverManager
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
import time


def _extract_field(elem, sel: str):
    # support "selector@attr" syntax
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


def scrape_with_selenium(url: str, item_selector: str, fields: Dict[str, str], headless: bool = True, scroll_times: int = 1, wait: float = 1.0) -> List[Dict]:
    """Use selenium to load the page and parse items via BeautifulSoup.

    - `item_selector` is a CSS selector selecting each result item
    - `fields` maps desired field names to CSS selectors (or "selector@attr")
    """
    opts = Options()
    if headless:
        opts.add_argument('--headless=new')
        opts.add_argument('--disable-gpu')
    opts.add_argument('--no-sandbox')
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=opts)

    try:
        driver.get(url)
        time.sleep(wait)
        for _ in range(scroll_times):
            driver.execute_script('window.scrollTo(0, document.body.scrollHeight);')
            time.sleep(wait)
        html = driver.page_source
        soup = BeautifulSoup(html, 'html.parser')
        items = []
        for el in soup.select(item_selector):
            d = {}
            for k, sel in fields.items():
                d[k] = _extract_field(el, sel)
            items.append(d)
        return items
    finally:
        driver.quit()
