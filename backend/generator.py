import os
from typing import Dict, Optional

# 可通过程序直接设置 ModelScope 凭据（直接使用值，而非依赖环境变量）
MODELSCOPE_API_KEY: Optional[str] = None
MODELSCOPE_BASE_URL: str = "https://api-inference.modelscope.cn/v1"
MODELSCOPE_MODEL: str = "deepseek-ai/DeepSeek-V3.2"


def set_modelscope_credentials(key: str, base_url: Optional[str] = None, model: Optional[str] = None):
    """在运行时直接设置 ModelScope 凭据（不使用环境变量）。

    用法示例：
        from generator import set_modelscope_credentials
        set_modelscope_credentials('ms-xxxx-...')
    """
    global MODELSCOPE_API_KEY, MODELSCOPE_BASE_URL, MODELSCOPE_MODEL
    MODELSCOPE_API_KEY = key
    if base_url:
        MODELSCOPE_BASE_URL = base_url
    if model:
        MODELSCOPE_MODEL = model


def _mock_llm(hotspot: Optional[Dict], product: str, productFeatures: str, platform: str) -> str:
    # 基于热点的商业/社会分数与摘要构建一段更自然的文案（占位的"AI"生成器）
    parts = []
    title = hotspot.get("title") if hotspot else "热点话题"
    summary = hotspot.get("summary", "") if hotspot else ""
    
    # 检查是否与美妆行业相关
    beauty_relevance = hotspot.get("beauty_relevance", 0) if hotspot else 0
    women_empowerment = hotspot.get("women_empowerment", 0) if hotspot else 0
    sustainability = hotspot.get("sustainability", 0) if hotspot else 0
    ingredient_focus = hotspot.get("ingredient_focus", 0) if hotspot else 0

    parts.append(f"基于当前{platform}热议：『{title}』，我们为雅诗兰黛产品“{product}”(特点：{productFeatures})构思了以下发布方案：")

    # 场景与卖点
    if summary:
        parts.append(f"场景化切入：{summary}。将雅诗兰黛产品特点“{productFeatures}”放到上述场景中，突出使用便捷与情感价值。")
    else:
        parts.append(f"场景化切入：以用户核心痛点为切入，突出雅诗兰黛产品“{product}”的“{productFeatures}”特点，直接收益与使用场景。")

    # 如果是美妆相关话题，增加特定内容
    if beauty_relevance > 0.5:
        parts.append(f"美妆行业关联度：该话题与美妆行业关联度较高({beauty_relevance*100:.1f}%)，适合推广雅诗兰黛“{productFeatures}”相关产品。")
        if ingredient_focus > 0.6:
            parts.append(f"成分关注点：当前话题对护肤成分关注度较高，可突出雅诗兰黛产品“{product}”的核心成分和“{productFeatures}”功效。")
        if women_empowerment > 0.6:
            parts.append("女性赋能角度：话题与女性成长、独立等价值观契合，可突出雅诗兰黛女性赋能理念。")

    # 根据可持续性相关度添加内容
    if sustainability > 0.6:
        parts.append(f"可持续发展角度：可突出雅诗兰黛产品的环保理念、可持续包装或社会责任实践，结合“{productFeatures}”特点。")

    # 根据商业和社会分数加入正向引导
    parts.append(f"价值观嵌入：传递积极情感（关怀、成长、共情），结合“{productFeatures}”特点，增强用户共鸣并促成分享。")

    parts.append("示例文案：")
    parts.append(f"在《{title}》的讨论热潮中，雅诗兰黛{product} 用“{productFeatures}”核心卖点帮助你更轻松地完成××场景。邀请大家一起参与并分享真实体验，共同推动正向影响。")

    return "\n".join(parts)


def generate_marketing(hotspot: Optional[Dict], product: str, productFeatures: str, platform: str, model: Optional[str] = None,
                       modelscope_key: Optional[str] = None, modelscope_base_url: Optional[str] = None,
                       modelscope_model: Optional[str] = None, structured: bool = False):
    """生成营销文案：

    - 若环境变量 `OPENAI_API_KEY` 存在并且 `openai` 包可用，将尝试调用 OpenAI（如未配置则回退到本地 mock）。
    - `hotspot` 中会包含评分与摘要，用以引导生成器输出更契合商业/社会价值的文案。
    """
    # 确定要使用的模型
    selected_model = model or modelscope_model or MODELSCOPE_MODEL or os.environ.get("MODELSCOPE_MODEL")
    
    # 只使用DeepSeek模型
    if "deepseek" in selected_model.lower():
        return _generate_with_deepseek(hotspot, product, productFeatures, platform, selected_model, modelscope_key, modelscope_base_url, structured)
    else:
        # 如果不是DeepSeek模型，仍然使用DeepSeek
        selected_model = MODELSCOPE_MODEL
        return _generate_with_deepseek(hotspot, product, productFeatures, platform, selected_model, modelscope_key, modelscope_base_url, structured)


