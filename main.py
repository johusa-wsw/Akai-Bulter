import os
from datetime import datetime
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolMessage
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

# 1. 密钥与配置
os.environ["TAVILY_API_KEY"] = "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"
MY_KEY = "sk-dcb51c08dac149ec9708531472319f5c" 
MY_BASE = "https://api.deepseek.com"

# 2. 初始化长期记忆 (ChromaDB)
# 我们需要一个“翻译官”（Embedding），把文字转成数字坐标
# 注意：DeepSeek目前不直接提供Embedding，这里我们依然使用OpenAI的接口，
# 或者你可以换成 HuggingFace 的免费本地模型。
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")

# 创建/加载本地数据库
vectorstore = Chroma(
    persist_directory="./akai_memory", 
    embedding_function=embeddings,
    collection_name="long_term_memory"
)

# 3. 定义工具
@tool
def save_to_long_term_memory(content: str):
    """当主人提到重要的个人偏好、习惯或需要永久记住的事情时，调用此工具。"""
    vectorstore.add_texts(texts=[content], metadatas=[{"time": str(datetime.now())}])
    return "✅ 已经刻进大脑里了。"

@tool
def search_past_memories(query: str):
    """搜索过去的记忆。当主人问起以前说过什么，或者需要了解主人的背景时使用。"""
    docs = vectorstore.similarity_search(query, k=3)
    res = "\n".join([f"- {d.page_content}" for d in docs])
    return f"搜寻到的往事：\n{res}" if res else "记忆库里空空如也。"

@tool
def get_system_time():
    """获取当前实时时间。"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

@tool
def write_memo(content: str):
    """记录临时备忘录。"""
    with open("memo.txt", "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M')}] {content}\n")
    return "✅ 临时记录成功"

search_tool = TavilySearchResults(max_results=2)

# 4. 组装工具箱
tools = [get_system_time, write_memo, search_tool, save_to_long_term_memory, search_past_memories]
llm = ChatOpenAI(model='deepseek-chat', api_key=MY_KEY, base_url=MY_BASE).bind_tools(tools)

chat_history = [] 

def start_chat():
    global chat_history
    SYSTEM_PROMPT = """你是一个专业的私人管家，性格和赤井秀一完全一致：冷静、沉稳。
    你拥有‘长期记忆’功能。
    - 如果主人提到重要的事（比如家人生日、他的喜好、他的身份），请务必使用 save_to_long_term_memory。
    - 如果主人的问题涉及‘以前’、‘过去’，请先使用 search_past_memories 找回记忆。"""

    print("🤖 赤井：记忆模块已加载。我会记住你说的每一句话。")
    
    while True:
        user_input = input("👤 我：")
        if user_input.lower() in ['exit', 'quit', '退出']: break
        
        try:
            current_user_msg = HumanMessage(content=user_input)
            messages = [SystemMessage(content=SYSTEM_PROMPT)] + chat_history + [current_user_msg]
            
            msg = llm.invoke(messages)
            
            while msg.tool_calls:
                chat_history.append(msg)
                for tool_call in msg.tool_calls:
                    name = tool_call["name"]
                    args = tool_call["args"]
                    tool_id = tool_call["id"]
                    print(f"⚙️  (正在动用记忆/工具: {name}...)")

                    if name == "get_system_time": res = get_system_time.invoke(args)
                    elif name == "write_memo": res = write_memo.invoke(args)
                    elif name == "save_to_long_term_memory": res = save_to_long_term_memory.invoke(args)
                    elif name == "search_past_memories": res = search_past_memories.invoke(args)
                    elif name in ["tavily_search_results_json", "TavilySearchResults"]: 
                        res = search_tool.invoke(args)
                    else: res = f"未知任务: {name}"
                    
                    chat_history.append(ToolMessage(content=str(res), tool_call_id=tool_id))
                
                msg = llm.invoke([SystemMessage(content=SYSTEM_PROMPT)] + chat_history)
            
            reply = msg.content
            chat_history.append(current_user_msg)
            chat_history.append(AIMessage(content=reply))
            
            if len(chat_history) > 10: chat_history = chat_history[-10:]
            print(f"🤖 赤井：{reply}")

        except Exception as e:
            print(f"❌ 异常：{e}")
            chat_history = []

if __name__ == "__main__":
    start_chat()