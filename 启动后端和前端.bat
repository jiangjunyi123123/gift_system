@echo off
chcp 65001 >nul
echo ========================================
echo   吾悦有礼 - 启动后端与前端
echo ========================================
cd /d "%~dp0"

echo.
echo [1/2] 正在新窗口启动后端 (Django 8000)...
start "Django 后端" cmd /k "cd /d "%~dp0" && python manage.py runserver 8000"
echo 已启动后端窗口，请勿关闭。
echo.

echo [2/2] 等待 5 秒后启动前端 (Vite 5173)...
timeout /t 5 /nobreak >nul

echo 正在启动前端...
cd frontend\gift-system-frontend
start "Vite 前端" cmd /k "cd /d "%~dp0frontend\gift-system-frontend" && npm run dev"
cd /d "%~dp0"

echo.
echo 完成。请：
echo   1. 保留「Django 后端」和「Vite 前端」两个窗口不要关闭
echo   2. 浏览器打开 http://localhost:5173 进行登录
echo.
pause
