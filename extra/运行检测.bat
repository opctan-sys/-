@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

set "PY=%~dp0.venv_yolo\Scripts\python.exe"
if not exist "%PY%" (
  echo [错误] 没找到 .venv_yolo 目录
  pause
  exit /b 1
)

set "EXTRA="
if "%NO_SHOW%"=="1" set "EXTRA=--no-show"

set "IMG=%~1"
if not defined IMG (
  echo.
  echo   野生动物检测
  echo   ----------------------------------------
  echo   把这个窗口之外的图片文件直接拖进来，
  echo   或者粘贴图片的完整路径，然后按回车。
  echo.
  echo 图片路径:
  set /p "IMG="
)

if not defined IMG exit /b 1
set "IMG=%IMG:"=%"
if not exist "%IMG%" (
  echo [错误] 找不到文件: %IMG%
  pause
  exit /b 1
)

echo.
"%PY%" infer.py --image "%IMG%" %EXTRA%
echo.
echo   检测完成，按任意键关闭窗口。
if not "%PAUSE_ONCE%"=="1" pause >nul
