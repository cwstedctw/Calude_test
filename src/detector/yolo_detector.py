"""
YOLO 物體檢測器模組
使用 Ultralytics YOLO v8 進行物體檢測
"""
import cv2
import numpy as np
from typing import List, Tuple, Optional
from pathlib import Path
import torch
from ultralytics import YOLO

from ..utils.logger import get_logger

logger = get_logger(__name__)


class Detection:
    """檢測結果類別"""

    def __init__(
        self,
        bbox: Tuple[float, float, float, float],
        confidence: float,
        class_id: int,
        class_name: str
    ):
        """
        初始化檢測結果

        參數:
            bbox: 邊界框 (x1, y1, x2, y2)
            confidence: 信心度
            class_id: 類別ID
            class_name: 類別名稱
        """
        self.bbox = bbox
        self.confidence = confidence
        self.class_id = class_id
        self.class_name = class_name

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

    def __repr__(self) -> str:
        return (f"Detection(class={self.class_name}, "
                f"conf={self.confidence:.2f}, "
                f"bbox={[int(x) for x in self.bbox]})")


class YOLODetector:
    """YOLO v8 檢測器類別"""

    def __init__(
        self,
        model_path: str = "yolov8n.pt",
        conf_threshold: float = 0.25,
        iou_threshold: float = 0.45,
        max_det: int = 300,
        device: str = "cuda",
        classes: Optional[List[int]] = None
    ):
        """
        初始化YOLO檢測器

        參數:
            model_path: 模型路徑或名稱
            conf_threshold: 信心度閾值
            iou_threshold: IoU閾值 (NMS)
            max_det: 最大檢測數量
            device: 計算設備 (cuda/cpu)
            classes: 要檢測的類別列表，None表示檢測所有類別
        """
        self.model_path = model_path
        self.conf_threshold = conf_threshold
        self.iou_threshold = iou_threshold
        self.max_det = max_det
        self.classes = classes

        # 檢查設備可用性
        if device == "cuda" and not torch.cuda.is_available():
            logger.warning("CUDA不可用，切換到CPU")
            device = "cpu"
        self.device = device

        # 加載模型
        self.model = self._load_model()
        logger.info(f"YOLO檢測器初始化完成: {model_path}, 設備: {device}")

    def _load_model(self) -> YOLO:
        """
        加載YOLO模型

        返回:
            YOLO模型實例

        異常:
            FileNotFoundError: 模型文件不存在
        """
        try:
            model = YOLO(self.model_path)
            # 將模型移到指定設備
            model.to(self.device)
            logger.info(f"成功加載模型: {self.model_path}")
            return model
        except Exception as e:
            logger.error(f"加載模型失败: {e}")
            raise

    def detect(
        self,
        image: np.ndarray,
        conf_threshold: Optional[float] = None,
        classes: Optional[List[int]] = None
    ) -> List[Detection]:
        """
        對圖像進行物體檢測

        參數:
            image: 輸入圖像 (BGR格式)
            conf_threshold: 信心度閾值，None使用默認值
            classes: 要檢測的類別，None使用默認值

        返回:
            檢測結果列表
        """
        if conf_threshold is None:
            conf_threshold = self.conf_threshold

        if classes is None:
            classes = self.classes

        # 執行檢測
        results = self.model.predict(
            image,
            conf=conf_threshold,
            iou=self.iou_threshold,
            max_det=self.max_det,
            classes=classes,
            verbose=False,
            device=self.device
        )

        # 解析結果
        detections = []
        if len(results) > 0:
            result = results[0]
            boxes = result.boxes

            for i in range(len(boxes)):
                bbox = boxes.xyxy[i].cpu().numpy()
                conf = float(boxes.conf[i].cpu().numpy())
                cls_id = int(boxes.cls[i].cpu().numpy())
                cls_name = result.names[cls_id]

                detection = Detection(
                    bbox=tuple(bbox),
                    confidence=conf,
                    class_id=cls_id,
                    class_name=cls_name
                )
                detections.append(detection)

        logger.debug(f"檢測到 {len(detections)} 個物體")
        return detections

    def detect_batch(
        self,
        images: List[np.ndarray],
        conf_threshold: Optional[float] = None
    ) -> List[List[Detection]]:
        """
        批量檢測多張圖像

        參數:
            images: 圖像列表
            conf_threshold: 信心度閾值

        返回:
            每張圖像的檢測結果列表
        """
        all_detections = []
        for image in images:
            detections = self.detect(image, conf_threshold)
            all_detections.append(detections)

        return all_detections

    def visualize(
        self,
        image: np.ndarray,
        detections: List[Detection],
        thickness: int = 2,
        font_scale: float = 0.5
    ) -> np.ndarray:
        """
        在圖像上繪製檢測結果

        參數:
            image: 輸入圖像
            detections: 檢測結果列表
            thickness: 線條粗細
            font_scale: 字體大小

        返回:
            繪製後的圖像
        """
        vis_image = image.copy()

        for det in detections:
            # 繪製邊界框
            x1, y1, x2, y2 = [int(x) for x in det.bbox]
            color = (0, 255, 0)  # 綠色
            cv2.rectangle(vis_image, (x1, y1), (x2, y2), color, thickness)

            # 繪製標籤
            label = f"{det.class_name} {det.confidence:.2f}"
            (text_width, text_height), _ = cv2.getTextSize(
                label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness
            )

            cv2.rectangle(
                vis_image,
                (x1, y1 - text_height - 5),
                (x1 + text_width, y1),
                color,
                -1
            )

            cv2.putText(
                vis_image,
                label,
                (x1, y1 - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                font_scale,
                (0, 0, 0),
                thickness
            )

        return vis_image

    def get_model_info(self) -> dict:
        """
        獲取模型信息

        返回:
            模型信息字典
        """
        return {
            "model_path": self.model_path,
            "device": self.device,
            "conf_threshold": self.conf_threshold,
            "iou_threshold": self.iou_threshold,
            "max_det": self.max_det,
            "classes": self.classes
        }
