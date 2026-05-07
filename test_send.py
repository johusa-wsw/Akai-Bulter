import requests
SC_KEY = "SCT344610TDw8LaszBfJuIL9Hj8CzQdkOm"  # 务必检查这里是否填对
url = f"https://sctapi.ftqq.com/{SC_KEY}.send"
res = requests.post(url, data={"title": "测试", "desp": "如果你收到这条，说明通道没问题"})
print(res.text)