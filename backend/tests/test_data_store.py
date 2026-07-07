from data_store import refresh_sample_data, list_hotspots, get_hotspot, HOTSPOTS_FILE
import os


def test_refresh_and_list(tmp_path):
    # run refresh (writes sample file)
    refresh_sample_data()
    items = list_hotspots()
    assert isinstance(items, list)
    assert len(items) >= 1
    # ensure sorted by combined
    comps = [it.get("combined", 0) for it in items]
    assert comps == sorted(comps, reverse=True)


def test_get_hotspot_exists():
    items = list_hotspots()
    hid = items[0]["id"]
    h = get_hotspot(hid)
    assert h is not None
    assert h["id"] == hid
