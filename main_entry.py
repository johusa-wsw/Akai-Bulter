import os
import time
import subprocess
import webview
import threading
import sys

def run_streamlit():
    # 获取 exe 所在的文件夹路径
    if getattr(sys, 'frozen', False):
        base_path = os.path.dirname(sys.executable)
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))

    # 强制定位到项目根目录（假设 dist 在项目目录下）
    project_root = os.path.abspath(os.path.join(base_path, ".."))
    
    # 定位 venv 里的 python
    python_exe = os.path.join(project_root, "venv", "Scripts", "python.exe")
    app_py = os.path.join(base_path, "app.py")

    # 如果在 dist 里找不到，就尝试找当前目录下的 app.py
    if not os.path.exists(app_py):
        app_py = "app.py"

    cmd = [
        python_exe,
        "-m", "streamlit",
        "run",
        app_py,
        "--server.headless=true",
        "--server.port=8501",
        "--client.toolbarMode=hidden"
    ]
    
    # 隐藏控制台窗口启动
    subprocess.Popen(cmd, shell=True, creationflags=subprocess.CREATE_NO_WINDOW)

if __name__ == "__main__":
    t = threading.Thread(target=run_streamlit)
    t.daemon = True
    t.start()

    # 关键修改：多等一会儿（5秒），确保 SessionInfo 初始化完成
    # 就像狙击前的深呼吸，这一步急不得
    time.sleep(5)

    webview.create_window(
        '赤井秀一·私人管家', 
        'http://localhost:8501', 
        width=500, 
        height=800,
        background_color='#ffffff'
    )
    webview.start()