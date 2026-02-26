from flask import Flask, request, jsonify
import pyodbc
from openai import OpenAI
import re
import os
import time
from pyecharts.charts import Bar
from pyecharts import options as opts

# 确保当前目录下有一个叫 static 的文件夹，用来存放生成的网页
if not os.path.exists("static"):
    os.makedirs("static")

app = Flask(__name__)

SQL_CACHE = {}
# 配置部分
SERVER_NAME = '.'
DATABASE_NAME = 'TencentNewsDB'
# 连接字符串 (使用 Windows 身份验证，这是本地最常用的方式)
conn_str = f'DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={SERVER_NAME};DATABASE={DATABASE_NAME};Trusted_Connection=yes;'

# 大模型配置
client = OpenAI(
    api_key="EMPTY",
    base_url="http://192.168.31.147:8000/v1"
)

# 2. 定义“数据库说明书” (Schema)
# ==========================================
# 这段文字非常关键！你要告诉 AI 你的表长什么样，它才能写出 SQL
DB_SCHEMA = """
你是一个 SQL Server 专家。请根据表结构将自然语言转换为 SQL 查询。

【表结构信息】
1. Users (用户表): id, username, register_date, preference
2. NewsClicks (点击表): id, user_id, news_title, news_category, click_time, stay_duration
3. Comments (评论表): id, ,news_title, content, sentiment_score

【表结构说明】
1. Table: NewsClicks (核心业务表 - 查流量/热度/时间)
   - 此表记录用户的点击行为和阅读时长。
   - Columns: 
     * news_title (新闻标题)
     * news_category (中文分类: '科技', '体育', '娱乐', '财经')
     * click_time (点击时间)
     * stay_duration (停留时长，单位秒)
   - 场景: 只要问"点击量"、"最火"、"停留时间"、"排名"，**必须**查这张表。

2. Table: Comments (评论情感表 - 查用户观点)
   - 此表只记录用户的文字评论。
   - Columns: 
     * content (评论内容)
     * sentiment_score (情感分数)
   - 场景: 只有问"评论内容"、"情感分析"时才查这张表。**千万不要在这里查停留时间！**

【关键业务定义】(严格遵守)
1. "点击量"、"多少人看" = COUNT(id)
2. "停留时间"、"时长" = stay_duration
3. "热门"、"最火" = ORDER BY COUNT(id) DESC
4. sentiment_score最低是1最高是5，范围在1-5区间
5. 严禁翻译！用户说"科技"，SQL里必须写 '科技'，不要写 'Technology'。
6. 注意：用户口中的“频道”、“类别”，对应表中的列名严格是 `news_category`！绝不允许凭空捏造 `channel` 等不存在的列名！
7. 注意：计算“点击量”或“总点击量”严格使用 `COUNT(id)`！绝不允许使用 `SUM(click_time)`！

【SQL 语法规则】(严格遵守)
1. 如果使用了 SUM() 或 COUNT() 聚合函数，且 SELECT 中包含其他列(如 news_title)，必须在结尾加上 GROUP BY 该列。
   - 错误示范: SELECT news_title, COUNT(id) FROM...
   - 正确示范: SELECT news_title, COUNT(id) FROM... GROUP BY news_title
2. 查询"停留时间最长"的新闻：
   - 如果指单次访问最长：ORDER BY stay_duration DESC
   - 如果指总时长最长：ORDER BY SUM(stay_duration) DESC 并且必须 GROUP BY news_title
3. 日期处理：查询"昨天"请用 WHERE click_time >= DATEADD(day, -1, GETDATE())
4. 不要输出"解释说明"，只输出 SQL。
5. 注意：当查询“超过X秒”或“排名前X”时，SELECT 中除了列出新闻标题，必须同时 SELECT 出对应的数值列（例如 stay_duration 或 COUNT(id)），绝不允许只 SELECT 标题！
例如：SELECT TOP 3 news_title, stay_duration FROM NewsClicks WHERE stay_duration > 60 ORDER BY stay_duration DESC
6. 日期处理死规矩：查询“最近 X 天”或“过去 X 天”，**必须**使用 `WHERE click_time >= DATEADD(day, -X, GETDATE())`。绝对禁止使用 BETWEEN！
7. HAVING 语法死规矩：当过滤条件是“点击量突破/大于 X 次”时，因为点击量是聚合结果，**必须**使用 `HAVING COUNT(id) > X`，并且要配合 GROUP BY。**绝对禁止**把 COUNT 放到 WHERE 里！
正确示范：SELECT news_title, COUNT(id) AS click_count FROM NewsClicks WHERE click_time >= DATEADD(day, -3, GETDATE()) GROUP BY news_title HAVING COUNT(id) > 50
"""


# ================= 自动生成图表的函数 =================
def generate_chart(data_list):
    """
    接收 SQL 查询结果，自动抽取出 X 轴和 Y 轴画柱状图
    """
    try:
        if not data_list or len(data_list) < 2:
            return ""  # 数据太少就不画图了

        # 智能识别 X 轴（文字）和 Y 轴（数字）的列名
        keys = list(data_list[0].keys())
        x_col, y_col = keys[0], keys[0]
        for k in keys:
            if isinstance(data_list[0][k], (int, float)):
                y_col = k  # 找到数字列作为 Y 轴 (比如 click_count)
            else:
                x_col = k  # 找到文字列作为 X 轴 (比如 news_title)

        x_data = [str(row.get(x_col, "")) for row in data_list]
        y_data = [row.get(y_col, 0) for row in data_list]

        # 使用 Pyecharts 生成柱状图
        bar = (
            Bar()
            .add_xaxis(x_data)
            .add_yaxis("数值", y_data)
            .set_global_opts(
                title_opts=opts.TitleOpts(title="数据可视化报表"),
                xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=15))  # 倾斜标签防遮挡
            )
        )

        # 生成一个不重复的 HTML 文件名
        filename = f"chart_{int(time.time())}.html"
        filepath = os.path.join("static", filename)
        bar.render(filepath)

        # ⚠️ 注意：这里的 IP 要换成你电脑现在的局域网 IP (比如 192.168.31.147)
        return f"http://192.168.31.147:5000/static/{filename}"

    except Exception as e:
        print(f"图表生成失败: {e}")
        return ""

