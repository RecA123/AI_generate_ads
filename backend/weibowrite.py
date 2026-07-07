import json
import os
from urllib.parse import quote
from typing import Dict, List, Tuple
import requests
import random
from datetime import datetime

def hot_search():
    url = f"https://weibo.com/ajax/side/hotSearch"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        "Accept": "application/json, text/javascript, */*",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        "Referer": "https://weibo.com/",
        "Origin": "https://weibo.com",
    }
    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code != 200:
            print(f"Error: {response.status_code}")
            return None
        return response.json()['data']
    except requests.exceptions.RequestException as e:
        print("Error: 请检查网络连接")
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None

def get_hot_search_data(num = 20):
    data = hot_search()
    if data is None:
        print("Error: 无法获取数据")
        return None, None, None, None
    
    top_hot = data['hotgov']['word'].strip('#')

    hot_list = []
    hot_labels = []
    hot_links = []

    for i, rs in enumerate(data['realtime'][:num], 1):
        title = rs['word']

        try:
            label = rs['label_name']
            if label in ['新', '爆', '沸' ]:
                label = label
            else:
                label = ''
        except:
            label = ''
        
        link = f"https://s.weibo.com/weibo?q={quote(title)}&Refer=top"

        hot_list.append(title)
        hot_labels.append(label)
        hot_links.append(link)
    
    return top_hot, hot_list, hot_labels, hot_links


def save_weibo_hot_to_json(filepath: str = r"D:\code\商赛\backend\data\hotspots.json", num: int = 20):
    """获取微博热搜并保存为JSON文件"""
    
    print(f"开始获取微博热搜数据，准备保存到: {filepath}")
    
    # 获取微博热搜数据
    top_hot, hot_list, hot_labels, hot_links = get_hot_search_data(num)
    
    if not hot_list:
        print("错误: 未获取到热搜数据")
        return False
    
    print(f"成功获取到 {len(hot_list)} 条热搜数据")
    
    # 创建数据列表
    items = []
    
    for i, title in enumerate(hot_list, 1):
        # 计算曝光量（排名越高，曝光量越大）
        exposure_base = 1000000 - (i * 45000)
        exposure = max(50000, exposure_base)
        
        # 计算互动率（排名越高，互动率越高）
        interaction_rate = 0.03 + max(0, (20 - i)) * 0.002
        
        # 生成随机但有一定规律的评分
        base_score = 0.5 + random.uniform(-0.1, 0.1)
        
        # 根据排名调整某些指标
        rank_factor = 1.0 - (i - 1) / 20  # 从1.0递减到0.05
        
        item = {
            "id": f"weibo_{i}",
            "title": title,
            "platform": "微博",
            "exposure": exposure,
            "interaction_rate": round(interaction_rate, 3),
            "audience_match": round(0.6 + random.uniform(-0.1, 0.1), 2),
            "ltv_cac": round(0.4 + random.uniform(-0.1, 0.1), 2),
            "brand_fit": round(0.5 + random.uniform(-0.1, 0.1), 2),
            "mainstream_alignment": round(0.8 + random.uniform(-0.05, 0.05), 2),
            "social_impact": round(0.6 + random.uniform(-0.1, 0.1), 2),
            "emotional_resonance": round(0.5 + random.uniform(-0.1, 0.1), 2),
            "summary": "",
            "link": hot_links[i-1] if i <= len(hot_links) else "",
            "label": hot_labels[i-1] if i <= len(hot_labels) else "",
            # 添加商业和社会评分
            "commercial": round(base_score + random.uniform(-0.05, 0.05), 2),
            "social": round(base_score + 0.1 + random.uniform(-0.05, 0.05), 2)
        }
        items.append(item)
    
    # 确保目录存在
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    # 保存到JSON文件
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(items, f, ensure_ascii=False, indent=2)
        
        print(f"数据已成功保存到 {filepath}")
        print(f"保存了 {len(items)} 条记录")
        
        # 打印前几条记录
        print("\n前5条热搜数据:")
        for i, item in enumerate(items[:5], 1):
            print(f"{i}. {item['title']} (曝光: {item['exposure']})")
        
        return True
    except Exception as e:
        print(f"保存文件时出错: {e}")
        return False

def test_json_file(filepath: str = r"D:\code\商赛\backend\data\hotspots.json"):
    """测试读取JSON文件"""
    try:
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            print(f"文件包含 {len(data)} 条记录")
            print("\n第一条记录:")
            print(json.dumps(data[0], ensure_ascii=False, indent=2))
            return True
        else:
            print(f"文件不存在: {filepath}")
            return False
    except Exception as e:
        print(f"读取文件时出错: {e}")
        return False

if __name__ == "__main__":
    # 直接保存微博热搜到JSON文件
    file_path = r"D:\code\商赛\backend\data\hotspots.json"
    
    # 保存数据
    success = save_weibo_hot_to_json(file_path, 20)
    
    if success:
        print("\n数据保存成功！正在测试读取...")
        test_json_file(file_path)
    else:
        print("数据保存失败！")