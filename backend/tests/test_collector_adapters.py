import json
from types import SimpleNamespace
import collector
from collector_adapters import parse_by_platform


class DummyResp:
    def __init__(self, js=None, text=''):
        self._js = js
        self.text = text

    def json(self):
        if self._js is None:
            raise ValueError('no json')
        return self._js

    def raise_for_status(self):
        return None


def test_parse_xiaohongshu_adapter(monkeypatch):
    sample = {'notes':[{'id':'x1','title':'种草笔记','exposure':1000,'summary':'内容'}]}
    got = parse_by_platform('小红书', sample)
    assert isinstance(got, list)
    assert got[0]['id'] == 'x1'


def test_collect_all_http_with_platform(monkeypatch):
    # mock requests.get to return a Xiaohongshu-like payload
    def fake_get(url, timeout=6):
        return DummyResp(js={'notes':[{'id':'h_http','title':'来自HTTP'}]})

    monkeypatch.setattr(collector.requests, 'get', fake_get)
    sources = [{'type':'http','url':'http://example.com/api','platform':'小红书'}]
    items = collector.collect_all(sources)
    assert any(i.get('id') == 'h_http' for i in items)
