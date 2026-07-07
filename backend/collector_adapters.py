from typing import List, Dict, Any


def parse_xiaohongshu(payload: Any) -> List[Dict]:
    """Parse Xiaohongshu-like payloads into normalized hotspot dicts."""
    out = []
    try:
        data = payload
        # if payload is response.json() dict
        notes = data.get('notes') or data.get('items') or []
        for n in notes:
            out.append({
                'id': n.get('id') or n.get('note_id'),
                'title': n.get('title') or n.get('desc') or n.get('content', '')[:40],
                'platform': '小红书',
                'exposure': n.get('exposure', 0),
                'interaction_rate': n.get('interaction_rate', 0.02),
                'summary': n.get('summary') or n.get('desc') or '',
            })
    except Exception:
        pass
    return out


def parse_douyin(payload: Any) -> List[Dict]:
    out = []
    try:
        data = payload
        awemes = data.get('aweme_list') or data.get('items') or []
        for a in awemes:
            out.append({
                'id': a.get('aweme_id') or a.get('id'),
                'title': a.get('desc') or a.get('title') or '',
                'platform': '抖音',
                'exposure': a.get('play_count', 0),
                'interaction_rate': a.get('interaction_ratio', 0.03),
                'summary': a.get('desc', ''),
            })
    except Exception:
        pass
    return out


def parse_weibo(payload: Any) -> List[Dict]:
    out = []
    try:
        data = payload
        statuses = data.get('statuses') or data.get('posts') or []
        for s in statuses:
            out.append({
                'id': str(s.get('id')),
                'title': (s.get('text') or '')[:60],
                'platform': '微博',
                'exposure': s.get('reposts_count', 0) + s.get('attitudes_count', 0),
                'interaction_rate': 0.02,
                'summary': s.get('text', ''),
            })
    except Exception:
        pass
    return out


def parse_by_platform(platform: str, payload: Any) -> List[Dict]:
    p = (platform or '').lower()
    if '小红书' in platform or 'xiaohongshu' in p or 'red' in p:
        return parse_xiaohongshu(payload)
    if '抖音' in platform or 'douyin' in p or 'tiktok' in p:
        return parse_douyin(payload)
    if '微博' in platform or 'weibo' in p:
        return parse_weibo(payload)
    # fallback: if payload is already a list of normalized dicts
    if isinstance(payload, list):
        return payload
    # if dict containing items
    if isinstance(payload, dict):
        items = payload.get('items') or payload.get('data') or []
        if isinstance(items, list):
            return items
    return []
