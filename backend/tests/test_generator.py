from generator import generate_marketing


def test_generate_contains_product_and_platform():
    hotspot = {"title":"测试热点","summary":"测试摘要","commercial":70,"social":80}
    out = generate_marketing(hotspot, "测试产品", "抗衰老", "小红书")
    assert isinstance(out, str)
    assert "测试产品" in out
    assert "抗衰老" in out
    assert "小红书" in out or "平台" in out


def test_generate_social_hint():
    hotspot = {"title":"公益话题","summary":"有公益属性","commercial":30,"social":90}
    out = generate_marketing(hotspot, "爱心商品", "温和配方", "微博")
    # 对高社会价值热点，应包含正向/公益类建议
    assert "公益" in out or "正向" in out or "价值" in out