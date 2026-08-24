# 后端服务 Dockerfile
FROM python:3.11-slim

# 设置环境变量
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# 设置工作目录
WORKDIR /app

# 安装系统依赖（部分Python包可能需要编译）
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# 先复制依赖文件，利用 Docker 缓存层
COPY pyproject.toml ./

# 安装 Python 依赖（pip install . 会读取 pyproject.toml 中的 dependencies）
RUN pip install --upgrade pip && \
    pip install .

# 复制源代码
COPY src/ ./src/

# 创建数据目录（运行时会通过 volume 挂载）
RUN mkdir -p /app/data/uploads /app/data/reports /app/data/templates /app/data/chroma

# 暴露端口
EXPOSE 8000

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=15s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

# 启动命令（--app-dir 指定应用所在目录，保持工作目录为 /app 以确保相对路径正确）
CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--app-dir", "/app/src"]
