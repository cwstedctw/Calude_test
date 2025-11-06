"""
追蹤器單元測試
"""
import pytest
import numpy as np

from src.tracker.base_tracker import Track, BaseTracker
from src.tracker.byte_tracker import ByteTrack
from src.tracker.tracker_factory import TrackerFactory
from src.detector.yolo_detector import Detection


class TestTrack:
    """測試 Track 類別"""

    def test_track_initialization(self):
        """測試追蹤物件初始化"""
        track = Track(
            track_id=1,
            bbox=(100, 200, 300, 400),
            confidence=0.95,
            class_id=0,
            class_name="person"
        )

        assert track.track_id == 1
        assert track.bbox == (100, 200, 300, 400)
        assert track.confidence == 0.95
        assert track.class_id == 0
        assert track.class_name == "person"
        assert track.age == 0
        assert track.hits == 1
        assert track.time_since_update == 0

    def test_track_properties(self):
        """測試追蹤物件屬性"""
        track = Track(
            track_id=1,
            bbox=(100, 200, 300, 400),
            confidence=0.95,
            class_id=0,
            class_name="person"
        )

        assert track.x1 == 100
        assert track.y1 == 200
        assert track.x2 == 300
        assert track.y2 == 400
        assert track.width == 200
        assert track.height == 200
        assert track.center == (200, 300)

    def test_track_update(self):
        """測試追蹤物件更新"""
        track = Track(
            track_id=1,
            bbox=(100, 200, 300, 400),
            confidence=0.95,
            class_id=0,
            class_name="person"
        )

        initial_hits = track.hits
        track.update((110, 210, 310, 410), 0.96)

        assert track.bbox == (110, 210, 310, 410)
        assert track.confidence == 0.96
        assert track.hits == initial_hits + 1
        assert track.time_since_update == 0

    def test_track_mark_missed(self):
        """測試標記未命中"""
        track = Track(
            track_id=1,
            bbox=(100, 200, 300, 400),
            confidence=0.95,
            class_id=0,
            class_name="person"
        )

        track.mark_missed()
        assert track.time_since_update == 1

        track.mark_missed()
        assert track.time_since_update == 2

    def test_track_to_tlwh(self):
        """測試轉換為tlwh格式"""
        track = Track(
            track_id=1,
            bbox=(100, 200, 300, 400),
            confidence=0.95,
            class_id=0,
            class_name="person"
        )

        tlwh = track.to_tlwh()
        assert tlwh == (100, 200, 200, 200)


class TestBaseTracker:
    """測試 BaseTracker 基類"""

    @pytest.fixture
    def tracker(self):
        """創建ByteTrack追蹤器實例（BaseTracker的具體實現）"""
        return ByteTrack(max_age=30, min_hits=3)

    def test_iou_calculation(self):
        """測試IoU計算"""
        bbox1 = (100, 100, 200, 200)
        bbox2 = (150, 150, 250, 250)

        iou = BaseTracker._iou(bbox1, bbox2)

        # 計算預期IoU
        # 交集: (150,150) to (200,200) = 50x50 = 2500
        # 聯集: 100x100 + 100x100 - 2500 = 17500
        expected_iou = 2500 / 17500
        assert abs(iou - expected_iou) < 0.001

    def test_iou_no_overlap(self):
        """測試無重疊的IoU"""
        bbox1 = (0, 0, 100, 100)
        bbox2 = (200, 200, 300, 300)

        iou = BaseTracker._iou(bbox1, bbox2)
        assert iou == 0.0

    def test_iou_full_overlap(self):
        """測試完全重疊的IoU"""
        bbox1 = (100, 100, 200, 200)
        bbox2 = (100, 100, 200, 200)

        iou = BaseTracker._iou(bbox1, bbox2)
        assert iou == 1.0

    def test_get_confirmed_tracks(self, tracker):
        """測試獲取已確認追蹤"""
        # 創建一些測試檢測
        detections = [
            Detection((100, 100, 200, 200), 0.9, 0, "person"),
            Detection((150, 150, 250, 250), 0.85, 0, "person")
        ]

        # 更新多次以確保hits >= min_hits
        for _ in range(5):
            tracker.update(detections)

        confirmed = tracker.get_confirmed_tracks()
        assert len(confirmed) > 0
        for track in confirmed:
            assert track.hits >= tracker.min_hits

    def test_reset_tracker(self, tracker):
        """測試重置追蹤器"""
        # 添加一些追蹤
        detections = [Detection((100, 100, 200, 200), 0.9, 0, "person")]
        tracker.update(detections)

        assert len(tracker.tracks) > 0
        assert tracker.frame_count > 0

        # 重置
        tracker.reset()

        assert len(tracker.tracks) == 0
        assert tracker.frame_count == 0
        assert tracker.next_id == 1

    def test_get_stats(self, tracker):
        """測試獲取統計信息"""
        stats = tracker.get_stats()

        assert 'total_tracks' in stats
        assert 'confirmed_tracks' in stats
        assert 'frame_count' in stats
        assert 'next_id' in stats


