# 企业数据报表生成转发 Agent

基于 LangGraph + LangChain + DeepSeek 的企业级数据报表智能体，支持数据分析、PPT生成、多渠道转发，含人机回环。

## 技术栈

- **编排核心**: LangGraph (状态机 + interrupt 人机回环)
- **工具封装**: LangChain Tools
- **大模型**: DeepSeek (OpenAI 兼容接口)
- **数据处理**: pandas + matplotlib
- **报表生成**: python-pptx
- **短期记忆**: Redis
- **长期记忆**: SQLite + Chroma (本地向量库)
- **后端**: FastAPI + Python 3.11+
- **前端**: React + TypeScript + Vite
- **部署**: Docker + docker-compose (后端 + Redis 一键启动)

## 快速开始

### 方式一：Docker 一键启动（推荐）

只需安装 Docker Desktop，一条命令启动后端 + Redis：

```bash
# 1. 复制环境变量配置
cp .env.docker.example .env
# 编辑 .env，填入你的 DeepSeek API Key

# 2. 构建并启动
docker-compose up -d --build

# 3. 查看日志
docker-compose logs -f backend
```

Windows 用户可直接双击 `start-docker.bat` 一键启动。

启动后访问：
- 后端 API: http://localhost:8000
- API 文档: http://localhost:8000/docs
- 健康检查: http://localhost:8000/health

停止服务：`docker-compose down` 或双击 `stop-docker.bat`

### 方式二：本地开发启动

#### 1. 启动 Redis

```bash
docker-compose up -d redis
```

> 没有 Docker 也可以安装 [Redis for Windows](https://github.com/tporadowski/redis/releases)，后端会在 Redis 不可用时自动降级为内存存储。

#### 2. 安装后端依赖

```bash
cd backend
uv sync
```

#### 3. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env，填入 DeepSeek API Key
```

#### 4. 启动后端

```bash
cd backend
uv run python src/main.py
```

后端启动在 `http://localhost:8000`，API 文档: `http://localhost:8000/docs`

#### 5. 启动前端

```bash
cd frontend
npm install
npm run dev
```

前端启动在 `http://localhost:3000`，已配置代理转发 API 请求到后端 8000 端口。

## 核心流程

```
用户输入 → 意图识别 → 数据收集 → 数据分析 → [数据确认-人机回环]
→ PPT生成 → [报表预览-人机回环] → 渠道转发(飞书/钉钉/邮件) → 完成
```

## 项目结构

```
backend/
├── src/
│   ├── main.py                 # 启动入口
│   ├── api/                    # API接口层 (路由/Schema/依赖注入)
│   ├── application/            # 应用服务层 (用例编排)
│   ├── agent/                  # Agent编排层 (LangGraph状态机)
│   ├── tools/                  # 工具层 (数据分析/PPT生成/转发)
│   ├── memory/                 # 记忆层 (Redis/SQLite/Chroma)
│   ├── domain/                 # 领域层 (实体/枚举)
│   ├── infrastructure/         # 基础设施层 (配置/DB/LLM/安全)
│   └── common/                 # 通用模块
├── migrations/                 # 数据库脚本
├── data/                       # 运行时数据
└── pyproject.toml
```

## API 概览

| 模块 | 端点 | 说明 |
|---|---|---|
| 认证 | POST /api/v1/auth/register | 注册 |
| | POST /api/v1/auth/login | 登录 |
| 会话 | GET/POST /api/v1/sessions | 会话管理 |
| 对话 | POST /api/v1/chat | SSE流式对话 |
| | POST /api/v1/chat/resume | 人机回环恢复 |
| 文件 | POST /api/v1/files/upload | 文件上传 |
| 模板 | POST /api/v1/templates/upload | PPT模板上传 |
| 报表 | GET /api/v1/reports | 报表历史 |
