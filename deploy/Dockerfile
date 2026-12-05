FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    TZ=Asia/Shanghai

WORKDIR /app

# 本地 efo 包：requirements 中的 -e ./packages/efo 依赖它，必须先于 pip 拷入
COPY packages/ ./packages/

# 依赖先行，利用镜像层缓存（使用华为云 PyPI 镜像源，境内构建更快）
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt -i https://repo.huaweicloud.com/repository/pypi/simple

COPY app/ ./app/
COPY migrations/ ./migrations/
COPY data/demo/json/ ./data/demo/json/

EXPOSE 8080
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
