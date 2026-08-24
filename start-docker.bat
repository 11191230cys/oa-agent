@echo off
chcp 65001 >nul
echo ============================================
echo   企业数据报表 Agent - Docker 一键启动
echo ============================================
echo.

REM 检查 Docker 是否安装
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未检测到 Docker，请先安装 Docker Desktop
    echo 下载地址: https://www.docker.com/products/docker-desktop/
    echo.
    pause
    exit /b 1
)

REM 检查 Docker 是否运行
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] Docker 未运行，请先启动 Docker Desktop
    echo.
    pause
    exit /b 1
)

echo [1/3] 检查 .env 配置文件...
if not exist ".env" (
    echo [提示] 未找到 .env 文件，正在从 .env.docker.example 创建...
    copy ".env.docker.example" ".env" >nul
    echo [提示] 已创建 .env，请编辑填入你的 DeepSeek API Key
    echo        文件路径: %cd%\.env
    echo.
    echo 配置完成后重新运行此脚本
    pause
    exit /b 0
)

echo [2/3] 构建并启动容器（首次构建可能需要几分钟）...
echo.
docker-compose up -d --build

if %errorlevel% neq 0 (
    echo.
    echo [错误] 启动失败，请检查上方错误信息
    pause
    exit /b 1
)

echo.
echo [3/3] 等待服务就绪...
timeout /t 5 /nobreak >nul

echo.
echo ============================================
echo   启动完成！
echo ============================================
echo.
echo   后端 API:    http://localhost:8000
echo   API 文档:    http://localhost:8000/docs
echo   健康检查:    http://localhost:8000/health
echo   Redis:       localhost:6379
echo.
echo   查看日志:    docker-compose logs -f backend
echo   停止服务:    docker-compose down
echo   重启服务:    docker-compose restart
echo.
echo   前端开发服务器需要单独启动:
echo   cd frontend ^&^& npm run dev
echo   前端地址: http://localhost:3000
echo.
pause
