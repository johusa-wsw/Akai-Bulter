import streamlit as st
import os
import json
import base64
import shutil
import re
import threading
import time
import requests
import subprocess
from datetime import datetime
from langchain_openai import ChatOpenAI
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.messages import HumanMessage, SystemMessage

# --- 1. 核心配置 ---
SC_KEY = "SCT344610TDw8LaszBfJuIL9Hj8CzQdkOm"
DEEPSEEK_KEY = "sk-dcb51c08dac149ec9708531472319f5c"
BASE_URL = "https://api.deepseek.com"
DB_PATH = "akai_memory"
TODO_PATH = "todo_list.json"

st.set_page_config(page_title="赤井秀一·全能管家", page_icon="🕵️", layout="wide")


# ---闹钟选项
def set_android_alarm_miui(hour, minute, message="赤井秀一的指令"):
    """专为红米 Turbo 4 优化的强力闹钟设置"""
    try:
        print(f"正在为 Joshua 同步闹钟：{hour}:{minute}...")
        
        # 1. 唤起闹钟设置页面 (必须用 false，否则有些 MIUI 不响应)
        cmd_start = f'adb shell am start -a android.intent.action.SET_ALARM --ei hour {hour} --ei minutes {minute} --es message "{message}" --ez skipUi false'
        subprocess.run(cmd_start, shell=True)
        
        # 2. 等待页面弹窗动画完成 (1.5秒是红米的稳健时间)
        time.sleep(1.5)
        
        # 3. 模拟点击确认按钮
        # 核心点：坐标必须是整数！1102.8 -> 1102, 386.5 -> 386
        # 红米 Turbo 4 的勾选按钮通常在右上角
        cmd_click = 'adb shell input tap 1102 386' 
        os.system(cmd_click)
        
        # 4. (可选) 额外加一个返回键，防止页面停留在时钟 App
        time.sleep(0.5)
        os.system('adb shell input keyevent 4')
        
        print(f"MIUI 强力同步成功：{hour}:{minute}")
        return True
    except Exception as e:
        print(f"闹钟设置失败: {e}")
        return False

# --- 关键：确保你调用的是这个函数 ---
# 在你代码的判断逻辑里，请确保调用的是 set_android_alarm_miui(h, m, msg)

# --- 2. 自动化环境感知逻辑 ---
def get_env_context():
    now = datetime.now()
    # 自动识别中国法定节假日（以2026年为例）
    if now.month == 5 and 1 <= now.day <= 5:
        status = "【当前情报：五一劳动节长假】。Joshua 正在休假，建议以放松、娱乐和适度复习为主。"
    elif now.month == 10 and 1 <= now.day <= 7:
        status = "【当前情报：国庆节长假】。Joshua 正在度假。"
    elif now.weekday() >= 5:
        status = f"【当前情报：周末休息日({now.strftime('%A')})】。"
    else:
        status = "【当前情报：普通工作日/学期中】。按照大二课程节奏进行规划。"
    
    return status

# --- 3. 后台微信监控线程 ---
def background_monitor():
    sent_tasks = set()
    while True:
        if os.path.exists(TODO_PATH):
            try:
                with open(TODO_PATH, "r", encoding="utf-8") as f:
                    todos = json.load(f)
                now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
                for task in todos:
                    task_id = f"{task['time']}-{task['event']}"
                    if task['time'] == now_str and task_id not in sent_tasks:
                        api_url = f"https://sctapi.ftqq.com/{SC_KEY}.send"
                        requests.post(api_url, data={
                            "title": "🕵️ 赤井秀一：行动提醒",
                            "desp": f"Joshua，任务【{task['event']}】时间已到。立刻行动。"
                        })
                        sent_tasks.add(task_id)
            except: pass
        time.sleep(25)

@st.cache_resource
def start_monitor():
    t = threading.Thread(target=background_monitor, daemon=True)
    t.start()
    return True

start_monitor()

# --- 4. 资源初始化 ---
@st.cache_resource
def init_assets():
    embeds = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    model = ChatOpenAI(model="deepseek-v4-pro", api_key=DEEPSEEK_KEY, base_url=BASE_URL, temperature=0.4)
    return embeds, model

embeddings, llm = init_assets()


# --- 5. 辅助功能 ---
def load_todos():
    if os.path.exists(TODO_PATH):
        with open(TODO_PATH, "r", encoding="utf-8") as f: return json.load(f)
    return []

