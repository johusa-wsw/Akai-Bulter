@echo off
chcp 65001 >nul
title 赤井秀一私人管家启动器
cd /d E:\MyPrivateAgent

:: --- 核心：清理干扰环境变量 ---
:: 临时删除 PATH 中所有包含 Anaconda 的路径，防止它出来搅局
set PATH=%PATH:D:\anaconda;=%
set PATH=%PATH:D:\anaconda\Scripts;=%
set PATH=%PATH:D:\anaconda\Library\bin;=%

:: --- 彻底激活环境 ---
:: 不再只是调用 python.exe，而是先激活环境，再运行
echo [🕵️] 正在进入专属安全屋...
call venv\Scripts\activate

:: 检查 8501 端口，如果被占用了（说明之前的报错进程还没死），先杀掉它
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8501') do taskkill /f /pid %%a >nul 2>&1

echo [🧠] 正在启动后台大脑...
:: 使用绝对路径启动 Streamlit
start /b python -m streamlit run app.py --server.headless=true --client.toolbarMode=hidden

echo [⏳] 正在加载赤井秀一的记忆，请耐心等待 15 秒...
:: 给模型更多的加载时间，防止 Bad message format
timeout /t 15 /nobreak >nul

:: --- 启动应用窗口 ---
echo [🎯] 目标已锁定，正在开启独立窗口...
start msedge --app=http://localhost:8501

exit