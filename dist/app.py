import streamlit as st
import os
from datetime import datetime
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolMessage
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

# 1. 基础配置
st.set_page_config(page_title="赤井秀一·私人管家", page_icon="🕵️")
st.title("🕵️ 赤井秀一 · 私人管家")

# 密钥配置
os.environ["TAVILY_API_KEY"] = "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"
MY_KEY = "sk-dcb51c08dac149ec9708531472319f5c" 
MY_BASE = "https://api.deepseek.com"

# 2. 初始化长期记忆 (单例模式防止重复加载)
@st.cache_resource
def init_memory():
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
    return Chroma(persist_directory="./akai_memory", embedding_function=embeddings, collection_name="long_term_memory")

vectorstore = init_memory()

# 3. 定义工具 (保持之前的逻辑)
@tool
def get_system_time():
    """获取当前实时时间。"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

@tool
def save_to_long_term_memory(content: str):
    """保存重要的个人偏好或习惯。"""
    vectorstore.add_texts(texts=[content], metadatas=[{"time": str(datetime.now())}])
    return "✅ 已经刻进大脑里了。"

@tool
def search_past_memories(query: str):
    """搜索过去的记忆。"""
    docs = vectorstore.similarity_search(query, k=3)
    res = "\n".join([f"- {d.page_content}" for d in docs])
    return f"搜寻到的往事：\n{res}" if res else "记忆库里空空如也。"

search_tool = TavilySearchResults(max_results=2)
tools = [get_system_time, search_tool, save_to_long_term_memory, search_past_memories]
llm = ChatOpenAI(model='deepseek-chat', api_key=MY_KEY, base_url=MY_BASE).bind_tools(tools)

# 4. 初始化聊天状态
if "messages" not in st.session_state:
    st.session_state.messages = []
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# 显示历史消息
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 5. 聊天输入逻辑
if user_input := st.chat_input("有什么任务？"):
    # 显示用户消息
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # Agent 运行逻辑
    with st.chat_message("assistant"):
        placeholder = st.empty() # 创建占位符用于显示状态
        placeholder.markdown("🔍 *正在思考中...*")
        
        try:
            SYSTEM_PROMPT = "你是一个专业的私人管家，性格和赤井秀一完全一致：冷静、沉稳。你有长期记忆。如果是重要的事请存储；如果是问过去的事，请搜索记忆。"
            current_user_msg = HumanMessage(content=user_input)
            
            # 构造消息池
            msgs = [SystemMessage(content=SYSTEM_PROMPT)] + st.session_state.chat_history + [current_user_msg]
            
            # AI 思考循环
            response = llm.invoke(msgs)
            
            while response.tool_calls:
                st.session_state.chat_history.append(response)
                for tool_call in response.tool_calls:
                    name = tool_call["name"]
                    args = tool_call["args"]
                    tool_id = tool_call["id"]
                    
                    placeholder.markdown(f"⚙️ *正在动用工具: {name}...*")
                    
                    # 执行工具
                    if name == "get_system_time": res = get_system_time.invoke(args)
                    elif name == "save_to_long_term_memory": res = save_to_long_term_memory.invoke(args)
                    elif name == "search_past_memories": res = search_past_memories.invoke(args)
                    elif name in ["tavily_search_results_json", "TavilySearchResults"]: res = search_tool.invoke(args)
                    else: res = f"未知任务: {name}"
                    
                    st.session_state.chat_history.append(ToolMessage(content=str(res), tool_call_id=tool_id))
                
                response = llm.invoke([SystemMessage(content=SYSTEM_PROMPT)] + st.session_state.chat_history)
            
            reply = response.content
            placeholder.markdown(reply) # 显示最终答案
            
            # 更新状态
            st.session_state.messages.append({"role": "assistant", "content": reply})
            st.session_state.chat_history.append(current_user_msg)
            st.session_state.chat_history.append(AIMessage(content=reply))
            
            if len(st.session_state.chat_history) > 10: 
                st.session_state.chat_history = st.session_state.chat_history[-10:]

        except Exception as e:
            st.error(f"❌ 意外情况：{e}")