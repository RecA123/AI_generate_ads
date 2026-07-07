import json
from pathlib import Path
from collector import collect_from_file, collect_all


def test_collect_from_file(tmp_path):
    p = tmp_path / "test.json"
    data = [{"id":"a1","title":"t1"}]
    p.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
    got = collect_from_file(str(p))
    assert isinstance(got, list)
    assert got[0]["id"] == "a1"


def test_collect_all_file_sources(tmp_path):
    p1 = tmp_path / "a.json"
    p2 = tmp_path / "b.json"
    p1.write_text(json.dumps([{"id":"a1"}], ensure_ascii=False), encoding='utf-8')
    p2.write_text(json.dumps([{"id":"b1"}], ensure_ascii=False), encoding='utf-8')
    sources = [{"type":"file","path":str(p1)}, {"type":"file","path":str(p2)}]
    all_items = collect_all(sources)
    ids = {i.get('id') for i in all_items}
    assert ids == {"a1","b1"}
