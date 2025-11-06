# 快速開始指南

## 5分鐘快速體驗

### 1. 安裝 (1分鐘)

```bash
# 安裝依賴
make install

# 或手動安裝
pip install -r requirements.txt
pip install -e .
```

### 2. 運行演示 (1分鐘)

```bash
# 運行演示腳本，體驗所有模組
make demo

# 或直接運行
python scripts/demo.py
```

### 3. 處理視頻 (3分鐘)

```bash
# 準備一個測試視頻
# 運行追蹤
python -m src.main --mode video --video your_video.mp4 --output result.mp4 --display
```

## 進階使用

### MOT17 評估

```bash
# 1. 下載數據集
make download-mot17

# 2. 運行評估
make run-mot17
```

### 自定義配置

編輯 `configs/config.yaml`:

```yaml
detector:
  model_name: "yolov8s.pt"  # 使用更大的模型
  conf_threshold: 0.5       # 提高信心度閾值

tracker:
  type: "bytetrack"
  bytetrack:
    track_thresh: 0.6       # 調整追蹤閾值
```

### 切換追蹤器

```yaml
tracker:
  type: "bytetrack"  # 更改為其他追蹤器（未來支援）
```

## 開發

### 運行測試

```bash
# 運行所有測試
make test

# 查看測試覆蓋率
make test-cov
```

### 代碼檢查

```bash
# 格式化代碼
make format

# 代碼風格檢查
make lint

# 類型檢查
make type-check
```

## 常用命令

```bash
make help          # 顯示所有可用命令
make install       # 安裝依賴
make demo          # 運行演示
make test          # 運行測試
make clean         # 清理臨時文件
```

## 下一步

- 閱讀完整的 [README.md](README.md)
- 查看 [配置文件](configs/config.yaml)
- 探索 [源代碼](src/)
- 編寫自己的追蹤器

## 需要幫助？

- 查看 [README.md](README.md) 的常見問題
- 檢查 [測試代碼](tests/) 了解使用示例
- 運行演示腳本學習各模組用法
