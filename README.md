# YOLO 物體檢測與追蹤系統

基於 YOLOv8 的多物體檢測與追蹤系統，支援 MOT17 數據集評估，採用模組化設計，可輕鬆切換不同追蹤算法。

## 功能特色

- **最新 YOLO 檢測**: 使用 YOLOv8 進行高精度物體檢測
- **可插拔追蹤器**: 支援多種追蹤算法（ByteTrack、DeepSORT、SORT 等）
- **MOT17 評估**: 完整的 MOT 評估指標（MOTA、MOTP、IDF1 等）
- **模組化設計**: 清晰的代碼結構，易於擴展和維護
- **TDD 開發**: 完整的單元測試覆蓋
- **繁體中文註釋**: 所有代碼均有詳細的中文註釋

## 專案結構

```
.
├── configs/                # 配置文件
│   └── config.yaml        # 主配置文件
├── data/                  # 數據目錄
│   ├── mot17/            # MOT17 數據集
│   ├── models/           # 模型文件
│   └── output/           # 輸出結果
├── src/                   # 源代碼
│   ├── detector/         # 檢測器模組
│   │   └── yolo_detector.py
│   ├── tracker/          # 追蹤器模組
│   │   ├── base_tracker.py
│   │   ├── byte_tracker.py
│   │   └── tracker_factory.py
│   ├── evaluator/        # 評估器模組
│   │   └── mot_evaluator.py
│   ├── utils/            # 工具模組
│   │   ├── config_loader.py
│   │   ├── logger.py
│   │   └── visualizer.py
│   └── main.py           # 主程序
├── tests/                # 測試
│   ├── unit/            # 單元測試
│   └── integration/     # 整合測試
├── scripts/              # 腳本
│   └── download_mot17.py
├── requirements.txt      # 依賴項
├── setup.py             # 安裝配置
└── README.md            # 說明文檔
```

## 快速開始 ⚡

### 方式一：使用 UV（推薦，超快！）

```bash
# 1. 安裝 UV（一次性）
curl -LsSf https://astral.sh/uv/install.sh | sh  # macOS/Linux
# 或訪問 https://github.com/astral-sh/uv 查看其他安裝方式

# 2. 運行啟動腳本（自動安裝所有依賴）
./run.sh        # Linux/Mac
# 或
run.bat         # Windows

# 3. 開始使用！
uv run python scripts/demo.py
```

**為什麼選擇 UV？** ⚡ 比 pip 快 10-100 倍！[了解更多](README_UV.md)

### 方式二：傳統 pip 方式

```bash
# 1. 創建虛擬環境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate     # Windows

# 2. 安裝依賴
pip install -r requirements.txt
pip install -e .
```

## 使用方式

### 1. 處理視頻

```bash
python -m src.main --mode video --video path/to/video.mp4 --output output.mp4 --display
```

參數說明:
- `--mode video`: 視頻處理模式
- `--video`: 輸入視頻路徑
- `--output`: 輸出視頻路徑（可選）
- `--display`: 是否顯示處理過程

### 2. MOT17 評估

#### 下載 MOT17 數據集

```bash
python scripts/download_mot17.py
```

或手動下載並解壓到 `data/mot17/` 目錄。

#### 運行評估

```bash
python -m src.main --mode mot17
```

指定特定序列:

```bash
python -m src.main --mode mot17 --sequences MOT17-02 MOT17-04
```

## 配置

編輯 `configs/config.yaml` 來自定義系統行為:

```yaml
# 檢測器配置
detector:
  model_name: "yolov8n.pt"  # yolov8n/s/m/l/x
  conf_threshold: 0.25
  device: "cuda"  # cuda 或 cpu

# 追蹤器配置
tracker:
  type: "bytetrack"  # 追蹤器類型
  max_age: 30
  min_hits: 3

  bytetrack:
    track_thresh: 0.5
    match_thresh: 0.8
```

## 切換追蹤算法

系統採用可插拔設計，可輕鬆切換追蹤算法:

### 使用配置文件

修改 `configs/config.yaml`:

```yaml
tracker:
  type: "bytetrack"  # 更改為其他追蹤器
```

### 添加自定義追蹤器

1. 創建新的追蹤器類別，繼承 `BaseTracker`:

```python
from src.tracker.base_tracker import BaseTracker

class MyTracker(BaseTracker):
    def update(self, detections):
        # 實現追蹤邏輯
        pass
```

2. 註冊追蹤器:

```python
from src.tracker.tracker_factory import TrackerFactory

TrackerFactory.register_tracker("mytracker", MyTracker)
```

## 測試

### 運行所有測試

```bash
pytest
```

### 運行特定測試

```bash
pytest tests/unit/test_detector.py
pytest tests/unit/test_tracker.py
```

### 查看測試覆蓋率

```bash
pytest --cov=src --cov-report=html
```

## 評估指標說明

- **MOTA** (Multiple Object Tracking Accuracy): 多物體追蹤準確度
- **MOTP** (Multiple Object Tracking Precision): 多物體追蹤精確度
- **IDF1**: ID F1 分數，衡量 ID 一致性
- **Precision**: 精確率
- **Recall**: 召回率
- **FP**: 誤檢數量
- **FN**: 漏檢數量
- **ID Switches**: ID 切換次數
- **Fragmentations**: 追蹤碎片化次數

## 開發實踐

本專案採用以下軟件開發最佳實踐:

### 1. 測試驅動開發 (TDD)
- 先寫測試，後寫實現
- 完整的單元測試覆蓋
- 持續整合測試

### 2. 模組化設計
- 清晰的模組劃分
- 單一職責原則
- 低耦合高內聚

### 3. 設計模式
- **工廠模式**: TrackerFactory 用於創建追蹤器
- **策略模式**: 可插拔的追蹤算法
- **單例模式**: 配置和日誌管理

### 4. 代碼品質
- 使用 Black 格式化代碼
- 使用 Flake8 檢查代碼風格
- 使用 MyPy 進行類型檢查
- 使用 Pylint 進行靜態分析

### 5. 文檔
- 所有函數都有詳細的 docstring
- 繁體中文註釋
- 完整的 README 說明

## 性能優化建議

### 1. 使用 GPU 加速

```yaml
detector:
  device: "cuda"
```

### 2. 調整模型大小

選擇合適的 YOLO 模型:
- `yolov8n.pt`: 最快，適合實時應用
- `yolov8s.pt`: 速度和精度平衡
- `yolov8m.pt`: 更高精度
- `yolov8l.pt`: 高精度
- `yolov8x.pt`: 最高精度

### 3. 調整檢測閾值

```yaml
detector:
  conf_threshold: 0.5  # 提高閾值減少誤檢
```

## 常見問題

### Q: CUDA 不可用怎麼辦？
A: 系統會自動切換到 CPU。如需使用 GPU，請安裝支援 CUDA 的 PyTorch。

### Q: 如何添加新的追蹤算法？
A: 參考「添加自定義追蹤器」章節，繼承 `BaseTracker` 並實現 `update` 方法。

### Q: MOT17 數據集下載失敗？
A: 可手動從 [MOTChallenge](https://motchallenge.net/) 下載並解壓到 `data/mot17/`。

## 授權

MIT License

## 貢獻

歡迎提交 Issue 和 Pull Request！

## 聯絡

如有問題，請開 Issue 或聯絡專案維護者。

---

**注意**: 本專案僅供學習和研究使用。
