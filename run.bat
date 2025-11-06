@echo off
REM YOLO 物體檢測與追蹤系統 - UV 快速啟動腳本 (Windows)

echo ================================
echo YOLO 物體檢測與追蹤系統
echo ================================
echo.

REM 檢查 uv 是否安裝
where uv >nul 2>nul
if %errorlevel% neq 0 (
    echo 警告: UV 未安裝
    echo 請訪問 https://github.com/astral-sh/uv 下載安裝
    echo.
    pause
    exit /b 1
)

REM 同步依賴
echo 正在同步依賴...
uv sync

echo.
echo 專案已準備就緒！
echo.
echo 使用方式:
echo.
echo   1. 運行演示:
echo      uv run python scripts/demo.py
echo.
echo   2. 處理視頻:
echo      uv run python -m src.main --mode video --video your_video.mp4
echo.
echo   3. MOT17 評估:
echo      uv run python -m src.main --mode mot17
echo.
echo   4. 運行測試:
echo      uv run pytest
echo.
echo   5. 進入虛擬環境:
echo      .venv\Scripts\activate
echo.

pause