def save_todos(todos):
    with open(TODO_PATH, "w", encoding="utf-8") as f:
        json.dump(todos, f, ensure_ascii=False, indent=2)

# --- 6. 侧边栏 ---
with st.sidebar:
    st.header("🔍 搜查官终端")
    st.info(get_env_context()) # 实时显示当前感知到的环境
    st.subheader("📅 任务清单")
    todos = load_todos()
    for task in todos:
        st.write(f"📌 {task['time']} | {task['event']}")
    
    st.divider()
    if st.button("🔥 销毁所有档案"):
        if os.path.exists(DB_PATH): shutil.rmtree(DB_PATH)
        if os.path.exists(TODO_PATH): os.remove(TODO_PATH)
        st.rerun()

# --- 7. 对话逻辑 ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "vector_db" not in st.session_state:
    if os.path.exists(os.path.join(DB_PATH, "index.faiss")):
        st.session_state.vector_db = FAISS.load_local(DB_PATH, embeddings, allow_dangerous_deserialization=True)
    else: st.session_state.vector_db = None

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]): st.markdown(msg["content"])

if prompt := st.chat_input("输入指令..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"): st.markdown(prompt)

    # 检索记忆
    context = ""
    if st.session_state.vector_db:
        docs = st.session_state.vector_db.similarity_search(prompt, k=10)
        context = "\n【往期卷宗】:\n" + "\n".join([d.page_content for d in docs])

    # 动态系统指令
    cur_time = datetime.now().strftime("%Y-%m-%d %H:%M")
    env_info = get_env_context()
    sys_prompt = f"""你是赤井秀一。Joshua的战略顾问。
    【诚实原则】：只允许根据‘往期卷宗’中明确记录的事实进行回答。如果卷宗中没有相关项目记录，必须直接承认不清楚，严禁编造任何学术背景或项目经历。
    【实时环境】：时间 {cur_time}，{env_info}
    【身份设定】：Joshua是大二学生，正处于春季学期（下学期）中段。
    【重要禁令】：严禁说“预习下学期”或“学期末”，假期结束后是回校上课。
    【格式规范】：记录日程必须严格使用 [TODO: YYYY-MM-DD HH:MM | 内容]。
    如果你判断 Joshua 需要设闹钟，请在回复最后另起一行，严格输出：[ACTION:ALARM|时|分|标签]。例如明早八点起床：[ACTION:ALARM|8|00|起床]
    {context}
    """

    with st.chat_message("assistant", avatar="🕵️"):
        res = ""
        p = st.empty()
        for chunk in llm.stream([SystemMessage(content=sys_prompt), HumanMessage(content=prompt)]):
            res += chunk.content
            p.markdown(res + "▌")
        p.markdown(res)

        # --- 关键：在这里插入闹钟拦截逻辑 ---
        if "[ACTION:ALARM|" in res:
            match = re.search(r"\[ACTION:ALARM\|\s*(\d+)\s*\|\s*(\d+)\s*\|(.*?)\]", res)
            if match:
                h, m, label = match.groups()
                # 调用你的 ADB 函数
                if set_android_alarm_miui(h.strip(), m.strip(), label.strip()):
                    st.success(f"🎯 手机闹钟已同步：{h}:{m} ({label})")
                else:
                    st.error("❌ 硬件执行失败")
                # 清理掉显示的指令
                res = re.sub(r"\[ACTION:ALARM\|.*?\]", "", res).strip()
                p.markdown(res) # 重新渲染不含指令的文本


        # 解析日程
        tasks = re.findall(r"\[TODO:\s*(.*?)\s*\|\s*(.*?)\]", res)
        if tasks:
            current_todos = load_todos()
            for t_time, t_event in tasks:
                current_todos.append({"time": t_time.strip(), "event": t_event.strip()})
            save_todos(current_todos)
            st.toast("日程已同步", icon="📡")
            time.sleep(0.5)
            st.rerun()

        # 存入记忆
        new_mem = f"T:{cur_time} | Q:{prompt} | A:{res}"
        if st.session_state.vector_db:
            st.session_state.vector_db.add_texts([new_mem])
        else:
            st.session_state.vector_db = FAISS.from_texts([new_mem], embeddings)
        st.session_state.vector_db.save_local(DB_PATH)
        st.session_state.messages.append({"role": "assistant", "content": res})