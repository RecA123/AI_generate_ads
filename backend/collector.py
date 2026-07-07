import json
from pathlib import Path
from typing import List, Dict
import requests
from collector_adapters import parse_by_platform


def collect_from_file(path: str) -> List[Dict]:
    p = Path(path)
    if not p.exists():
        return []
    try:
        with p.open('r', encoding='utf-8') as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
            # if single object, wrap
            if isinstance(data, dict):
                return [data]
    except Exception:
        return []
    return []


def collect_from_http(url: str, timeout: int = 6) -> List[Dict]:
    try:
        r = requests.get(url, timeout=timeout)
        r.raise_for_status()
        # attempt to parse JSON
        try:
            data = r.json()
            # if the JSON is a list or dict, normalize to list
            if isinstance(data, list):
                return data
            if isinstance(data, dict):
                # if it's already a normalized container, try adapters externally
                return [data]
        except Exception:
            # fallback: return text in a dict
            return [{'text': r.text}]
    except Exception:
        return []
    return []


def collect_from_http_platform(url: str, platform: str, timeout: int = 6) -> List[Dict]:
    try:
        r = requests.get(url, timeout=timeout)
        r.raise_for_status()
        try:
            data = r.json()
        except Exception:
            data = {'text': r.text}
        return parse_by_platform(platform, data)
    except Exception:
        return []


def collect_all(sources: List[Dict]) -> List[Dict]:
    """Collect items from configured sources.

    Each source is a dict: {"type": "file"|"http", "path": "..." or "url": "..."}
    """
    out = []
    for s in sources:
        t = s.get('type')
        if t == 'file':
            out.extend(collect_from_file(s.get('path', '')))
        elif t == 'http':
            platform = s.get('platform')
            if platform:
                out.extend(collect_from_http_platform(s.get('url', ''), platform))
            else:
                out.extend(collect_from_http(s.get('url', '')))
        elif t == 'selenium':
            # expect keys: url, item_selector, fields(dict)
            url = s.get('url')
            sel = s.get('item_selector')
            fields = s.get('fields', {})
            if url and sel and fields:
                try:
                    from scrapers.selenium_scraper import scrape_with_selenium
                    out.extend(scrape_with_selenium(url, sel, fields, headless=s.get('headless', True), scroll_times=s.get('scroll_times', 1)))
                except Exception:
                    pass
        elif t == 'requests-html':
            url = s.get('url')
            sel = s.get('item_selector')
            fields = s.get('fields', {})
            if url and sel and fields:
                try:
                    from scrapers.requests_html_scraper import scrape_with_requests_html
                    out.extend(scrape_with_requests_html(url, sel, fields, render=s.get('render', False)))
                except Exception:
                    pass
    return out
