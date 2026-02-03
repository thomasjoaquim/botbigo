@echo off
echo ========================================
echo    BOT BIGO LIVE + DASHBOARD
echo ========================================
echo.
echo Iniciando sistema completo...
echo.
echo 1. Criando banco de dados...
python database.py
echo.
echo 2. Iniciando dashboard em segundo plano...
start "Dashboard" python dashboard_server.py
echo.
echo 3. Aguardando dashboard inicializar...
timeout /t 3 /nobreak > nul
echo.
echo 4. Abrindo dashboard no navegador...
start http://localhost:5000
echo.
echo 5. Iniciando bot principal...
echo.
python bot_polling.py
echo.
echo Sistema encerrado.
pause