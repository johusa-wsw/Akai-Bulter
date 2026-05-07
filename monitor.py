import json
import os
import time
from datetime import datetime
import requests

# --- 唯一需要你确认的配置 ---
SC_KEY = "SCT344610TDw8LaszBfJuIL9Hj8CzQdkOm"
TODO_FILE = "todo_list.json"

def send_wechat(event_name):
    """负责发信的死士，不依赖外部变量"""
    api_url = f"https://sctapi.ftqq.com/{SC_KEY}.send"
    payload = {
        "title": "🕵️ 赤井秀一：行动提醒",
        "desp": f"Joshua，任务【{event_name}】时间已到。立刻行动，不要迟到。"
    }
    try:
        response = requests.post(api_url, data=payload)
        print(f"📡 正在发信... 服务器返回: {response.text}")
    except Exception as e:
        print(f"❌ 网络请求异常: {e}")

print("🕵️ 赤井秀一监听器已启动...正在暗中观察你的日程。")

sent_tasks = set()

while True:
    if os.path.exists(TODO_FILE):
        try:
            with open(TODO_FILE, "r", encoding="utf-8") as f:
                todos = json.load(f)
            
            # 获取当前分钟：YYYY-MM-DD HH:MM
            now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
            
            for task in todos:
                # 精确匹配时间字符串
                if task['time'] == now_str and task['event'] not in sent_tasks:
                    print(f"🎯 目标锁定: {task['event']}")
                    send_wechat(task['event'])
                    sent_tasks.add(task['event'])
                    
        except Exception as e:
            # 捕获循环内的错误，防止程序崩溃
            print(f"⚠ 巡逻中发现异常: {e}")

    # 每 20 秒巡视一次
    time.sleep(20)