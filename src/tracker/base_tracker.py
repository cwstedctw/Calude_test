"""
追蹤器基礎類別
定義追蹤器的抽象介面，支援可插拔設計
"""
from abc import ABC, abstractmethod
from typing import List, Tuple, Optional
import numpy as np

from ..detector.yolo_detector import Detection
from ..utils.logger import get_logger

logger = get_logger(__name__)


class Track:
    """追蹤物件類別"""

    def __init__(
        self,
        track_id: int,
        bbox: Tuple[float, float, float, float],
        confidence: float,
        class_id: int,
        class_name: str
    ):
        """
        初始化追蹤物件

        參數:
            track_id: 追蹤ID
            bbox: 邊界框 (x1, y1, x2, y2)
            confidence: 信心度
            class_id: 類別ID
            class_name: 類別名稱
        """
        self.track_id = track_id
        self.bbox = bbox
        self.confidence = confidence
        self.class_id = class_id
        self.class_name = class_name
        self.age = 0  # 追蹤年齡（幀數）
        self.hits = 1  # 命中次數
        self.time_since_update = 0  # 自上次更新以來的幀數

    @property
    def x1(self) -> float:
        """左上角x座標"""
        return self.bbox[0]

    @property
    def y1(self) -> float:
        """左上角y座標"""
        return self.bbox[1]

    @property
    def x2(self) -> float:
        """右下角x座標"""
        return self.bbox[2]

    @property
    def y2(self) -> float:
        """右下角y座標"""
        return self.bbox[3]

    @property
    def width(self) -> float:
        """寬度"""
        return self.x2 - self.x1

    @property
    def height(self) -> float:
        """高度"""
        return self.y2 - self.y1

    @property
    def center(self) -> Tuple[float, float]:
        """中心點座標"""
        return ((self.x1 + self.x2) / 2, (self.y1 + self.y2) / 2)

    def to_tlwh(self) -> Tuple[float, float, float, float]:
        """轉換為 (top, left, width, height) 格式"""
        return (self.x1, self.y1, self.width, self.height)

    def to_xyxy(self) -> Tuple[float, float, float, float]:
        """轉換為 (x1, y1, x2, y2) 格式"""
        return self.bbox

    def update(
        self,
        bbox: Tuple[float, float, float, float],
        confidence: float
    ) -> None:
        """
        更新追蹤物件

        參數:
            bbox: 新的邊界框
            confidence: 新的信心度
        """
        self.bbox = bbox
        self.confidence = confidence
        self.hits += 1
        self.time_since_update = 0

    def mark_missed(self) -> None:
        """標記為未命中"""
        self.time_since_update += 1

    def __repr__(self) -> str:
        return (f"Track(id={self.track_id}, class={self.class_name}, "
                f"conf={self.confidence:.2f}, "
                f"bbox={[int(x) for x in self.bbox]}, "
                f"age={self.age}, hits={self.hits})")


class BaseTracker(ABC):
    """追蹤器抽象基類"""

    def __init__(
        self,
        max_age: int = 30,
        min_hits: int = 3,
        iou_threshold: float = 0.3
    ):
        """
        初始化追蹤器

        參數:
            max_age: 追蹤物件最大消失幀數
            min_hits: 確認追蹤所需的最小命中次數
            iou_threshold: IoU匹配閾值
        """
        self.max_age = max_age
        self.min_hits = min_hits
        self.iou_threshold = iou_threshold
        self.tracks: List[Track] = []
        self.frame_count = 0
        self.next_id = 1

        logger.info(f"{self.__class__.__name__} 初始化完成")

    @abstractmethod
    def update(self, detections: List[Detection]) -> List[Track]:
        """
        更新追蹤器

        參數:
            detections: 當前幀的檢測結果

        返回:
            活躍的追蹤物件列表
        """
        pass

    def _get_next_id(self) -> int:
        """
        獲取下一個追蹤ID

        返回:
            新的追蹤ID
        """
        track_id = self.next_id
        self.next_id += 1
        return track_id

    @staticmethod
    def _iou(bbox1: Tuple[float, float, float, float],
             bbox2: Tuple[float, float, float, float]) -> float:
        """
        計算兩個邊界框的IoU (Intersection over Union)

        參數:
            bbox1: 第一個邊界框 (x1, y1, x2, y2)
            bbox2: 第二個邊界框 (x1, y1, x2, y2)

        返回:
            IoU值
        """
        x1_1, y1_1, x2_1, y2_1 = bbox1
        x1_2, y1_2, x2_2, y2_2 = bbox2

        # 計算交集區域
        x1_i = max(x1_1, x1_2)
        y1_i = max(y1_1, y1_2)
        x2_i = min(x2_1, x2_2)
        y2_i = min(y2_1, y2_2)

        if x2_i < x1_i or y2_i < y1_i:
            return 0.0

        intersection = (x2_i - x1_i) * (y2_i - y1_i)

        # 計算聯集區域
        area1 = (x2_1 - x1_1) * (y2_1 - y1_1)
        area2 = (x2_2 - x1_2) * (y2_2 - y1_2)
        union = area1 + area2 - intersection

        return intersection / union if union > 0 else 0.0

    def _remove_old_tracks(self) -> None:
        """移除過舊的追蹤物件"""
        self.tracks = [
            track for track in self.tracks
            if track.time_since_update < self.max_age
        ]

    def get_confirmed_tracks(self) -> List[Track]:
        """
        獲取已確認的追蹤物件

        返回:
            已確認的追蹤物件列表
        """
        return [
            track for track in self.tracks
            if track.hits >= self.min_hits
        ]

    def get_all_tracks(self) -> List[Track]:
        """
        獲取所有追蹤物件

        返回:
            所有追蹤物件列表
        """
        return self.tracks

    def reset(self) -> None:
        """重置追蹤器"""
        self.tracks = []
        self.frame_count = 0
        self.next_id = 1
        logger.info(f"{self.__class__.__name__} 已重置")

    def get_stats(self) -> dict:
        """
        獲取追蹤器統計信息

        返回:
            統計信息字典
        """
        return {
            "total_tracks": len(self.tracks),
            "confirmed_tracks": len(self.get_confirmed_tracks()),
            "frame_count": self.frame_count,
            "next_id": self.next_id
        }