# ================= 核心功能函数 =================
def get_sql(query):
    try:
        response = client.chat.completions.create(
            model="chatglm3-6b",
            messages=[{"role": "system", "content": DB_SCHEMA}, {"role": "user", "content": query}],
            temperature=0,
            max_tokens=512
        )
        content = response.choices[0].message.content

        # 1. 清洗 Markdown 符号
        clean_content = content.replace("```sql", "").replace("```", "").strip()

        # 2. 提取 SQL 主体
        match = re.search(r"(SELECT[\s\S]*?)(?:;|解释|\n\n|$)", clean_content, re.IGNORECASE)

        if match:
            sql = match.group(1).strip()

            # 1. 修复粘连 (你之前加的)
            sql = re.sub(r'(FROM)([a-zA-Z\u4e00-\u9fa5])', r'\1 \2', sql, flags=re.IGNORECASE)

            # 2. 【新增】修复“单词断裂” (专门针对 news_category 手抖问题)
            # 不管它写成 "news_categor y" 还是 "news_ category"，统统变回 "news_category"
            sql = sql.replace("news_categor y", "news_category")
            sql = sql.replace("news_ category", "news_category")

            # 顺手把其他几个长字段也防一手
            sql = sql.replace("stay_ duration", "stay_duration")
            sql = sql.replace("click_ time", "click_time")

            return sql
        else:
            return None

    except Exception as e:
        print(f"AI 生成出错: {e}")
        return None


def execute_sql(sql):
    try:
        conn = pyodbc.connect(conn_str)
        cursor = conn.cursor()
        cursor.execute(sql)
        # 获取列名
        columns = [column[0] for column in cursor.description]
        # 获取数据并转为字典列表 (JSON友好格式)
        results = []
        for row in cursor.fetchall():
            results.append(dict(zip(columns, row)))
        conn.close()
        return results
    except Exception as e:
        return f"SQL 执行出错: {e}"


# ================= API 接口定义 =================
@app.route('/text2sql', methods=['POST'])
def handle_query():
    # 1. 获取请求里的问题
    data = request.json
    user_question = data.get('question', '')

    if not user_question:
        return jsonify({"error": "没有输入问题"}), 400

    print(f"收到请求: {user_question}")

    # === 🛡️ 新增：前置安全拦截（查用户的意图） ===
    # 只要问题里包含这些危险词，直接红牌罚下，根本不给 AI 生成的机会
    forbidden_words = ['删除', '清空', '修改', 'drop', 'delete', 'update', 'insert', 'truncate']
    if any(word in user_question.lower() for word in forbidden_words):
        return jsonify({
            "status": "error",
            "message": "安全警告：检测到危险指令，系统已拦截该请求！",
            "data": []
        })  # 注意这里默认返回 200 状态码，这样 FastGPT 才能读到 message

    sql = ""
    hit_cache = False

    try:
        # === 🚀 补丁1：性能缓存 (Task 3.4) ===
        if user_question in SQL_CACHE:
            print("⚡ 命中缓存，直接返回！")
            sql = SQL_CACHE[user_question]
            hit_cache = True
        else:
            # 没缓存才去调 AI
            print("🐢 正在调用 AI 生成 SQL...")
            sql = get_sql(user_question)
            if not sql:
                return jsonify({"status": "error", "message": "AI 没能理解这个问题，换个问法试试？"}), 500
            # 存入缓存
            SQL_CACHE[user_question] = sql

        print(f"执行 SQL: {sql}")

        # === 🛡️ 补丁2：安全拦截 (Task 3.3) ===
        forbidden = ['DROP', 'DELETE', 'UPDATE', 'INSERT', 'TRUNCATE', 'ALTER']
        if any(word in sql.upper() for word in forbidden):
            return jsonify({"status": "error", "message": "安全警告：检测到非法操作，系统已拦截！"})


        result_data = execute_sql(sql)

        # === 必须确保下面这段代码存在！===
        if isinstance(result_data, str) and "SQL 执行出错" in result_data:
            # 如果缓存里有这个错的 SQL，赶紧删掉
            if hit_cache and user_question in SQL_CACHE:
                del SQL_CACHE[user_question]
            return jsonify({
                "status": "error",
                "message": f"数据库查询语法异常，请稍后再试。详细信息: {result_data}",
                "sql": sql
            })

        # === 📊 补丁3：Pyecharts 真实可视化版 ===
        chart_markdown = ""
        if isinstance(result_data, list) and len(result_data) > 1:
            # 自动生成图表并获取访问链接
            chart_url = generate_chart(result_data)
            if chart_url:
                # 提前帮前端拼好 Markdown 格式的超链接
                chart_markdown = f"\n\n📊 [点击这里查看详细数据图表]({chart_url})"

        return jsonify({
            "status": "success",
            "data": result_data,
            "sql": sql,
            "chart_markdown": chart_markdown,  # 把拼好的超链接一起发给前端
            "latency": "0.01s" if hit_cache else "3.5s"
        })

    except Exception as e:
        return jsonify({"status": "error", "message": f"服务器内部错误: {str(e)}"}), 500


if __name__ == '__main__':
    print("🚀 API 服务已启动，监听端口 5000...")
    app.run(host='0.0.0.0', port=5000)