class TestByteTrack:
    """測試 ByteTrack 追蹤器"""

    @pytest.fixture
    def tracker(self):
        """創建ByteTrack追蹤器實例"""
        return ByteTrack(
            track_thresh=0.5,
            track_buffer=30,
            match_thresh=0.8,
            min_hits=3
        )

    def test_bytetrack_initialization(self, tracker):
        """測試ByteTrack初始化"""
        assert tracker.track_thresh == 0.5
        assert tracker.match_thresh == 0.8
        assert tracker.max_age == 30
        assert tracker.min_hits == 3

    def test_update_empty_detections(self, tracker):
        """測試空檢測更新"""
        detections = []
        tracks = tracker.update(detections)

        assert len(tracks) == 0
        assert tracker.frame_count == 1

    def test_update_with_detections(self, tracker):
        """測試有檢測的更新"""
        detections = [
            Detection((100, 100, 200, 200), 0.9, 0, "person"),
            Detection((300, 300, 400, 400), 0.85, 0, "person")
        ]

        # 第一幀
        tracks = tracker.update(detections)
        assert tracker.frame_count == 1

        # 因為min_hits=3，第一幀不會返回確認的追蹤
        # 但內部應該有追蹤
        assert len(tracker.tracks) > 0

    def test_track_continuity(self, tracker):
        """測試追蹤連續性"""
        # 第一幀
        detections1 = [Detection((100, 100, 200, 200), 0.9, 0, "person")]
        tracker.update(detections1)

        # 第二幀（相似位置）
        detections2 = [Detection((105, 105, 205, 205), 0.9, 0, "person")]
        tracker.update(detections2)

        # 第三幀
        detections3 = [Detection((110, 110, 210, 210), 0.9, 0, "person")]
        tracks = tracker.update(detections3)

        # 應該至少有一個確認的追蹤
        assert len(tracks) >= 1
        # ID應該保持一致
        assert tracks[0].track_id == 1

    def test_new_object_detection(self, tracker):
        """測試新物體檢測"""
        # 第一幀
        detections1 = [Detection((100, 100, 200, 200), 0.9, 0, "person")]
        for _ in range(3):
            tracker.update(detections1)

        initial_next_id = tracker.next_id

        # 新物體出現
        detections2 = [
            Detection((100, 100, 200, 200), 0.9, 0, "person"),
            Detection((400, 400, 500, 500), 0.9, 0, "person")  # 新物體
        ]
        tracks = tracker.update(detections2)

        # next_id應該增加
        assert tracker.next_id > initial_next_id

    def test_get_tracker_info(self, tracker):
        """測試獲取追蹤器信息"""
        info = tracker.get_tracker_info()

        assert info['tracker_type'] == "ByteTrack"
        assert info['track_thresh'] == 0.5
        assert info['match_thresh'] == 0.8
        assert info['track_buffer'] == 30


class TestTrackerFactory:
    """測試 TrackerFactory 工廠類"""

    def test_create_bytetrack(self):
        """測試創建ByteTrack追蹤器"""
        config = {
            "max_age": 30,
            "min_hits": 3,
            "bytetrack": {
                "track_thresh": 0.5,
                "match_thresh": 0.8
            }
        }

        tracker = TrackerFactory.create_tracker("bytetrack", config)

        assert isinstance(tracker, ByteTrack)
        assert tracker.max_age == 30
        assert tracker.min_hits == 3

    def test_create_invalid_tracker(self):
        """測試創建無效追蹤器"""
        config = {}

        with pytest.raises(ValueError):
            TrackerFactory.create_tracker("invalid_tracker", config)

    def test_get_available_trackers(self):
        """測試獲取可用追蹤器列表"""
        trackers = TrackerFactory.get_available_trackers()

        assert isinstance(trackers, list)
        assert "bytetrack" in trackers

    def test_is_tracker_available(self):
        """測試檢查追蹤器可用性"""
        assert TrackerFactory.is_tracker_available("bytetrack")
        assert not TrackerFactory.is_tracker_available("invalid_tracker")
