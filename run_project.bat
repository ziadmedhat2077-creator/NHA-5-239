@echo off
setlocal
cd /d "%~dp0"

set "PYTHON=%~dp0.venv\Scripts\python.exe"

if not exist "%PYTHON%" (
    echo ERROR: .venv Python was not found.
    echo Expected: "%PYTHON%"
    pause
    exit /b 1
)

:menu
cls
echo ==========================================
echo              NHA-5-239
echo ==========================================
echo.
echo 1. Train models
echo 2. Run app.py
echo 3. Exit
echo.
set /p "choice=Choose an option (1-3): "

if "%choice%"=="1" goto train
if "%choice%"=="2" goto runapp
if "%choice%"=="3" goto end
echo Invalid choice.
pause
goto menu

:train
if not exist "%~dp0src\train_model.py" (
    echo ERROR: src\train_model.py was not found.
    pause
    goto menu
)
"%PYTHON%" -m src.train_model
echo.
pause
goto menu

:runapp
if not exist "%~dp0app.py" (
    echo ERROR: app.py was not found beside this BAT file.
    echo Expected: "%~dp0app.py"
    pause
    goto menu
)
"%PYTHON%" -m streamlit run "%~dp0app.py"
echo.
pause
goto menu

:end
endlocal
exit /b 0
