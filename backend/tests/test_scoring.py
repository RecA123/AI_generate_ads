from scoring import score_hotspot


def test_score_keys_and_ranges():
    item = {
        "exposure": 50000,
        "interaction_rate": 0.05,
        "audience_match": 0.7,
        "ltv_cac": 0.6,
        "brand_fit": 0.8,
        "mainstream_alignment": 0.9,
        "social_impact": 0.4,
        "emotional_resonance": 0.6,
    }
    s = score_hotspot(item)
    assert set(["commercial", "social", "combined"]).issubset(s.keys())
    assert 0.0 <= s["commercial"] <= 100.0
    assert 0.0 <= s["social"] <= 100.0
    assert 0.0 <= s["combined"] <= 100.0
