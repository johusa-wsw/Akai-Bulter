# 🕵️ Akai-Butler: 基于具身智能的 AI 智能管家

本项目是一款基于 **DeepSeek-V4-Pro** 驱动的拟人化 Agent。它不仅拥有“赤井秀一”的性格特征，还具备长期记忆能力，并能通过 ADB 协议操控物理 Android 设备执行任务。

---

## 🌟 项目亮点

### 1. 具身智能 (Embodied AI) 实战
- **权限突破**：针对 **Xiaomi HyperOS ** 的底层安全策略，成功解决了标准 Intent 拦截问题，通过“坐标量化模拟点击”方案实现了物理闹钟的自动化设置。
- **硬件联动**：利用 ADB实现了从自然语言意图到手机物理动作的闭环。

### 2. 长期记忆与 RAG 卷宗
- **向量数据库**：集成 **FAISS** 存储对话索引，确保 Agent 能够记住用户的习惯与历史偏好。
- **性格对齐**：深度调优 Prompt，完美还原赤井秀一冷峻、可靠、专业的性格特质。

### 3. 工程化实现
- **多线程监控**：独立的后台线程实时扫描任务档案，确保提醒任务准时触发，不阻塞主交互 UI。
- **跨平台触达**：集成微信推送，确保关键情报即时送达。

---

## 🛠️ 技术栈
- **LLM**: DeepSeek-V4-Pro (via LangChain)
- **UI**: Streamlit
- **Vector DB**: FAISS / HuggingFace Embeddings
- **Protocols**: ADB, HTTP, JSON-based Memory Management

---

## 🚀 快速启动
1. **环境准备**：确保电脑已配置 ADB 环境，并连接 Android 设备。
2. **配置文件**：在根目录下创建 `.env` 文件，填入你的 `DEEPSEEK_API_KEY`。
3. **安装依赖**：`pip install -r requirements.txt` 。
4. **运行**：执行 `streamlit run app.py`。

---

## 📝 开发者日记
本项目最初旨在解决红米 Turbo 4 在 HyperOS 系统下的权限限制。通过分析 ADB Shell 输出，最终确定了以 `input tap` 为核心的模拟操作方案，确保了具身智能在封闭系统下的可行性。
