# 🚀 腾讯新闻智能数据运营助手 (Tencent News Data Agent)

基于大语言模型 (ChatGLM3) 与 FastGPT 构建的智能化数据查询与运营分析 Agent。本项目通过自然语言交互 (NLI)，实现高精准度的 Text2SQL 转换、自动化图表渲染及业务数据洞察，大幅降低数据运营门槛。

## ✨ 核心亮点 (Core Features)

- 🧠 **高阶 Text2SQL 引擎**：针对开源小模型进行深度 Prompt Engineering，完美解决模型幻觉与列名捏造问题。支持跨表关联查询、`HAVING` 聚合计算、`DATEADD` 时间窗过滤等复杂分析场景。
- ⚡️ **毫秒级防抖缓存机制**：在 API 接入层自主研发查询状态缓存（SQL Cache），命中相同语义查询时，将响应延迟从 5000ms+ 骤降至 **10ms** 以内，极大缓解大模型算力压力。
- 📊 **无缝动态可视化 (Pyecharts)**：打破传统对话机器人纯文本限制，API 侧根据数据维度自动判断并生成交互式 HTML 报表（柱状图/折线图），通过 Markdown 深度链接直达前端渲染。
- 🛡️ **工业级安全与容错链路**：内置多层异常防御体系。包含：恶意 SQL 语法前置拦截与告警、空查询结果优雅降级（Zero-result Handling）、以及大模型报错自我纠偏机制。

## 🏗️ 系统架构图 (Architecture)

```text
[用户 User] 
   │ (自然语言查询)
   ▼
[FastGPT Agent] ──(HTTP JSON)──▶ [Flask API Gateway]
   │                                   │ (提取 Schema & Prompt)
   │                                   ▼
   │                           [ChatGLM3-6B LLM] (生成高阶 SQL)
   │                                   │
   │                                   ▼
   │                           [SQL Server/MySQL] (数据查询)
   │                                   │
   │◀──(返回数据格式化 & 可视化链接)──── [Pyecharts Render]
   ▼
[动态报表展示 & 数据洞察分析]
```

## 📦 快速启动 (Quick Start)

### 1. 环境依赖
确保本地已安装 Python 3.8+，然后执行以下命令安装核心依赖：
```bash
pip install -r requirements.txt
```

### 2. 数据库初始化 (Demo 数据预埋)
> **📌 架构说明 (Production vs Demo):**
> * **生产环境：** 真实场景下，新闻点击、用户行为及评论数据通过独立的 ETL 数据管道实时清洗并入库至核心数仓。
> * **演示环境：** 为保证本项目的独立可运行性，本项目在 `mock_db_init/` 目录下提供了简化版的 DDL 建表脚本（`schema.sql`）与脱敏模拟数据。

- 请使用 SQL Server 运行 `mock_db_init/schema.sql` 完成数据库结构与测试数据的初始化。
- 在 `api_server.py` 中修改数据库连接配置（IP、账号、密码）。

### 3. 启动 API 服务
```bash
python api_server.py
```
服务默认运行在 `http://0.0.0.0:5000`。

## 🎯 典型业务实战场景 (Business Scenarios)

系统已针对以下 5 大核心运营指标进行对齐与深度测试：

1. **流量与偏好洞察 (多维分组聚合)**
   - *Query:* "对比一下科技、体育、娱乐和财经这四个频道，哪个频道的总点击量最高？请排个名。"
2. **用户粘性深度分析 (数值筛选)**
   - *Query:* "帮我查一下，用户停留时长超过 60 秒的深度阅读新闻有哪些？列出前 3 名。"
3. **舆情与口碑监控 (跨表精准匹配)**
   - *Query:* "查询一下《繁花大结局分析》这篇新闻的平均评论情感得分是多少？"
4. **近期爆款追踪 (时间序列过滤)**
   - *Query:* "查询最近三天内，单篇点击量突破 50 次的新闻标题。"
5. **综合大盘看板 (自动化可视化触发)**
   - *Query:* "列出所有频道的平均用户停留时长，我需要看整体的对比情况。"

## 🛠️ 技术栈 (Tech Stack)
- **AI / Agent:** FastGPT, ChatGLM3-6b, Prompt Engineering, RAG
- **Backend:** Python 3, Flask, PyODBC, RESTful API
- **Data / Database:** SQL Server, Text2SQL, Pyecharts
- **DevOps / Infrastructure:** Docker, docker-compose
