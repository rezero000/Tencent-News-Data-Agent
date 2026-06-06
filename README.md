# Tencent News Data Agent (腾讯新闻智能数据运营助手)

[![Language](https://img.shields.io/badge/Language-English%20%7C%20%E4%B8%AD%E6%96%87-blue)](#)

**EN:** An intelligent data query and operations analysis Agent built on Large Language Models (ChatGLM3) and FastGPT. This project utilizes Natural Language Interaction (NLI) to achieve high-precision Text2SQL conversion, automated chart rendering, and business data insights, significantly lowering the barrier to data operations.

**CN:** 基于大语言模型 (ChatGLM3) 与 FastGPT 构建的智能化数据查询与运营分析 Agent。本项目通过自然语言交互 (NLI)，实现高精度的 Text2SQL 转换、自动化图表渲染及业务数据洞察，大幅降低数据运营门槛。

---

## 🚀 Core Features (核心亮点)

### 1. Advanced Text2SQL Engine (高阶 Text2SQL 引擎)
* **EN:** Conducted deep Prompt Engineering tailored for smaller open-source models, effectively resolving model hallucinations and column-name fabrication. Fully supports complex analytical scenarios including cross-table `JOIN`s, `HAVING` aggregations, and `DATEADD` time-window filtering.
* **CN:** 针对开源小模型进行深度 Prompt Engineering，解决模型幻觉与列名捏造问题。支持跨表关联查询、`HAVING` 聚合计算、`DATEADD` 时间窗过滤等复杂分析场景。

### 2. Millisecond-Level Debounce Caching (毫秒级防抖缓存机制)
* **EN:** Independently developed a query state cache (SQL Cache) at the API integration layer. Upon hitting identical semantic queries, the system drastically slashes response latency from **5000ms+ to under 10ms**, significantly alleviating the LLM's computational load.
* **CN:** 在 API 接入层自主研发查询状态缓存（SQL Cache），命中相同语义查询时，将响应延迟从 **5000ms+ 骤降至 10ms 以内**，极大缓解大模型算力压力。

### 3. Seamless Dynamic Visualization (无缝动态可视化)
* **EN:** Breaks the text-only limitation of traditional chatbots. The API backend automatically evaluates data dimensions to generate interactive HTML reports (bar/line charts via Pyecharts), rendering them directly on the frontend via deep Markdown links.
* **CN:** 打破传统对话机器人纯文本限制，API 侧根据数据维度自动判断并生成交互式 HTML 报表（柱状图/折线图），通过 Markdown 深度链接直达前端渲染。

### 4. Industrial-Grade Security & Fault Tolerance (工业级安全与容错链路)
* **EN:** Built-in multi-layer exception defense system. Features include proactive interception and alerting for malicious SQL syntax, graceful degradation for zero-result queries (Zero-result Handling), and a self-correction mechanism for LLM execution errors.
* **CN:** 内置多层异常防御体系。包含：恶意 SQL 语法前置拦截与告警、空查询结果优雅降级（Zero-result Handling）、以及大模型报错自我纠偏机制。

---

## 🏗️ Architecture (系统架构图)

```text
[User / 用户] 
   │ (Natural Language Query / 自然语言查询)
   ▼
[FastGPT Agent] ──(HTTP JSON)──▶ [Flask API Gateway]
   │                                   │ (Extract Schema & Prompt / 提取 Schema 与 Prompt)
   │                                   ▼
   │                           [ChatGLM3-6B LLM] (Generate Advanced SQL / 生成高阶 SQL)
   │                                   │
   │                                   ▼
   │                           [SQL Server/MySQL] (Data Query / 数据查询)
   │                                   │
   │◀──(Format Data & Visualization Link / 返回数据与可视化链接)──── [Pyecharts Render]
   ▼
[Dynamic Report Display & Data Insights / 动态报表展示与数据洞察]
```

## ⚡ Quick Start (快速启动)

### 1. Environment Dependencies (环境依赖)
Ensure Python 3.8+ is installed locally, then execute the following command to install core dependencies:
确保本地已安装 Python 3.8+，然后执行以下命令安装核心依赖：
```bash
pip install -r requirements.txt
```

### 2. Database Initialization (数据库初始化 - Demo 数据预埋)
> **💡 Architecture Note (Production vs Demo) / 架构说明:**
> * **EN - Production:** In real-world scenarios, news clicks, user behavior, and comment data are cleaned and ingested into the core data warehouse in real-time via independent ETL pipelines.
> * **EN - Demo:** To ensure the standalone operability of this project, a simplified DDL script (`schema.sql`) and desensitized mock data are provided in the `mock_db_init/` directory.
> * **CN - 生产环境：** 真实场景下，新闻点击、用户行为及评论数据通过独立的 ETL 数据管道实时清洗并入库至核心数仓。
> * **CN - 演示环境：** 为保证本项目的独立可运行性，本项目在 `mock_db_init/` 目录下提供了简化版的 DDL 建表脚本（`schema.sql`）与脱敏模拟数据。

* **EN:** Use SQL Server to run `mock_db_init/schema.sql` to initialize the database structure and test data. Modify the database connection configurations (IP, account, password) in `api_server.py`.
* **CN:** 请使用 SQL Server 运行 `mock_db_init/schema.sql` 完成数据库结构与测试数据的初始化。在 `api_server.py` 中修改数据库连接配置（IP、账号、密码）。

### 3. Start API Service (启动 API 服务)
```bash
python api_server.py
```
The service runs by default at / 服务默认运行在: `http://0.0.0.0:5000`

---

## 📊 Business Scenarios (典型业务实战场景)

The system has been aligned and rigorously tested against the following 5 core operational metrics / 系统已针对以下 5 大核心运营指标进行对齐与深度测试：

**1. Traffic & Preference Insights / 流量与偏好洞察 (多维分组聚合)**
* *Query (EN):* "Compare the Technology, Sports, Entertainment, and Finance channels. Which has the highest total clicks? Please rank them."
* *Query (CN):* "对比一下科技、体育、娱乐和财经这四个频道，哪个频道的总点击量最高？请排个名。"

**2. User Stickiness Deep Dive / 用户粘性深度分析 (数值筛选)**
* *Query (EN):* "Find the deep-reading news articles where user stay duration exceeds 60 seconds. List the top 3."
* *Query (CN):* "帮我查一下，用户停留时长超过 60 秒的深度阅读新闻有哪些？列出前 3 名。"

**3. Public Sentiment Monitoring / 舆情与口碑监控 (跨表精准匹配)**
* *Query (EN):* "What is the average comment sentiment score for the news article 'Analysis of the Blossoms Shanghai Finale'?"
* *Query (CN):* "查询一下《繁花大结局分析》这篇新闻的平均评论情感得分是多少？"

**4. Recent Viral Tracking / 近期爆款追踪 (时间序列过滤)**
* *Query (EN):* "Query the titles of news articles that exceeded 50 clicks in a single post within the last three days."
* *Query (CN):* "查询最近三天内，单篇点击量突破 50 次的新闻标题。"

**5. Comprehensive Dashboard / 综合大盘看板 (自动化可视化触发)**
* *Query (EN):* "List the average user stay duration across all channels. I need to see an overall comparison."
* *Query (CN):* "列出所有频道的平均用户停留时长，我需要看整体的对比情况。"

---

## 🛠️ Tech Stack (技术栈)
* **AI / Agent:** FastGPT, ChatGLM3-6b, Prompt Engineering, RAG
* **Backend:** Python 3, Flask, PyODBC, RESTful API
* **Data / Database:** SQL Server, Text2SQL, Pyecharts
* **DevOps / Infrastructure:** Docker, docker-compose
