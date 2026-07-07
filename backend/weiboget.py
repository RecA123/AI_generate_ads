import requests
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont
from urllib.parse import quote
import os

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

def print_hot_search(num = 20):
    top_hot, hot_list, hot_labels, hot_links = get_hot_search_data(num)

    if not top_hot:
        print("Error: 无法获取数据")
        return
    
    print(f"{datetime.now().strftime('微博热搜榜 %Y-%m-%d %H:%M:%S')}: {top_hot}")
    print("="*50)

    print(f"置顶：{top_hot}")
    print("-"*50)

    for i, (title ,label ,link) in enumerate(zip(hot_list, hot_labels, hot_links), 1):
        print(f"{i:2d}. {title} {label}")
        print(f"  {link}")
        print()

def main():
    num = 20
    print_hot_search(num)
