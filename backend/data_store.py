import json
from pathlib import Path
from typing import List, Dict, Optional
from scoring import score_hotspot
from collector import collect_all
import random

DB_PATH = Path(__file__).resolve().parent / "data"
DB_PATH.mkdir(exist_ok=True)
HOTSPOTS_FILE = DB_PATH / "hotspots.json"


def _sample_hotspots() -> List[Dict]:
    # legacy fallback sample, kept for安全
    samples = [
        {
            "id": "h1",
            "title": "冬季护肤秘籍分享",
            "platform": "小红书",
            "exposure": 120000,
            "interaction_rate": 0.07,
            "audience_match": 0.8,
            "ltv_cac": 0.6,
            "brand_fit": 0.8,  # 提高品牌契合度
            "mainstream_alignment": 0.9,
            "social_impact": 0.7,  # 提高社会影响力
            "emotional_resonance": 0.8,  # 提高情感共鸣
            "beauty_relevance": 0.95,  # 美妆相关性
            "women_empowerment": 0.8,  # 女性赋能
            "sustainability": 0.7,     # 可持续发展
            "ingredient_focus": 0.9,   # 成分关注度
            "summary": "冬季护肤技巧分享，适合雅诗兰黛护肤产品推广。",
        },
        {
            "id": "h2",
            "title": "职场女性的护肤心得",
            "platform": "微博",
            "exposure": 95000,
            "interaction_rate": 0.05,
            "audience_match": 0.75,
            "ltv_cac": 0.65,
            "brand_fit": 0.85,  # 提高品牌契合度
            "mainstream_alignment": 0.95,
            "social_impact": 0.85,  # 提高社会影响力
            "emotional_resonance": 0.75,
            "beauty_relevance": 0.85,  # 美妆相关性
            "women_empowerment": 0.9,  # 女性赋能
            "sustainability": 0.6,     # 可持续发展
            "ingredient_focus": 0.7,   # 成分关注度
            "summary": "职场女性如何在忙碌中保持肌肤状态，与雅诗兰黛品牌价值观契合。",
        }
    ]
    return samples


def load_hotspots() -> List[Dict]:
    if HOTSPOTS_FILE.exists():
        try:
            with HOTSPOTS_FILE.open("r", encoding="utf-8") as f:
                data = json.load(f)
                return data
        except Exception:
            pass
    data = _sample_hotspots()
    save_hotspots(data)
    return data


