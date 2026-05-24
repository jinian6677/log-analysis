-- ============================================
-- Linux日志分析系统 - 统计查询汇总
-- ============================================

-- 1. 每日 PV（页面访问量）
SELECT DATE(access_time) AS date, COUNT(*) AS pv
FROM access_logs
GROUP BY DATE(access_time)
ORDER BY date DESC;

-- 2. 每日 UV（独立访客数）
SELECT DATE(access_time) AS date, COUNT(DISTINCT ip) AS uv
FROM access_logs
GROUP BY DATE(access_time)
ORDER BY date DESC;

-- 3. 每日 PV + UV 汇总
SELECT
    DATE(access_time) AS date,
    COUNT(*)          AS pv,
    COUNT(DISTINCT ip) AS uv
FROM access_logs
GROUP BY DATE(access_time)
ORDER BY date DESC;

-- 4. 热门接口 TOP 10
SELECT url, COUNT(*) AS visit_count
FROM access_logs
GROUP BY url
ORDER BY visit_count DESC
LIMIT 10;

-- 5. 状态码分布
SELECT
    status_code,
    COUNT(*)   AS count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM access_logs), 2) AS percentage
FROM access_logs
GROUP BY status_code
ORDER BY count DESC;

-- 6. 访问量最高的 IP TOP 10
SELECT ip, COUNT(*) AS visit_count
FROM access_logs
GROUP BY ip
ORDER BY visit_count DESC
LIMIT 10;

-- 7. 每小时访问量趋势
SELECT HOUR(access_time) AS hour, COUNT(*) AS visit_count
FROM access_logs
GROUP BY HOUR(access_time)
ORDER BY hour;

-- 8. 异常状态码统计（4xx 客户端错误 + 5xx 服务端错误）
SELECT
    CASE
        WHEN status_code >= 500 THEN '5xx 服务端错误'
        WHEN status_code >= 400 THEN '4xx 客户端错误'
    END AS error_type,
    status_code,
    COUNT(*)  AS count
FROM access_logs
WHERE status_code >= 400
GROUP BY status_code
ORDER BY count DESC;

-- 9. 最近7天每日趋势
SELECT
    DATE(access_time)      AS date,
    COUNT(*)               AS pv,
    COUNT(DISTINCT ip)     AS uv,
    SUM(CASE WHEN status_code >= 400 THEN 1 ELSE 0 END) AS error_count
FROM access_logs
WHERE access_time >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)
GROUP BY DATE(access_time)
ORDER BY date DESC;

-- 10. 各接口平均响应大小
SELECT
    url,
    COUNT(*)            AS visit_count,
    ROUND(AVG(body_bytes), 0) AS avg_bytes
FROM access_logs
GROUP BY url
ORDER BY visit_count DESC
LIMIT 20;
