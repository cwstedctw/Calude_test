"""
追蹤器工廠
提供統一的接口創建不同類型的追蹤器
"""
from typing import Dict, Any, Type
from .base_tracker import BaseTracker
from .byte_tracker import ByteTrack
from ..utils.logger import get_logger

logger = get_logger(__name__)


class TrackerFactory:
    """追蹤器工廠類別"""

    # 註冊的追蹤器類型
    _trackers: Dict[str, Type[BaseTracker]] = {
        "bytetrack": ByteTrack,
        # 未來可以添加更多追蹤器
        # "deepsort": DeepSORT,
        # "sort": SORT,
    }

    @classmethod
    def create_tracker(
        cls,
        tracker_type: str,
        config: Dict[str, Any]
    ) -> BaseTracker:
        """
        創建追蹤器實例

        參數:
            tracker_type: 追蹤器類型 (bytetrack, deepsort, sort等)
            config: 追蹤器配置

        返回:
            追蹤器實例

        異常:
            ValueError: 不支援的追蹤器類型
        """
        tracker_type = tracker_type.lower()

        if tracker_type not in cls._trackers:
            available = ", ".join(cls._trackers.keys())
            raise ValueError(
                f"不支援的追蹤器類型: {tracker_type}. "
                f"可用類型: {available}"
            )

        tracker_class = cls._trackers[tracker_type]

        # 獲取特定追蹤器的配置
        tracker_config = config.get(tracker_type, {})

        # 合併通用配置
        general_config = {
            "max_age": config.get("max_age", 30),
            "min_hits": config.get("min_hits", 3),
            "iou_threshold": config.get("iou_threshold", 0.3)
        }

        # 合併所有配置
        all_config = {**general_config, **tracker_config}

        logger.info(f"創建追蹤器: {tracker_type}, 配置: {all_config}")

        return tracker_class(**all_config)

    @classmethod
    def register_tracker(
        cls,
        name: str,
        tracker_class: Type[BaseTracker]
    ) -> None:
        """
        註冊新的追蹤器類型

        參數:
            name: 追蹤器名稱
            tracker_class: 追蹤器類別

        用法示例:
            TrackerFactory.register_tracker("custom", CustomTracker)
        """
        if not issubclass(tracker_class, BaseTracker):
            raise TypeError(
                f"{tracker_class.__name__} 必須繼承自 BaseTracker"
            )

        cls._trackers[name.lower()] = tracker_class
        logger.info(f"註冊新追蹤器: {name}")

    @classmethod
    def get_available_trackers(cls) -> list:
        """
        獲取所有可用的追蹤器類型

        返回:
            追蹤器類型列表
        """
        return list(cls._trackers.keys())

    @classmethod
    def is_tracker_available(cls, tracker_type: str) -> bool:
        """
        檢查追蹤器類型是否可用

        參數:
            tracker_type: 追蹤器類型

        返回:
            是否可用
        """
        return tracker_type.lower() in cls._trackers