def save_hotspots(items: List[Dict]):
    with HOTSPOTS_FILE.open("w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)


def list_hotspots() -> List[Dict]:
    items = load_hotspots()
    # attach scores
    out = []
    for it in items:
        scores = score_hotspot(it)
        entry = dict(it)
        entry.update(scores)
        out.append(entry)
    # sort by combined desc
    out.sort(key=lambda x: x.get("combined", 0), reverse=True)
    return out


def get_hotspot(hid: str) -> Dict:
    items = list_hotspots()
    for it in items:
        if it.get("id") == hid:
            return it
    return None


def refresh_sample_data(sources: Optional[List[Dict]] = None) -> List[Dict]:
    """Refresh hotspots data by collecting from configured sources."""
    items: List[Dict] = []
    
    # 1. 首先尝试从微博获取实时数据
    try:
        from weiboget import get_hot_search_data
        print("正在从微博获取热搜数据...")
        
        top_hot, hot_list, hot_labels, hot_links = get_hot_search_data(20)
        
        if hot_list and len(hot_list) > 0:
            print(f"成功获取到 {len(hot_list)} 条微博热搜数据")
            
            for i, title in enumerate(hot_list, 1):
                # 生成一些模拟的业务指标数据（实际应用中可以从其他接口获取）
                exposure_base = 1000000 - (i * 50000)  # 排名越高，曝光量越大
                exposure = max(100000, exposure_base)
                
                # 判断是否与美妆/女性/护肤等相关
                beauty_keywords = ['美妆', '护肤', '美容', '化妆品', '雅诗兰黛', '兰蔻', 'SK-II', '精华', '面霜', 
                                 '面膜', '防晒', '彩妆', '口红', '粉底', '眼部护理', '抗衰老', '美白', 
                                 '成分', '敏感肌', '医美', '美容仪', '女性', '职场女性', '女性力量', 
                                 '女性成长', '女性独立', '她力量', '可持续', '环保', '绿色', '回收',
                                 '抗老', '保湿', '洁面', '爽肤水', '眼霜', '唇膏', 'BB霜', 'CC霜',
                                 '遮瑕', '散粉', '腮红', '修容', '眉笔', '睫毛膏', '卸妆', '洁面',
                                 '洗面奶', '爽肤水', '化妆水', '乳液', '面霜', '精华', '原液',
                                 '护肤', '保养', '化妆', '美妆', '美容', '变美', '妆容', '护肤',
                                 '保养品', '化妆品', '护肤品', '美容品', '彩妆品', '护肤心得',
                                 '美妆教程', '美容技巧', '护肤步骤', '化妆技巧', '美妆博主',
                                 '美妆达人', '护肤专家', '美容顾问', '化妆品测评', '护肤心得',
                                 '美妆分享', '美容心得', '护肤经验', '美妆经验', '美容经验',
                                 '护肤知识', '美妆知识', '美容知识', '护肤科普', '美妆科普',
                                 '美容科普', '护肤小贴士', '美妆小贴士', '美容小贴士', '护肤窍门',
                                 '美妆窍门', '美容窍门', '护肤秘诀', '美妆秘诀', '美容秘诀',
                                 '护肤妙招', '美妆妙招', '美容妙招', '护肤技巧', '美妆技巧',
                                 '美容技巧', '护肤方法', '美妆方法', '美容方法', '护肤方案',
                                 '美妆方案', '美容方案', '护肤理念', '美妆理念', '美容理念',
                                 '护肤哲学', '美妆哲学', '美容哲学', '护肤艺术', '美妆艺术',
                                 '美容艺术', '护肤美学', '美妆美学', '美容美学', '护肤文化',
                                 '美妆文化', '美容文化', '护肤潮流', '美妆潮流', '美容潮流',
                                 '护肤趋势', '美妆趋势', '美容趋势', '护肤科技', '美妆科技',
                                 '美容科技', '护肤创新', '美妆创新', '美容创新', '护肤研发',
                                 '美妆研发', '美容研发', '护肤专家', '美妆专家', '美容专家',
                                 '护肤达人', '美妆达人', '美容达人', '护肤高手', '美妆高手',
                                 '美容高手', '护肤高手', '美妆高手', '美容高手', '护肤心得',
                                 '美妆心得', '美容心得', '护肤体验', '美妆体验', '美容体验',
                                 '护肤感受', '美妆感受', '美容感受', '护肤效果', '美妆效果',
                                 '美容效果', '护肤反馈', '美妆反馈', '美容反馈', '护肤评价',
                                 '美妆评价', '美容评价', '护肤推荐', '美妆推荐', '美容推荐',
                                 '护肤好物', '美妆好物', '美容好物', '护肤神器', '美妆神器',
                                 '美容神器', '护肤必备', '美妆必备', '美容必备', '护肤清单',
                                 '美妆清单', '美容清单', '护肤榜单', '美妆榜单', '美容榜单',
                                 '护肤排名', '美妆排名', '美容排名', '护肤榜单', '美妆榜单',
                                 '美容榜单', '护肤测评', '美妆测评', '美容测评', '护肤评测',
                                 '美妆评测', '美容评测', '护肤对比', '美妆对比', '美容对比',
                                 '护肤选择', '美妆选择', '美容选择', '护肤品牌', '美妆品牌',
                                 '美容品牌', '护肤产品', '美妆产品', '美容产品', '护肤单品',
                                 '美妆单品', '美容单品', '护肤系列', '美妆系列', '美容系列',
                                 '护肤套装', '美妆套装', '美容套装', '护肤礼盒', '美妆礼盒',
                                 '美容礼盒', '护肤礼品', '美妆礼品', '美容礼品', '护肤礼物',
                                 '美妆礼物', '美容礼物', '护肤福利', '美妆福利', '美容福利',
                                 '护肤优惠', '美妆优惠', '美容优惠', '护肤折扣', '美妆折扣',
                                 '美容折扣', '护肤促销', '美妆促销', '美容促销', '护肤活动',
                                 '美妆活动', '美容活动', '护肤体验', '美妆体验', '美容体验',
                                 '护肤课程', '美妆课程', '美容课程', '护肤培训', '美妆培训',
                                 '美容培训', '护肤讲座', '美妆讲座', '美容讲座', '护肤分享',
                                 '美妆分享', '美容分享', '护肤交流', '美妆交流', '美容交流',
                                 '护肤社群', '美妆社群', '美容社群', '护肤圈子', '美妆圈子',
                                 '美容圈子', '护肤心得', '美妆心得', '美容心得', '护肤经验',
                                 '美妆经验', '美容经验', '护肤技巧', '美妆技巧', '美容技巧',
                                 '护肤窍门', '美妆窍门', '美容窍门', '护肤秘诀', '美妆秘诀',
                                 '美容秘诀', '护肤妙招', '美妆妙招', '美容妙招', '护肤方法',
                                 '美妆方法', '美容方法', '护肤方案', '美妆方案', '美容方案',
                                 '护肤理念', '美妆理念', '美容理念', '护肤哲学', '美妆哲学',
                                 '美容哲学', '护肤艺术', '美妆艺术', '美容艺术', '护肤美学',
                                 '美妆美学', '美容美学', '护肤文化', '美妆文化', '美容文化',
                                 '护肤潮流', '美妆潮流', '美容潮流', '护肤趋势', '美妆趋势',
                                 '美容趋势', '护肤科技', '美妆科技', '美容科技', '护肤创新',
                                 '美妆创新', '美容创新', '护肤研发', '美妆研发', '美容研发',
                                 '护肤专家', '美妆专家', '美容专家', '护肤达人', '美妆达人',
                                 '美容达人', '护肤高手', '美妆高手', '美容高手']
                
                beauty_relevance = 0.3  # 默认相关性
                women_empowerment = 0.5  # 默认女性赋能相关度
                sustainability = 0.4     # 默认可持续性
                ingredient_focus = 0.3   # 默认成分关注度
                
                # 检查标题是否包含美妆相关关键词
                title_lower = title.lower()
                for keyword in beauty_keywords:
                    if keyword in title_lower:
                        if keyword in ['美妆', '护肤', '美容', '化妆品', '精华', '面霜', '面膜', '防晒', 
                                     '彩妆', '口红', '粉底', '眼部护理', '抗衰老', '美白', '成分', 
                                     '敏感肌', '医美', '美容仪', '雅诗兰黛']:
                            beauty_relevance = min(1.0, beauty_relevance + 0.5)
                            ingredient_focus = min(1.0, ingredient_focus + 0.4)
                            if '雅诗兰黛' in title:
                                brand_fit = 0.95  # 如果标题中包含品牌名，品牌契合度极高
                            else:
                                brand_fit = 0.75
                        elif keyword in ['女性', '职场女性', '女性力量', '女性成长', '女性独立', '她力量']:
                            beauty_relevance = min(1.0, beauty_relevance + 0.2)
                            women_empowerment = min(1.0, women_empowerment + 0.4)
                        elif keyword in ['可持续', '环保', '绿色', '回收']:
                            sustainability = min(1.0, sustainability + 0.5)
                
                # 创建热搜项
                item = {
                    'id': f'weibo_{i}',
                    'title': title,
                    'platform': '微博',
                    'exposure': exposure,
                    'interaction_rate': 0.03 + max(0, (20 - i)) * 0.002,
                    'audience_match': 0.6 + random.uniform(-0.1, 0.1),
                    'ltv_cac': 0.4 + random.uniform(-0.1, 0.1),
                    'brand_fit': 0.75 if 'brand_fit' not in locals() else brand_fit,  # 默认品牌契合度
                    'mainstream_alignment': 0.8 + random.uniform(-0.1, 0.1),
                    'social_impact': 0.6 + random.uniform(-0.1, 0.1),
                    'emotional_resonance': 0.5 + random.uniform(-0.1, 0.1),
                    'beauty_relevance': round(beauty_relevance, 2),  # 美妆相关性
                    'women_empowerment': round(women_empowerment, 2),  # 女性赋能
                    'sustainability': round(sustainability, 2),  # 可持续发展
                    'ingredient_focus': round(ingredient_focus, 2),  # 成分关注度
                    'commercial': round(0.5 + random.uniform(-0.2, 0.2), 2),  # 商业价值评分
                    'social': round(0.6 + random.uniform(-0.2, 0.2), 2),     # 社会价值评分
                    'summary': f"微博热搜第{i}位，热度值约{exposure}",
                    'link': hot_links[i-1] if i <= len(hot_links) else '',
                    'label': hot_labels[i-1] if i <= len(hot_labels) else '',
                }
                items.append(item)
            
            print(f"已创建 {len(items)} 个微博热搜项目")
        else:
            print("警告：获取到的微博热搜列表为空或 None")
            
    except ImportError as e:
        print(f"导入错误: {e}")
    except Exception as e:
        print(f"获取微博数据时出错: {e}")
        import traceback
        traceback.print_exc()
    
    # 2. 如果没有获取到微博数据，再尝试其他数据源
    if not items:
        print("微博数据获取失败，尝试其他数据源...")
        if sources is None:
            src_dir = DB_PATH / 'sources'
            if src_dir.exists():
                sources = [{'type': 'file', 'path': str(p)} for p in src_dir.glob('*.json')]
                print(f"找到 {len(sources)} 个本地数据源文件")
            else:
                sources = []
                print("未找到本地数据源目录")
        
        if sources:
            items = collect_all(sources)
            print(f"从本地数据源获取到 {len(items)} 个项目")
    
    # 3. 如果仍然没有数据，使用示例数据
    if not items:
        print("所有数据源均无数据，使用示例数据")
        items = _sample_hotspots()
    
    # 4. 保存数据
    print(f"总计获取到 {len(items)} 条数据，正在保存...")
    save_hotspots(items)
    
    return items