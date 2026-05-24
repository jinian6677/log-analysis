Linux 服务器日志分析系统
对 Nginx 服务器访问日志进行自动化采集、解析、存储与统计分析。
技术栈：Linux + Python + MySQL + Shell

项目结构
log-analysis/
├── README.md
├── sql/
│   ├── init.sql              # 建库建表脚本
│   └── queries.sql           # 统计查询汇总
├── scripts/
│   ├── db_config.py           # 数据库配置
│   ├── log_parser.py          # 日志解析 + 批量入库
│   ├── generate_logs.py       # 模拟日志生成器
│   └── run_stats.py           # 统计报告生成
├── shell/
│   └── run.sh                 # 一键启动脚本
├── logs/                      # 日志文件目录
└── output/                    # 统计报告输出目录


环境要求
- Python 3.6+
- MySQL 5.7+
- Linux（Ubuntu）


 安装与运行
1. 安装依赖
pip install pymysql

2. 初始化数据库
mysql -u root -p < sql/init.sql


3. 修改数据库配置
编辑 `scripts/db_config.py'，修改password为我的MySQL密码。


4. 准备日志数据
生成模拟数据（测试用）：
python scripts/generate_logs.py


5. 运行
bash shell/run.sh

配置定时任务
crontab -e

添加：
0 1 * * * cd /path/to/log-analysis && bash shell/run.sh >> logs/cron.log 2>&1


统计指标:
| 指标 | 说明 |
|------|------|
| 每日 PV | 页面访问总量 |
| 每日 UV | 独立 IP 数量 |
| 热门接口 TOP 10 | 访问最多的 URL |
| 状态码分布 | 200/301/404/500 等占比 |
| 高频 IP TOP 10 | 访问最频繁的 IP |
| 每小时趋势 | 各时段访问量分布 |
| 异常状态码 | 4xx/5xx 统计 |
| 近7天趋势 | PV/UV/异常量变化 |


数据库表结构
access_logs

| 字段 | 类型 | 说明 |
|------|------|------|
| id | BIGINT | 主键 |
| ip | VARCHAR(50) | 访问IP |
| access_time | DATETIME | 访问时间 |
| method | VARCHAR(10) | 请求方法 |
| url | VARCHAR(500) | 请求路径 |
| status_code | INT | HTTP状态码 |
| body_bytes | INT | 响应字节数 |
| referer | VARCHAR(500) | 来源页面 |
| user_agent | VARCHAR(500) | 用户代理 |


daily_stats
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| stat_date | DATE | 统计日期 |
| pv | INT | 页面访问量 |
| uv | INT | 独立访客数 |
