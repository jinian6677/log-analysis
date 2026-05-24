import re
import sys
import os
import logging
from datetime import datetime
from itertools import islice

import pymysql
from db_config import DB_CONFIG, LOG_FILE

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(os.path.dirname(__file__), '..', 'logs', 'parser.log')),
        logging.StreamHandler(),
    ]
)
log = logging.getLogger(__name__)

LOG_PATTERN = re.compile(
    r'(?P<ip>\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})\s+'
    r'\S+\s+\S+\s+'                   
    r'\[(?P<time>[^\]]+)\]\s+'
    r'"(?P<method>[A-Z]+)\s+(?P<url>[^\s]+)\s+[^"]*"\s+'
    r'(?P<status>\d{3})\s+'
    r'(?P<bytes>\d+)'
)


def parse_nginx_time(time_str):
    dt_part = time_str.split()[0]
    return datetime.strptime(dt_part, '%d/%b/%Y:%H:%M:%S')


def parse_log_line(line):
    match = LOG_PATTERN.search(line)
    if not match:
        return None

    try:
        return {
            'ip': match.group('ip'),
            'access_time': parse_nginx_time(match.group('time')),
            'method': match.group('method'),
            'url': match.group('url'),
            'status_code': int(match.group('status')),
            'body_bytes': int(match.group('bytes')),
        }
    except ValueError:
        return None


def read_logs_in_batches(filepath, batch_size=2000):
    batch = []
    failed_lines = []

    with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
        for line_no, line in enumerate(f, 1):
            parsed = parse_log_line(line.strip())
            if parsed:
                batch.append(parsed)
            else:
                failed_lines.append(line_no)

            if len(batch) >= batch_size:
                yield batch
                batch = []

        if batch:
            yield batch

    return failed_lines


def insert_batch(conn, data):
    sql = '''INSERT INTO access_logs
                (ip, access_time, method, url, status_code, body_bytes)
             VALUES (%(ip)s, %(access_time)s, %(method)s,
                     %(url)s, %(status_code)s, %(body_bytes)s)'''

    with conn.cursor() as cursor:
        cursor.executemany(sql, data)
    conn.commit()


def main():
    log_file = sys.argv[1] if len(sys.argv) > 1 else LOG_FILE

    if not os.path.exists(log_file):
        log.error(f'日志文件不存在: {log_file}')
        sys.exit(1)

    log.info(f'开始解析日志文件: {log_file}')

    try:
        conn = pymysql.connect(**DB_CONFIG)
    except pymysql.Error as e:
        log.error(f'数据库连接失败: {e}')
        sys.exit(1)

    total_count = 0
    batch_count = 0
    all_failed_lines = []

    try:
        for batch in read_logs_in_batches(log_file):
            insert_batch(conn, batch)
            total_count += len(batch)
            batch_count += 1
            log.info(f'  第 {batch_count} 批: 已导入 {total_count} 条')

    except pymysql.Error as e:
        log.error(f'数据库写入失败（已导入 {total_count} 条后出错）: {e}')
        sys.exit(1)
    finally:
        conn.close()

    log.info(f'导入完成: 成功 {total_count} 条，跳过 {len(all_failed_lines)} 行格式异常')


if __name__ == '__main__':
    main()
