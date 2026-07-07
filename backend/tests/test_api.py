from app import api_list_hotspots, api_get_hotspot, api_generate, GenRequest


def test_hotspots_list_api_direct():
    data = api_list_hotspots()
    assert isinstance(data, list)


def test_detail_and_generate_api_direct():
    data = api_list_hotspots()
    assert len(data) > 0
    hid = data[0]["id"]
    detail = api_get_hotspot(hid)
    assert detail is not None

    req = GenRequest(hotspot_id=hid, product="测试产品", productFeatures="抗衰老", platform="小红书")
    res = api_generate(req)
    assert isinstance(res, dict)
    assert "generated" in res