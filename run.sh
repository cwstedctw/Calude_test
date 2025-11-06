#!/bin/bash
# YOLO 物體檢測與追蹤系統 - UV 快速啟動腳本

set -e

# 顏色定義
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}================================${NC}"
echo -e "${GREEN}YOLO 物體檢測與追蹤系統${NC}"
echo -e "${GREEN}================================${NC}"
echo ""

# 檢查 uv 是否安裝
if ! command -v uv &> /dev/null; then
    echo -e "${YELLOW}⚠️  UV 未安裝，正在安裝...${NC}"
    curl -LsSf https://astral.sh/uv/install.sh | sh
    echo -e "${GREEN}✓ UV 安裝完成${NC}"
    echo ""
fi

# 同步依賴
echo -e "${YELLOW}📦 同步依賴...${NC}"
uv sync

echo -e "${GREEN}✓ 依賴同步完成${NC}"
echo ""

# 顯示使用方式
echo -e "${GREEN}🚀 專案已準備就緒！${NC}"
echo ""
echo "使用方式:"
echo ""
echo "  1. 運行演示:"
echo -e "     ${YELLOW}uv run python scripts/demo.py${NC}"
echo ""
echo "  2. 處理視頻:"
echo -e "     ${YELLOW}uv run python -m src.main --mode video --video your_video.mp4${NC}"
echo ""
echo "  3. MOT17 評估:"
echo -e "     ${YELLOW}uv run python -m src.main --mode mot17${NC}"
echo ""
echo "  4. 運行測試:"
echo -e "     ${YELLOW}uv run pytest${NC}"
echo ""
echo "  5. 進入虛擬環境:"
echo -e "     ${YELLOW}source .venv/bin/activate${NC}"
echo ""
