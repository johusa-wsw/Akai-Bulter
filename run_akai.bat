@echo off
:: 切换到项目目录
cd /d E:\MyPrivateAgent
:: 激活虚拟环境
call venv\Scripts\activate
:: 如果你用的是 Streamlit 界面，用下面这一行：
streamlit run app.py
:: 如果你用的是之前的命令行界面，用下面这一行：
:: python main.py
pause