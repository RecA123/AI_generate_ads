from typing import Dict

def score_hotspot(item: Dict) -> Dict:
    """Compute commercial, social and combined scores from item metrics.

    Expected keys in item (fall back to defaults if missing):
    - exposure (曝光量, float)
    - interaction_rate (互动率, 0-1)
    - audience_match (受众匹配度, 0-1)
    - ltv_cac (LTV/CAC健康度, 0-1)
    - brand_fit (品牌契合度, 0-1)
    - mainstream_alignment (主流价值观契合度, 0-1)
    - social_impact (社会正向影响潜力, 0-1)
    - emotional_resonance (情感共鸣深度, 0-1)
    - beauty_relevance (美妆相关性, 0-1)
    - women_empowerment (女性赋能相关度, 0-1)
    - sustainability (可持续发展相关度, 0-1)
    - ingredient_focus (成分关注度, 0-1)
    """
    exposure = float(item.get("exposure", 1000))
    interaction_rate = float(item.get("interaction_rate", 0.02))
    audience_match = float(item.get("audience_match", 0.5))
    ltv_cac = float(item.get("ltv_cac", 0.5))
    brand_fit = float(item.get("brand_fit", 0.5))

    mainstream_alignment = float(item.get("mainstream_alignment", 0.8))
    social_impact = float(item.get("social_impact", 0.5))
    emotional_resonance = float(item.get("emotional_resonance", 0.5))
    
    # 新增美妆行业特定指标
    beauty_relevance = float(item.get("beauty_relevance", 0.3))  # 降低默认美妆相关性
    women_empowerment = float(item.get("women_empowerment", 0.4))  # 降低默认女性赋能相关度
    sustainability = float(item.get("sustainability", 0.3))  # 降低默认可持续性
    ingredient_focus = float(item.get("ingredient_focus", 0.3))  # 降低默认成分关注度

    # 根据标题内容调整评分
    title = item.get("title", "").lower()
    summary = item.get("summary", "").lower()
    
    # 美妆相关关键词
    beauty_keywords = ['美妆', '护肤', '美容', '化妆品', '精华', '面霜', '面膜', '防晒', 
                      '彩妆', '口红', '粉底', '眼部护理', '抗衰老', '美白', '成分', 
                      '敏感肌', '医美', '美容仪', '雅诗兰黛', '兰蔻', 'SK-II', '雅诗兰黛',
                      '护肤心得', '化妆', '妆容', '保养', '洁面', '爽肤水', '乳液', '眼霜',
                      '唇膏', 'BB霜', 'CC霜', '遮瑕', '散粉', '腮红', '修容', '眉笔',
                      '睫毛膏', '卸妆', '化妆水', '原液', '精华液', '面霜', '眼霜']
    
    # 女性赋能相关关键词
    women_keywords = ['女性', '职场女性', '女性力量', '女性成长', '女性独立', '她力量', 
                     '她经济', '女权', '女性领导力', '女性创业', '女企业家', '女性健康',
                     '女性教育', '女性权利', '性别平等', '女性赋权', '女性发展', '女子',
                     '女士', '女童', '妈妈', '母亲', '职场妈妈', '女性榜样']
    
    # 可持续发展相关关键词
    sustainability_keywords = ['可持续', '环保', '绿色', '回收', '生态', '节能', '减排',
                              '低碳', '新能源', '循环经济', '生物多样性', '碳中和', '碳达峰',
                              '绿色生活', '环保材料', '可再生', '零废弃', '环保意识', '生态友好']
    
    # 成分关注相关关键词
    ingredient_keywords = ['成分', '配方', '科技', '研发', '活性物', '专利', '天然',
                         '有机', '植物', '草本', '萃取', '实验室', '科研', '技术',
                         '创新', '安全', '温和', '敏感', '无添加', '纯净', '天然提取',
                         '植物萃取', '科学配方', '实验室研发', '护肤科技']
    
    # 根据关键词更新评分
    for keyword in beauty_keywords:
        if keyword in title or keyword in summary:
            beauty_relevance = min(1.0, beauty_relevance + 0.3)
    
    for keyword in women_keywords:
        if keyword in title or keyword in summary:
            women_empowerment = min(1.0, women_empowerment + 0.3)
    
    for keyword in sustainability_keywords:
        if keyword in title or keyword in summary:
            sustainability = min(1.0, sustainability + 0.3)
    
    for keyword in ingredient_keywords:
        if keyword in title or keyword in summary:
            ingredient_focus = min(1.0, ingredient_focus + 0.3)

    # 商业价值四指标加权
    # 流量规模按对数缩放以抑制极端值影响
    import math

    flow_score = math.log1p(exposure) / 10.0  # 0..大约
    interaction_score = interaction_rate * 5.0
    audience_score = audience_match * 3.0
    conversion_score = ltv_cac * 4.0
    
    # 美妆行业特定商业价值评分
    beauty_commercial_score = (beauty_relevance * 0.3 + ingredient_focus * 0.2)
    commercial_raw = (0.35 * flow_score + 0.25 * interaction_score + 
                     0.2 * audience_score + 0.2 * conversion_score) * (1 + beauty_commercial_score)

    # 归一化商业分到0-100
    commercial = max(0.0, min(100.0, commercial_raw * 10))

    # 社会价值五指标加权（针对雅诗兰黛价值观）
    # 主流价值观契合度 + 社会正向影响潜力 + 情感共鸣深度 + 女性赋能 + 可持续发展
    social_raw = (0.25 * mainstream_alignment + 0.25 * social_impact + 
                  0.2 * emotional_resonance + 0.2 * women_empowerment + 
                  0.1 * sustainability)
    social = max(0.0, min(100.0, social_raw * 100))

    # 综合得分：商业价值权重0.5，社会价值权重0.5（平衡商业与社会责任）
    combined = round(0.5 * commercial + 0.5 * social, 2)

    return {
        "commercial": round(commercial, 2),
        "social": round(social, 2),
        "combined": combined,
        # 返回行业特定指标用于前端显示
        "beauty_relevance": round(beauty_relevance * 100, 2),
        "women_empowerment": round(women_empowerment * 100, 2),
        "sustainability": round(sustainability * 100, 2),
        "ingredient_focus": round(ingredient_focus * 100, 2)
    }