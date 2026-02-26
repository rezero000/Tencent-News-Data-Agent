-- ==============================================================================
-- 腾讯新闻智能运营助手 - 演示环境数据库初始化脚本 (Demo Environment DDL & DML)
-- 注意: 生产环境数据由 ETL 管道实时处理入库，此脚本仅用于本地 GitHub 开源版本测试
-- ==============================================================================

-- 1. 创建用户表 (Users)
CREATE TABLE Users (
    id INT IDENTITY(1,1) PRIMARY KEY,
    username NVARCHAR(50) NOT NULL,
    register_date DATETIME DEFAULT GETDATE(),
    preference NVARCHAR(100)
);

-- 2. 创建新闻点击表 (NewsClicks) - 核心业务表
CREATE TABLE NewsClicks (
    id INT IDENTITY(1,1) PRIMARY KEY,
    user_id INT NOT NULL,
    news_title NVARCHAR(200) NOT NULL,
    news_category NVARCHAR(50) NOT NULL, -- 类别：科技、体育、娱乐、财经
    click_time DATETIME DEFAULT GETDATE(),
    stay_duration INT NOT NULL           -- 停留时长 (秒)
);

-- 3. 创建评论情感表 (Comments) - 舆情分析表
CREATE TABLE Comments (
    id INT IDENTITY(1,1) PRIMARY KEY,
    news_title NVARCHAR(200) NOT NULL,   -- 关联的新闻标题
    content NVARCHAR(MAX) NOT NULL,      -- 评论具体内容
    sentiment_score INT CHECK (sentiment_score >= 1 AND sentiment_score <= 5) -- 情感得分1-5
);

-- ==============================================================================
-- 插入测试脱敏数据 (覆盖项目 README 中的 5 大运营测试场景)
-- ==============================================================================

-- 插入用户数据
INSERT INTO Users (username, preference) VALUES
('User_A', '科技,财经'),
('User_B', '娱乐,体育');

-- 插入新闻点击数据 (用于测试：频道流量对比、时长>60秒、最近三天爆款)
INSERT INTO NewsClicks (user_id, news_title, news_category, click_time, stay_duration) VALUES
(1, 'Python 3.14发布', '科技', GETDATE(), 85),           -- 触发时长>60s
(1, '美联储降息预测', '财经', GETDATE(), 45),
(2, '繁花大结局分析', '娱乐', GETDATE(), 120),          -- 触发时长>60s
(2, '奥斯卡获奖名单', '娱乐', GETDATE(), 70),           -- 触发时长>60s
(1, '茅台股价波动', '财经', DATEADD(day, -1, GETDATE()), 30),
(2, '国足亚洲杯出局', '体育', DATEADD(day, -2, GETDATE()), 15);

-- 批量插入假数据以模拟“点击量突破50次”的爆款测试场景 (此处用循环简写示意，实际可复制多行)
GO
DECLARE @i INT = 0;
WHILE @i < 55
BEGIN
    INSERT INTO NewsClicks (user_id, news_title, news_category, click_time, stay_duration)
    VALUES (1, '繁花大结局分析', '娱乐', GETDATE(), 60);
    SET @i = @i + 1;
END
GO

-- 插入评论数据 (用于测试：舆情情感监控)
INSERT INTO Comments (news_title, content, sentiment_score) VALUES
('繁花大结局分析', '拍得太好了，王家卫审美绝了！', 5),
('繁花大结局分析', '剧情有点拖沓，但是画面好看。', 4),
('繁花大结局分析', '不太喜欢这个结局。', 2),
('Python 3.14发布', 'GIL终于要没了吗？期待！', 5);