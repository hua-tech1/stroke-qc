#!/usr/bin/env bash
# 华为云 ECS 一键部署脚本（在仓库根目录执行）
# 兼容 Ubuntu/Debian(apt) 与 Huawei Cloud EulerOS / openEuler / CentOS(dnf|yum)
# 前置：已把代码放到 ECS（git clone -b sync-local ... 或 scp 上传），且已填写 deploy/.env.cloud
set -euo pipefail

cd "$(dirname "$0")/.."

echo "== 1/5 安装基础环境 =="
if ! command -v docker >/dev/null 2>&1; then
  if command -v apt-get >/dev/null 2>&1; then
    echo "  包管理器: apt"
    sudo apt-get update -qq
    sudo apt-get install -y -qq docker.io docker-compose-v2 git postgresql-client curl
  elif command -v dnf >/dev/null 2>&1; then
    echo "  包管理器: dnf（EulerOS / openEuler）"
    sudo dnf install -y -q docker git postgresql curl
    sudo dnf install -y -q docker-compose-plugin 2>/dev/null || sudo dnf install -y -q docker-compose 2>/dev/null || true
  elif command -v yum >/dev/null 2>&1; then
    echo "  包管理器: yum"
    sudo yum install -y -q docker git postgresql curl
    sudo yum install -y -q docker-compose-plugin 2>/dev/null || sudo yum install -y -q docker-compose 2>/dev/null || true
  else
    echo "无法识别包管理器，请手动安装 docker / git / postgresql-client"
    exit 1
  fi
  sudo systemctl enable --now docker
  sudo usermod -aG docker "$USER" || true
fi

# compose 插件缺失时给出明确提示
if ! docker compose version >/dev/null 2>&1; then
  echo "!! 未检测到 docker compose 插件，尝试安装 compose 插件包…"
  if command -v dnf >/dev/null 2>&1; then sudo dnf install -y -q docker-compose-plugin || true; fi
  if command -v yum >/dev/null 2>&1 && ! docker compose version >/dev/null 2>&1; then sudo yum install -y -q docker-compose-plugin || true; fi
fi

echo "== 2/5 检查环境变量 =="
if [ ! -f deploy/.env.cloud ]; then
  echo "缺少 deploy/.env.cloud，请先 cp deploy/.env.cloud.example deploy/.env.cloud 并填写 RDS/DCS 地址与密码"
  exit 1
fi
# shellcheck disable=SC1091
set -a; . deploy/.env.cloud; set +a
: "${PG_DSN:?PG_DSN 为空}"
: "${REDIS_HOST:?REDIS_HOST 为空}"
: "${SESSION_SECRET:?SESSION_SECRET 为空（生成：python3 -c 'import secrets;print(secrets.token_urlsafe(48))'）}"

echo "== 3/5 初始化数据库（001→006，顺序不能换）=="
for f in 001_init 002_defs 003_seed_demo 004_findings 005_auth 006_detector_sink; do
  echo "  - $f"
  psql "$PG_DSN" -v ON_ERROR_STOP=1 -f "migrations/$f.sql" >/dev/null
done

echo "== 4/5 起服务 =="
docker compose -f deploy/docker-compose.cloud.yml --env-file deploy/.env.cloud up -d --build

echo "== 5/5 健康检查 =="
for i in $(seq 1 40); do
  code=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8080/health || true)
  if [ "$code" = "200" ]; then echo "  /health 200 OK（第 ${i} 次）"; break; fi
  sleep 2
done
echo "完成。公网访问：http://<你的EIP>/login  （qc / Demo@2026）"
