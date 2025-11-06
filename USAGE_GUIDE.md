# 🎯 使用指南

## 快速開始（3 步驟）

### 1️⃣ 克隆專案

```bash
git clone https://github.com/cwstedctw/Calude_test.git
cd Calude_test
git checkout claude/yolo-object-detection-tracker-011CUqqxdft8qvUFkW9gz2fw
```

### 2️⃣ 安裝依賴

**方式 A: 使用 UV（超快，推薦！）**

```bash
# 一鍵啟動
./run.sh        # Linux/Mac
run.bat         # Windows
```

**方式 B: 使用 pip**

```bash
pip install -r requirements.txt
pip install -e .
```

### 3️⃣ 運行演示

```bash
# 使用 UV
uv run python scripts/demo.py

# 或使用 python
python scripts/demo.py
```

---

## 📹 視頻追蹤

### 處理本地視頻

```bash
# 使用 UV
uv run python -m src.main --mode video \
    --video path/to/your/video.mp4 \
    --output result.mp4 \
    --display

# 使用 make
make run-video VIDEO=path/to/your/video.mp4
```

### 參數說明

- `--mode video`: 視頻處理模式
- `--video`: 輸入視頻路徑
- `--output`: 輸出視頻路徑（可選）
- `--display`: 即時顯示追蹤結果

---

## 📊 MOT17 評估

### 1. 下載數據集

```bash
# 使用腳本下載
uv run python scripts/download_mot17.py

# 或使用 make
make download-mot17
```

### 2. 運行評估

```bash
# 評估所有序列
uv run python -m src.main --mode mot17

# 評估特定序列
uv run python -m src.main --mode mot17 \
    --sequences MOT17-02 MOT17-04 MOT17-05
```

### 3. 查看結果

評估結果會保存在 `data/output/` 目錄：
- `metrics.txt` - 評估指標
- `{sequence_name}.txt` - 追蹤結果（MOT格式）

---

## ⚙️ 配置系統

### 修改配置文件

編輯 `configs/config.yaml`:

```yaml
# 檢測器配置
detector:
  model_name: "yolov8n.pt"  # yolov8n/s/m/l/x
  conf_threshold: 0.25      # 降低可檢測更多物體
  device: "cuda"            # 使用 GPU

# 追蹤器配置
tracker:
  type: "bytetrack"
  max_age: 30               # 追蹤消失幀數
  min_hits: 3               # 確認追蹤的最小命中數
  
  bytetrack:
    track_thresh: 0.5       # 高分檢測閾值
    match_thresh: 0.8       # 匹配閾值
```

### 切換 YOLO 模型

```yaml
detector:
  model_name: "yolov8s.pt"  # 更快速度
  # 或
  model_name: "yolov8l.pt"  # 更高精度
```

---

## 🧪 測試

### 運行所有測試

```bash
# 使用 UV
uv run pytest

# 或使用 make
make test
```

### 查看測試覆蓋率

```bash
# 生成 HTML 報告
uv run pytest --cov=src --cov-report=html

# 查看報告
open htmlcov/index.html  # Mac
xdg-open htmlcov/index.html  # Linux
```

### 運行特定測試

```bash
# 測試檢測器
uv run pytest tests/unit/test_detector.py -v

# 測試追蹤器
uv run pytest tests/unit/test_tracker.py -v
```

---

## 🔧 開發

### 添加新依賴

**使用 UV:**
```bash
# 運行時依賴
uv add numpy pandas

# 開發依賴
uv add --dev pytest black
```

**使用 pip:**
```bash
pip install numpy pandas
# 然後更新 requirements.txt
pip freeze > requirements.txt
```

### 代碼格式化

```bash
# 使用 black 格式化
uv run black src/ tests/

# 或使用 make
make format
```

### 代碼檢查

```bash
# Flake8
uv run flake8 src/

# Pylint
uv run pylint src/

# 或使用 make
make lint
```

---

## 🔄 切換追蹤算法

### 當前支援的追蹤器

- ✅ ByteTrack（已實現）
- 🔜 DeepSORT（架構已準備）
- 🔜 SORT（架構已準備）

### 添加自定義追蹤器

1. **創建追蹤器類別**

```python
# src/tracker/my_tracker.py
from .base_tracker import BaseTracker

class MyTracker(BaseTracker):
    def update(self, detections):
        # 實現追蹤邏輯
        pass
```

2. **註冊追蹤器**

```python
# 在 main.py 或初始化時
from src.tracker.tracker_factory import TrackerFactory
from src.tracker.my_tracker import MyTracker

TrackerFactory.register_tracker("mytracker", MyTracker)
```

3. **使用追蹤器**

修改 `configs/config.yaml`:
```yaml
tracker:
  type: "mytracker"
```

---

## 📈 性能優化

### 使用 GPU 加速

```yaml
detector:
  device: "cuda"  # 使用 GPU
```

### 選擇合適的模型

| 模型 | 速度 | 精度 | 適用場景 |
|------|------|------|----------|
| yolov8n | ⚡⚡⚡ | ⭐⭐ | 實時應用 |
| yolov8s | ⚡⚡ | ⭐⭐⭐ | 平衡 |
| yolov8m | ⚡ | ⭐⭐⭐⭐ | 高精度 |
| yolov8l | 🐢 | ⭐⭐⭐⭐⭐ | 離線處理 |

### 調整檢測閾值

```yaml
detector:
  conf_threshold: 0.5  # 提高閾值減少誤檢
```

---

## 🐛 常見問題

### Q: CUDA 不可用？
A: 系統會自動切換到 CPU。安裝支援 CUDA 的 PyTorch：
```bash
uv add torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

### Q: 視頻處理很慢？
A: 
1. 使用更小的 YOLO 模型（yolov8n）
2. 啟用 GPU（device: "cuda"）
3. 降低視頻分辨率

### Q: MOT17 下載失敗？
A: 手動從 https://motchallenge.net/ 下載並解壓到 `data/mot17/`

### Q: 測試失敗？
A: 確保已安裝測試依賴：
```bash
uv sync --extra test
```

---

## 📦 使用 Makefile

```bash
make help          # 顯示所有命令
make install       # 安裝依賴
make demo          # 運行演示
make test          # 運行測試
make test-cov      # 測試覆蓋率
make format        # 格式化代碼
make lint          # 代碼檢查
make clean         # 清理臨時文件
```

---

## 🌟 最佳實踐

1. **開發新功能前先寫測試**（TDD）
2. **提交前運行測試和代碼檢查**
3. **使用有意義的提交信息**
4. **保持配置文件簡潔**
5. **定期更新依賴**

---

## 📚 更多資源

- [完整文檔](README.md)
- [UV 使用指南](README_UV.md)
- [快速開始](QUICKSTART.md)
- [源代碼](src/)
- [測試範例](tests/)

---

**祝你使用愉快！** 🚀

如有問題，請查看文檔或提 Issue。
