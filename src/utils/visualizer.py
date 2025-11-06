"""
視覺化工具模組
提供追蹤結果的可視化功能
"""
import cv2
import numpy as np
from typing import List, Tuple, Optional
import colorsys

from ..tracker.base_tracker import Track
from ..utils.logger import get_logger

logger = get_logger(__name__)


class Visualizer:
    """追蹤結果視覺化類別"""

    def __init__(
        self,
        line_thickness: int = 2,
        text_thickness: int = 1,
        text_scale: float = 0.5
    ):
        """
        初始化視覺化器

        參數:
            line_thickness: 邊界框線條粗細
            text_thickness: 文字粗細
            text_scale: 文字大小
        """
        self.line_thickness = line_thickness
        self.text_thickness = text_thickness
        self.text_scale = text_scale

        # 顏色緩存
        self.color_map = {}

        logger.info("視覺化器初始化完成")

    def _get_color(self, track_id: int) -> Tuple[int, int, int]:
        """
        為每個追蹤ID生成唯一顏色

        參數:
            track_id: 追蹤ID

        返回:
            BGR顏色元組
        """
        if track_id not in self.color_map:
            # 使用HSV色彩空間生成顏色
            hue = (track_id * 0.618033988749895) % 1.0
            saturation = 0.8
            value = 0.9

            rgb = colorsys.hsv_to_rgb(hue, saturation, value)
            bgr = tuple(int(c * 255) for c in reversed(rgb))
            self.color_map[track_id] = bgr

        return self.color_map[track_id]

    def draw_tracks(
        self,
        image: np.ndarray,
        tracks: List[Track],
        show_id: bool = True,
        show_class: bool = True,
        show_conf: bool = True
    ) -> np.ndarray:
        """
        在圖像上繪製追蹤結果

        參數:
            image: 輸入圖像
            tracks: 追蹤列表
            show_id: 是否顯示追蹤ID
            show_class: 是否顯示類別
            show_conf: 是否顯示信心度

        返回:
            繪製後的圖像
        """
        vis_image = image.copy()

        for track in tracks:
            # 獲取顏色
            color = self._get_color(track.track_id)

            # 繪製邊界框
            x1, y1, x2, y2 = [int(v) for v in track.bbox]
            cv2.rectangle(
                vis_image,
                (x1, y1),
                (x2, y2),
                color,
                self.line_thickness
            )

            # 構建標籤
            label_parts = []
            if show_id:
                label_parts.append(f"ID:{track.track_id}")
            if show_class:
                label_parts.append(track.class_name)
            if show_conf:
                label_parts.append(f"{track.confidence:.2f}")

            label = " ".join(label_parts)

            # 繪製標籤背景
            (text_width, text_height), baseline = cv2.getTextSize(
                label,
                cv2.FONT_HERSHEY_SIMPLEX,
                self.text_scale,
                self.text_thickness
            )

            cv2.rectangle(
                vis_image,
                (x1, y1 - text_height - baseline - 5),
                (x1 + text_width + 5, y1),
                color,
                -1
            )

            # 繪製文字
            cv2.putText(
                vis_image,
                label,
                (x1 + 2, y1 - baseline - 2),
                cv2.FONT_HERSHEY_SIMPLEX,
                self.text_scale,
                (255, 255, 255),
                self.text_thickness,
                cv2.LINE_AA
            )

        return vis_image

    def draw_detection_count(
        self,
        image: np.ndarray,
        count: int,
        position: Tuple[int, int] = (10, 30)
    ) -> np.ndarray:
        """
        在圖像上繪製檢測數量

        參數:
            image: 輸入圖像
            count: 檢測數量
            position: 文字位置

        返回:
            繪製後的圖像
        """
        vis_image = image.copy()
        text = f"Tracks: {count}"

        cv2.putText(
            vis_image,
            text,
            position,
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2,
            cv2.LINE_AA
        )

        return vis_image

    def draw_frame_number(
        self,
        image: np.ndarray,
        frame_number: int,
        position: Optional[Tuple[int, int]] = None
    ) -> np.ndarray:
        """
        在圖像上繪製幀數

        參數:
            image: 輸入圖像
            frame_number: 幀數
            position: 文字位置，默認右上角

        返回:
            繪製後的圖像
        """
        vis_image = image.copy()
        text = f"Frame: {frame_number}"

        if position is None:
            h, w = image.shape[:2]
            position = (w - 150, 30)

        cv2.putText(
            vis_image,
            text,
            position,
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2,
            cv2.LINE_AA
        )

        return vis_image

    def create_video_writer(
        self,
        output_path: str,
        fps: int,
        frame_size: Tuple[int, int],
        fourcc: str = 'mp4v'
    ) -> cv2.VideoWriter:
        """
        創建視頻寫入器

        參數:
            output_path: 輸出路徑
            fps: 幀率
            frame_size: 幀大小 (width, height)
            fourcc: 編碼器

        返回:
            VideoWriter對象
        """
        fourcc_code = cv2.VideoWriter_fourcc(*fourcc)
        writer = cv2.VideoWriter(
            output_path,
            fourcc_code,
            fps,
            frame_size
        )

        if not writer.isOpened():
            raise RuntimeError(f"無法創建視頻寫入器: {output_path}")

        logger.info(f"創建視頻寫入器: {output_path}, FPS={fps}, 大小={frame_size}")
        return writer

    @staticmethod
    def resize_image(
        image: np.ndarray,
        max_width: int = 1920,
        max_height: int = 1080
    ) -> np.ndarray:
        """
        調整圖像大小（保持長寬比）

        參數:
            image: 輸入圖像
            max_width: 最大寬度
            max_height: 最大高度

        返回:
            調整後的圖像
        """
        h, w = image.shape[:2]

        if w <= max_width and h <= max_height:
            return image

        scale = min(max_width / w, max_height / h)
        new_w = int(w * scale)
        new_h = int(h * scale)

        resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
        return resized
