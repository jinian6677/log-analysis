import random
import os
from datetime import datetime, timedelta

IPS = [f'192.168.1.{i}' for i in range(1, 80)] + \
      [f'10.0.0.{i}' for i in range(1, 40)] + \
      [f'172.16.0.{i}' for i in range(1, 20)] + \
      [f'114.114.114.{i}' for i in range(1, 10)] + \
      [f'223.5.5.{i}' for i in range(1, 10)]

URLS_HOT  = ['/api/user', '/api/product/list', '/api/search', '/home', '/api/recommend', '/api/product/detail']
URLS_WARM = ['/api/user/login', '/api/order/list', '/static/js/app.js', '/static/css/main.css']
URLS_COLD = ['/api/user/register', '/api/order/create', '/api/order/pay',
             '/api/config', '/about', '/contact',
             '/static/img/logo.png', '/static/img/banner.jpg', '/favicon.ico']
URLS = URLS_HOT + URLS_WARM + URLS_COLD

METHODS = ['GET']*7 + ['POST']*2 + ['DELETE']

STATUS_CODES = [200]*80 + [301]*5 + [404]*10 + [500]*5
STATUS_SIZE = {200: (500, 50000), 301: (200, 800), 404: (100, 1200), 500: (80, 600)}

USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/119.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) Safari/605.1.15',
    'Mozilla/5.0 (X11; Linux x86_64) Firefox/120.0',
    'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15',
    'Mozilla/5.0 (Linux; Android 13; SM-S9080) Chrome/120.0.0.0 Mobile',
    'curl/7.88.1',
    'Python-requests/2.31.0',
]

REFERERS = ['-']*4 + ['https://www.google.com/', 'https://www.baidu.com/', 'https://github.com/']


def weighted_url():
    r = random.random()
    if r < 0.55:
        return random.choice(URLS_HOT)
    elif r < 0.80:
        return random.choice(URLS_WARM)
    else:
        return random.choice(URLS_COLD)


def nginx_time(dt):
    return dt.strftime('%d/%b/%Y:%H:%M:%S +0800')


def generate_line(dt):
    ip = random.choice(IPS)
    method = random.choice(METHODS)
    url = weighted_url()
    status = random.choice(STATUS_CODES)
    lo, hi = STATUS_SIZE.get(status, (100, 1000))
    body_bytes = random.randint(lo, hi)
    referer = random.choice(REFERERS)
    ua = random.choice(USER_AGENTS)
    return (f'{ip} - - [{nginx_time(dt)}] "{method} {url} HTTP/1.1" '
            f'{status} {body_bytes} "{referer}" "{ua}"')


def main():
    output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
    os.makedirs(output_dir, exist_ok=True)
    output_file = os.path.join(output_dir, 'access.log')

    total_lines = 0
    start_date = datetime.now() - timedelta(days=30)

    with open(output_file, 'w', encoding='utf-8') as f:
        for day_offset in range(30):
            date = start_date + timedelta(days=day_offset)
            weekday = date.weekday()

            days_ips = random.sample(IPS, random.randint(50, len(IPS)))

            if weekday >= 5:
                count = random.randint(150, 400)
                days_ips = random.sample(days_ips, len(days_ips) * 2 // 3)
            else:
                count = random.randint(350, 900)

            if weekday < 5:
                hour_weights = [1,1,1,1,1,2,4,6,10,12,9,7,5,5,5,6,7,9,9,7,5,4,3,1]
            else:
                hour_weights = [2,2,1,1,1,1,2,3,6,8,9,8,7,6,6,6,5,5,4,3,3,2,2,2]

            spike_url = random.choice(URLS) if random.random() < 0.15 else None

            for _ in range(count):
                hour = random.choices(range(24), weights=hour_weights, k=1)[0]
                minute = random.randint(0, 59)
                second = random.randint(0, 59)
                dt = date.replace(hour=hour, minute=minute, second=second)
                line = generate_line(dt)
                if spike_url:
                    line = line.replace(random.choice(URLS), spike_url) if random.random() < 0.3 else line
                f.write(line + '\n')
                total_lines += 1

    print(f'已生成 {total_lines} 条模拟日志 -> {output_file}')


if __name__ == '__main__':
    main()
