from generator import set_modelscope_credentials, generate_marketing

def main():
    # 直接使用提供的 ModelScope 凭据
    set_modelscope_credentials(
        key='ms-d36b24a6-f27e-4e0c-bef8-654d5e4b087e',
        base_url='https://api-inference.modelscope.cn/v1',
        model='deepseek-ai/DeepSeek-V3.2',
    )

    hotspot = {
        'id':'demo1',
        'title':'绿色出行倡导',
        'platform':'微博',
        'summary':'鼓励市民使用公共交通与低碳出行',
        'exposure':30000,
        'interaction_rate':0.06,
        'audience_match':0.6,
        'ltv_cac':0.3,
        'brand_fit':0.8,  # 提高品牌契合度
        'mainstream_alignment':0.95,
        'social_impact':0.9,
        'emotional_resonance':0.7,
        'beauty_relevance': 0.4,  # 美妆相关性
        'women_empowerment': 0.7,  # 女性赋能
        'sustainability': 0.8,     # 可持续发展
        'ingredient_focus': 0.5,   # 成分关注度
        'commercial': 55,
        'social': 90,
    }

    print('发送请求到雅诗兰黛专用AI模型...')
    try:
        result = generate_marketing(hotspot, '小棕瓶精华', '微博')
        print('\n---- 雅诗兰黛AI模型响应 ----\n')
        print(result)
    except Exception as e:
        print('请求失败:', e)

if __name__ == '__main__':
    main()