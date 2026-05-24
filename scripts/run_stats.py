import os
import sys
from datetime import datetime

import pymysql
from db_config import DB_CONFIG

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'output')

QUERIES = {
    '每日 PV/UV': '''
        SELECT DATE(access_time) AS date, COUNT(*) AS pv, COUNT(DISTINCT ip) AS uv
        FROM access_logs
        GROUP BY DATE(access_time)
        ORDER BY date DESC
        LIMIT 30
    ''',
    '热门接口 TOP 10': '''
        SELECT url, COUNT(*) AS visit_count
        FROM access_logs
        GROUP BY url
        ORDER BY visit_count DESC
        LIMIT 10
    ''',
    '状态码分布': '''
        SELECT status_code, COUNT(*) AS count,
               ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM access_logs), 2) AS percentage
        FROM access_logs
        GROUP BY status_code
        ORDER BY count DESC
    ''',
    '访问量最高 IP TOP 10': '''
        SELECT ip, COUNT(*) AS visit_count
        FROM access_logs
        GROUP BY ip
        ORDER BY visit_count DESC
        LIMIT 10
    ''',
    '每小时访问趋势': '''
        SELECT HOUR(access_time) AS hour, COUNT(*) AS visit_count
        FROM access_logs
        GROUP BY HOUR(access_time)
        ORDER BY hour
    ''',
    '异常状态码 4xx/5xx': '''
        SELECT status_code, COUNT(*) AS count
        FROM access_logs
        WHERE status_code >= 400
        GROUP BY status_code
        ORDER BY count DESC
    ''',
    '最近7天趋势': '''
        SELECT DATE(access_time) AS date, COUNT(*) AS pv,
               COUNT(DISTINCT ip) AS uv,
               SUM(CASE WHEN status_code >= 400 THEN 1 ELSE 0 END) AS error_count
        FROM access_logs
        WHERE access_time >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)
        GROUP BY DATE(access_time)
        ORDER BY date DESC
    ''',
}


def format_table(rows, headers):
    if not rows:
        return '(无数据)\n'
        
    col_widths = [len(h) for h in headers]
    for row in rows:
        for i, val in enumerate(row):
            col_widths[i] = max(col_widths[i], len(str(val)))

    lines = []

    header_line = ' | '.join(h.ljust(col_widths[i]) for i, h in enumerate(headers))
    lines.append(header_line)
    lines.append('-+-'.join('-' * col_widths[i] for i in range(len(headers))))

    for row in rows:
        line = ' | '.join(str(val).ljust(col_widths[i]) for i, val in enumerate(row))
        lines.append(line)

    lines.append('')
    return '\n'.join(lines)


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    report_file = os.path.join(OUTPUT_DIR,
                               f'report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.txt')

    try:
        conn = pymysql.connect(**DB_CONFIG)
    except pymysql.Error as e:
        print(f'数据库连接失败: {e}')
        sys.exit(1)

    lines = []
    lines.append('=' * 60)
    lines.append(f'  日志分析报告 - {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    lines.append('=' * 60)

    try:
        with conn.cursor() as cursor:
            for title, sql in QUERIES.items():
                lines.append(f'\n--- {title} ---\n')
                cursor.execute(sql)
                rows = cursor.fetchall()
                headers = [desc[0] for desc in cursor.description]
                lines.append(format_table(rows, headers))
    finally:
        conn.close()

    report = '\n'.join(lines)

    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(report)

    print(report)
    print(f'报告已保存至: {report_file}')


if __name__ == '__main__':
    main()