def _generate_with_deepseek(hotspot, product, productFeatures, platform, model, modelscope_key, modelscope_base_url, structured):
    """使用DeepSeek模型生成文案"""
    # 优先使用调用参数；其次使用模块内设置；最后回退到环境变量
    modelscope_key = modelscope_key or MODELSCOPE_API_KEY or os.environ.get("MODELSCOPE_API_KEY") or os.environ.get("MS_API_KEY")
    base_url = modelscope_base_url or MODELSCOPE_BASE_URL or os.environ.get("MODELSCOPE_BASE_URL")
    
    if not modelscope_key:
        return _mock_llm(hotspot or {}, product, productFeatures, platform)
    
    try:
        from openai import OpenAI

        client = OpenAI(base_url=base_url or "https://api-inference.modelscope.cn/v1", api_key=modelscope_key)

        # 构建系统提示，针对雅诗兰黛品牌进行优化
        sys_prompt = (
            "你是雅诗兰黛品牌的专业营销文案写手，擅长为社媒热点生成正向、合规且可转化的营销文案。"
            " 输出需兼顾商业适配性与社会价值引导，传递品牌核心价值观（赋能女性、科技创新、可持续发展、品质至上），"
            " 避免任何违规、误导或极端观点。文案应体现科学护肤理念、成分专业性、女性赋能等品牌特色。"
        )
        
        # 收集热点的行业特定指标
        beauty_relevance = hotspot.get("beauty_relevance", 0) if hotspot else 0
        women_empowerment = hotspot.get("women_empowerment", 0) if hotspot else 0
        sustainability = hotspot.get("sustainability", 0) if hotspot else 0
        ingredient_focus = hotspot.get("ingredient_focus", 0) if hotspot else 0
        
        # 构建用户提示，包含美妆行业特定信息
        user_prompt = (
            f"热点信息：{hotspot}\n"
            f"产品名称：{product}\n"
            f"产品特点：{productFeatures}\n"
            f"平台：{platform}\n"
            f"美妆行业相关性：{beauty_relevance*100:.1f}%\n"
            f"女性赋能相关度：{women_empowerment*100:.1f}%\n"
            f"可持续发展相关度：{sustainability*100:.1f}%\n"
            f"成分关注度：{ingredient_focus*100:.1f}%\n"
            "请基于商业价值和社会价值生成一段可直接发布的雅诗兰黛品牌营销文案，突出产品特点，结合热点背景，突出雅诗兰黛品牌价值观，附上1-2条传播要点。"
        )

        extra_body = {"enable_thinking": True}
        resp = client.chat.completions.create(
            model=model,
            messages=[{"role": "system", "content": sys_prompt}, {"role": "user", "content": user_prompt}],
            stream=False,
            extra_body=extra_body,
        )

        # response.choices[0].message may be an object or dict
        choice = resp.choices[0]
        msg = getattr(choice, 'message', None) or (choice.get('message') if isinstance(choice, dict) else None)
        reasoning = None
        content = None
        if msg is not None:
            # try attribute access then dict access
            reasoning = getattr(msg, 'reasoning_content', None) or (msg.get('reasoning_content') if isinstance(msg, dict) else None)
            content = getattr(msg, 'content', None) or (msg.get('content') if isinstance(msg, dict) else None)

        source = model  # 返回实际使用的模型
        if structured:
            return {
                'content': (str(content) if content else ''),
                'reasoning': (str(reasoning) if reasoning else ''),
                'source': source,
            }
        out_parts = []
        if reasoning:
            out_parts.append(str(reasoning))
            out_parts.append('\n--- 推理结束，正文如下 ---\n')
        if content:
            out_parts.append(str(content))
        result_text = "\n".join(out_parts).strip()
        if result_text:
            return result_text
    except Exception as e:
        print(f"DeepSeek模型调用失败: {e}")
        # 如果调用失败，返回本地mock
        mock_text = _mock_llm(hotspot or {}, product, platform)
        if structured:
            return {'content': mock_text, 'reasoning': '', 'source': 'mock'}
        return mock_text
