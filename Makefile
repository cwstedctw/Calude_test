# YOLO 物體檢測與追蹤系統 Makefile
# 支援 UV 和傳統 pip 兩種方式

# 檢測是否使用 UV
UV := $(shell command -v uv 2> /dev/null)
ifdef UV
    PIP := uv pip
    RUN := uv run
    SYNC := uv sync
else
    PIP := pip
    RUN :=
    SYNC := pip install -e .
endif

.PHONY: help install test clean format lint demo

help:  ## 顯示幫助信息
	@echo "YOLO 物體檢測與追蹤系統"
	@echo ""
ifdef UV
	@echo "✓ 使用 UV 包管理器"
else
	@echo "使用傳統 pip (建議安裝 UV: https://github.com/astral-sh/uv)"
endif
	@echo ""
	@echo "可用命令:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

setup:  ## 快速設置（推薦使用 ./run.sh）
ifdef UV
	uv sync
else
	pip install -r requirements.txt
	pip install -e .
endif

install:  ## 安裝依賴
ifdef UV
	uv sync
else
	pip install -r requirements.txt
	pip install -e .
endif

install-dev:  ## 安裝開發依賴
ifdef UV
	uv sync --extra dev
else
	pip install -r requirements.txt
	pip install -e ".[dev]"
endif

test:  ## 運行測試
	$(RUN) pytest tests/ -v

test-cov:  ## 運行測試並生成覆蓋率報告
	$(RUN) pytest tests/ -v --cov=src --cov-report=html --cov-report=term

format:  ## 格式化代碼
	$(RUN) black src/ tests/ scripts/

lint:  ## 代碼檢查
	$(RUN) flake8 src/ tests/ scripts/ --max-line-length=100
	$(RUN) pylint src/ --max-line-length=100

type-check:  ## 類型檢查
	$(RUN) mypy src/ --ignore-missing-imports

demo:  ## 運行演示
	$(RUN) python scripts/demo.py

download-mot17:  ## 下載MOT17數據集
	$(RUN) python scripts/download_mot17.py

clean:  ## 清理臨時文件
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	rm -rf build/ dist/ .pytest_cache/ .coverage htmlcov/

clean-data:  ## 清理數據文件
	rm -rf data/output/*
	rm -rf logs/*

run-video:  ## 運行視頻處理 (需要設置 VIDEO 變量)
	@if [ -z "$(VIDEO)" ]; then \
		echo "錯誤: 請設置 VIDEO 變量"; \
		echo "用法: make run-video VIDEO=path/to/video.mp4"; \
		exit 1; \
	fi
	$(RUN) python -m src.main --mode video --video $(VIDEO) --output output.mp4 --display

run-mot17:  ## 運行MOT17評估
	$(RUN) python -m src.main --mode mot17

all: clean install test  ## 完整構建流程

.DEFAULT_GOAL := help
