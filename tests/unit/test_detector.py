"""
YOLO檢測器單元測試
"""
import pytest
import numpy as np
import cv2
from unittest.mock import Mock, patch, MagicMock

from src.detector.yolo_detector import YOLODetector, Detection


class TestDetection:
    """測試 Detection 類別"""

    def test_detection_initialization(self):
        """測試檢測物件初始化"""
        bbox = (100, 200, 300, 400)
        det = Detection(
            bbox=bbox,
            confidence=0.95,
            class_id=0,
            class_name="person"
        )

        assert det.bbox == bbox
        assert det.confidence == 0.95
        assert det.class_id == 0
        assert det.class_name == "person"

    def test_detection_properties(self):
        """測試檢測物件屬性"""
        det = Detection(
            bbox=(100, 200, 300, 400),
            confidence=0.95,
            class_id=0,
            class_name="person"
        )

        assert det.x1 == 100
        assert det.y1 == 200
        assert det.x2 == 300
        assert det.y2 == 400
        assert det.width == 200
        assert det.height == 200
        assert det.center == (200, 300)

    def test_detection_to_tlwh(self):
        """測試轉換為tlwh格式"""
        det = Detection(
            bbox=(100, 200, 300, 400),
            confidence=0.95,
            class_id=0,
            class_name="person"
        )

        tlwh = det.to_tlwh()
        assert tlwh == (100, 200, 200, 200)

    def test_detection_to_xyxy(self):
        """測試轉換為xyxy格式"""
        det = Detection(
            bbox=(100, 200, 300, 400),
            confidence=0.95,
            class_id=0,
            class_name="person"
        )

        xyxy = det.to_xyxy()
        assert xyxy == (100, 200, 300, 400)


class TestYOLODetector:
    """測試 YOLODetector 類別"""

    @pytest.fixture
    def mock_yolo_model(self):
        """模擬YOLO模型"""
        with patch('src.detector.yolo_detector.YOLO') as mock:
            model = MagicMock()
            mock.return_value = model
            yield model

    @pytest.fixture
    def detector(self, mock_yolo_model):
        """創建檢測器實例"""
        return YOLODetector(
            model_path="yolov8n.pt",
            conf_threshold=0.25,
            device="cpu"
        )

    def test_detector_initialization(self, detector):
        """測試檢測器初始化"""
        assert detector.model_path == "yolov8n.pt"
        assert detector.conf_threshold == 0.25
        assert detector.device == "cpu"

    def test_detect_empty_image(self, detector, mock_yolo_model):
        """測試空圖像檢測"""
        # 創建空圖像
        image = np.zeros((640, 640, 3), dtype=np.uint8)

        # 模擬空檢測結果
        mock_result = MagicMock()
        mock_result.boxes = MagicMock()
        mock_result.boxes.__len__ = Mock(return_value=0)
        mock_yolo_model.predict.return_value = [mock_result]

        detections = detector.detect(image)

        assert len(detections) == 0
        mock_yolo_model.predict.assert_called_once()

    def test_detect_with_objects(self, detector, mock_yolo_model):
        """測試有物體的圖像檢測"""
        image = np.zeros((640, 640, 3), dtype=np.uint8)

        # 模擬檢測結果
        mock_boxes = MagicMock()
        mock_boxes.__len__ = Mock(return_value=2)
        mock_boxes.xyxy = [
            MagicMock(cpu=lambda: MagicMock(numpy=lambda: np.array([100, 200, 300, 400]))),
            MagicMock(cpu=lambda: MagicMock(numpy=lambda: np.array([150, 250, 350, 450])))
        ]
        mock_boxes.conf = [
            MagicMock(cpu=lambda: MagicMock(numpy=lambda: 0.95)),
            MagicMock(cpu=lambda: MagicMock(numpy=lambda: 0.85))
        ]
        mock_boxes.cls = [
            MagicMock(cpu=lambda: MagicMock(numpy=lambda: 0)),
            MagicMock(cpu=lambda: MagicMock(numpy=lambda: 0))
        ]

        mock_result = MagicMock()
        mock_result.boxes = mock_boxes
        mock_result.names = {0: "person"}
        mock_yolo_model.predict.return_value = [mock_result]

        detections = detector.detect(image)

        assert len(detections) == 2
        assert detections[0].confidence == 0.95
        assert detections[0].class_name == "person"

    def test_detect_with_custom_threshold(self, detector, mock_yolo_model):
        """測試自定義閾值檢測"""
        image = np.zeros((640, 640, 3), dtype=np.uint8)

        mock_result = MagicMock()
        mock_result.boxes = MagicMock()
        mock_result.boxes.__len__ = Mock(return_value=0)
        mock_yolo_model.predict.return_value = [mock_result]

        detector.detect(image, conf_threshold=0.5)

        # 驗證使用了自定義閾值
        call_args = mock_yolo_model.predict.call_args
        assert call_args[1]['conf'] == 0.5

    def test_visualize(self, detector):
        """測試可視化功能"""
        image = np.zeros((640, 640, 3), dtype=np.uint8)

        detections = [
            Detection(
                bbox=(100, 200, 300, 400),
                confidence=0.95,
                class_id=0,
                class_name="person"
            )
        ]

        vis_image = detector.visualize(image, detections)

        assert vis_image.shape == image.shape
        # 檢查圖像是否被修改（繪製了內容）
        assert not np.array_equal(image, vis_image)

    def test_get_model_info(self, detector):
        """測試獲取模型信息"""
        info = detector.get_model_info()

        assert info['model_path'] == "yolov8n.pt"
        assert info['device'] == "cpu"
        assert info['conf_threshold'] == 0.25
        assert 'iou_threshold' in info
        assert 'max_det' in info
