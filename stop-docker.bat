@echo off
chcp 65001 >nul
echo ============================================
echo   企业数据报表 Agent - 停止 Docker 服务
echo ============================================
echo.

docker-compose down

echo.
echo 服务已停止
echo.
pause
