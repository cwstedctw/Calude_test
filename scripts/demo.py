"""
快速演示腳本
展示如何使用各個模組
"""
import sys
from pathlib import Path

# 添加src到路徑
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

import cv2
import numpy as np
from detector.yolo_detector import YOLODetector, Detection
from tracker.byte_tracker import ByteTrack
from tracker.tracker_factory import TrackerFactory
from utils.config_loader import ConfigLoader
from utils.visualizer import Visualizer
from utils.logger import setup_logger


def demo_detector():
    """演示檢測器使用"""
    print("\n" + "=" * 60)
    print("檢測器演示")
    print("=" * 60)

    # 創建檢測器
    detector = YOLODetector(
        model_path="yolov8n.pt",
        conf_threshold=0.25,
        device="cpu"
    )

    # 創建測試圖像
    image = np.zeros((640, 640, 3), dtype=np.uint8)

    # 進行檢測
    detections = detector.detect(image)

    print(f"檢測到 {len(detections)} 個物體")

    # 顯示模型信息
    info = detector.get_model_info()
    print(f"模型信息: {info}")


def demo_tracker():
    """演示追蹤器使用"""
    print("\n" + "=" * 60)
    print("追蹤器演示")
    print("=" * 60)

    # 使用工廠創建追蹤器
    config = {
        "max_age": 30,
        "min_hits": 3,
        "bytetrack": {
            "track_thresh": 0.5,
            "match_thresh": 0.8
        }
    }

    tracker = TrackerFactory.create_tracker("bytetrack", config)

    # 模擬檢測
    detections = [
        Detection((100, 100, 200, 200), 0.9, 0, "person"),
        Detection((300, 300, 400, 400), 0.85, 0, "person")
    ]

    # 更新追蹤
    tracks = tracker.update(detections)

    print(f"追蹤了 {len(tracker.tracks)} 個物體")
    print(f"確認追蹤: {len(tracks)} 個")

    # 顯示追蹤器信息
    if hasattr(tracker, 'get_tracker_info'):
        info = tracker.get_tracker_info()
        print(f"追蹤器信息: {info}")


def demo_config():
    """演示配置加載"""
    print("\n" + "=" * 60)
    print("配置加載演示")
    print("=" * 60)

    # 加載配置
    config = ConfigLoader("configs/config.yaml")

    # 獲取各模組配置
    detector_config = config.get_detector_config()
    tracker_config = config.get_tracker_config()
    eval_config = config.get_evaluation_config()

    print(f"檢測器配置: {detector_config}")
    print(f"追蹤器配置: {tracker_config}")
    print(f"評估配置: {eval_config}")


def demo_visualizer():
    """演示視覺化器使用"""
    print("\n" + "=" * 60)
    print("視覺化器演示")
    print("=" * 60)

    from tracker.base_tracker import Track

    # 創建視覺化器
    visualizer = Visualizer()

    # 創建測試圖像
    image = np.zeros((480, 640, 3), dtype=np.uint8)

    # 創建測試追蹤
    tracks = [
        Track(1, (100, 100, 200, 200), 0.9, 0, "person"),
        Track(2, (300, 300, 400, 400), 0.85, 0, "person")
    ]

    # 繪製追蹤
    vis_image = visualizer.draw_tracks(image, tracks)
    vis_image = visualizer.draw_frame_number(vis_image, 1)
    vis_image = visualizer.draw_detection_count(vis_image, len(tracks))

    print("視覺化完成")
    print(f"圖像大小: {vis_image.shape}")


def demo_logger():
    """演示日誌系統"""
    print("\n" + "=" * 60)
    print("日誌系統演示")
    print("=" * 60)

    # 設置日誌
    logger = setup_logger(
        name="demo",
        log_file="logs/demo.log",
        level="INFO",
        console=True
    )

    # 記錄不同級別的日誌
    logger.debug("這是調試信息")
    logger.info("這是一般信息")
    logger.warning("這是警告信息")
    logger.error("這是錯誤信息")

    print("\n日誌已記錄到 logs/demo.log")


def demo_factory_pattern():
    """演示工廠模式"""
    print("\n" + "=" * 60)
    print("工廠模式演示")
    print("=" * 60)

    # 獲取可用追蹤器
    available = TrackerFactory.get_available_trackers()
    print(f"可用追蹤器: {available}")

    # 檢查特定追蹤器
    is_available = TrackerFactory.is_tracker_available("bytetrack")
    print(f"ByteTrack 可用: {is_available}")

    # 創建追蹤器
    config = {
        "max_age": 30,
        "min_hits": 3,
        "bytetrack": {}
    }

    for tracker_type in available:
        tracker = TrackerFactory.create_tracker(tracker_type, config)
        print(f"創建了 {tracker_type} 追蹤器: {tracker.__class__.__name__}")


def main():
    """主函數"""
    print("\n" + "=" * 60)
    print("YOLO 物體檢測與追蹤系統 - 演示")
    print("=" * 60)

    demos = [
        ("配置加載", demo_config),
        ("日誌系統", demo_logger),
        ("檢測器", demo_detector),
        ("追蹤器", demo_tracker),
        ("視覺化器", demo_visualizer),
        ("工廠模式", demo_factory_pattern)
    ]

    for name, demo_func in demos:
        try:
            demo_func()
        except Exception as e:
            print(f"\n{name} 演示出錯: {e}")

    print("\n" + "=" * 60)
    print("所有演示完成!")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
