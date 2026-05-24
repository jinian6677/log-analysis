#!/bin/bash
# =============================================
# Linux 日志分析系统 - 一键启动脚本
# 用法: bash shell/run.sh
# 配合 Crontab: 0 1 * * * cd /path/to/log-analysis && bash shell/run.sh
# =============================================

set -e  # 遇到错误立即退出

# ---------- 配置区 ----------
PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
LOG_DIR="${PROJECT_DIR}/logs"
PYTHON="python3"  # 有些系统用 python3，如果需要改这里

# ---------- 日志函数 ----------
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*"
}

# ---------- 开始执行 ----------
log "========== 日志分析任务开始 =========="

# 1. 检查 Python 环境
if ! command -v ${PYTHON} &>/dev/null; then
    log "错误: 未找到 ${PYTHON}，请确认 Python 已安装"
    exit 1
fi

# 2. 检查依赖包
${PYTHON} -c "import pymysql" 2>/dev/null || {
    log "错误: pymysql 未安装，请执行 pip install pymysql"
    exit 1
}

# 3. 解析日志并入库
log "开始解析日志..."
${PYTHON} "${PROJECT_DIR}/scripts/log_parser.py" "${LOG_DIR}/access.log"

# 4. 生成统计报告
log "生成统计报告..."
${PYTHON} "${PROJECT_DIR}/scripts/run_stats.py"

log "========== 日志分析任务完成 =========="
