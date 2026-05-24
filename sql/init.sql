-- ============================================
-- Linux日志分析系统 - 数据库初始化脚本
-- 使用方法: mysql -u root -p < init.sql
-- ============================================

-- 创建数据库
CREATE DATABASE IF NOT EXISTS log_analysis
    DEFAULT CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE log_analysis;

-- 日志主表
CREATE TABLE IF NOT EXISTS access_logs (
    id          BIGINT AUTO_INCREMENT PRIMARY KEY,
    ip          VARCHAR(50)  NOT NULL COMMENT '访问IP',
    access_time DATETIME     NOT NULL COMMENT '访问时间',
    method      VARCHAR(10)  COMMENT '请求方法 GET/POST等',
    url         VARCHAR(500) COMMENT '请求路径',
    status_code INT          COMMENT 'HTTP状态码',
    body_bytes  INT          DEFAULT 0 COMMENT '响应字节数',
    referer     VARCHAR(500) COMMENT '来源页面',
    user_agent  VARCHAR(500) COMMENT '用户代理',
    created_at  TIMESTAMP    DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_ip (ip),
    INDEX idx_access_time (access_time),
    INDEX idx_status (status_code),
    INDEX idx_url (url(100))
) COMMENT='访问日志表';

-- 每日统计表（缓存统计结果，避免重复计算）
CREATE TABLE IF NOT EXISTS daily_stats (
    id        INT AUTO_INCREMENT PRIMARY KEY,
    stat_date DATE       NOT NULL COMMENT '统计日期',
    pv        INT        DEFAULT 0 COMMENT '页面访问量',
    uv        INT        DEFAULT 0 COMMENT '独立访客数',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_date (stat_date)
) COMMENT='每日统计表';
