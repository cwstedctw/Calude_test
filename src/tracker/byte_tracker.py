"""
ByteTrack 追蹤算法實現
一種簡單而有效的多物體追蹤方法
"""
import numpy as np
from typing import List, Tuple
from scipy.optimize import linear_sum_assignment

from .base_tracker import BaseTracker, Track
from ..detector.yolo_detector import Detection
from ..utils.logger import get_logger

logger = get_logger(__name__)


class ByteTrack(BaseTracker):
    """ByteTrack 追蹤器"""

    def __init__(
        self,
        track_thresh: float = 0.5,
        track_buffer: int = 30,
        match_thresh: float = 0.8,
        min_hits: int = 3,
        **kwargs
    ):
        """
        初始化 ByteTrack 追蹤器

        參數:
            track_thresh: 高分檢測閾值
            track_buffer: 追蹤緩衝區大小
            match_thresh: 匹配閾值
            min_hits: 最小命中次數
        """
        super().__init__(max_age=track_buffer, min_hits=min_hits)
        self.track_thresh = track_thresh
        self.match_thresh = match_thresh

        logger.info(
            f"ByteTrack 初始化: track_thresh={track_thresh}, "
            f"match_thresh={match_thresh}, track_buffer={track_buffer}"
        )

    def update(self, detections: List[Detection]) -> List[Track]:
        """
        更新追蹤器

        參數:
            detections: 當前幀的檢測結果

        返回:
            活躍的追蹤物件列表
        """
        self.frame_count += 1

        # 增加所有追蹤物件的年齡
        for track in self.tracks:
            track.age += 1

        # 將檢測分為高分和低分
        high_detections = [d for d in detections if d.confidence >= self.track_thresh]
        low_detections = [d for d in detections if d.confidence < self.track_thresh]

        # 第一步：將高分檢測與追蹤物件匹配
        unmatched_tracks, unmatched_detections = self._match_detections_to_tracks(
            high_detections, self.tracks
        )

        # 第二步：將低分檢測與未匹配的追蹤物件匹配
        if len(low_detections) > 0 and len(unmatched_tracks) > 0:
            remaining_tracks = [self.tracks[i] for i in unmatched_tracks]
            _, unmatched_low_detections = self._match_detections_to_tracks(
                low_detections, remaining_tracks
            )

        # 為未匹配的高分檢測創建新追蹤
        for det_idx in unmatched_detections:
            detection = high_detections[det_idx]
            new_track = Track(
                track_id=self._get_next_id(),
                bbox=detection.bbox,
                confidence=detection.confidence,
                class_id=detection.class_id,
                class_name=detection.class_name
            )
            self.tracks.append(new_track)
            logger.debug(f"創建新追蹤: {new_track}")

        # 移除過舊的追蹤
        self._remove_old_tracks()

        # 返回已確認的追蹤
        confirmed_tracks = self.get_confirmed_tracks()
        logger.debug(f"幀 {self.frame_count}: {len(confirmed_tracks)} 個確認追蹤")

        return confirmed_tracks

    def _match_detections_to_tracks(
        self,
        detections: List[Detection],
        tracks: List[Track]
    ) -> Tuple[List[int], List[int]]:
        """
        使用匈牙利算法匹配檢測和追蹤

        參數:
            detections: 檢測列表
            tracks: 追蹤列表

        返回:
            (未匹配的追蹤索引, 未匹配的檢測索引)
        """
        if len(tracks) == 0:
            return [], list(range(len(detections)))

        if len(detections) == 0:
            return list(range(len(tracks))), []

        # 計算IoU矩陣
        iou_matrix = np.zeros((len(detections), len(tracks)))
        for d, det in enumerate(detections):
            for t, track in enumerate(tracks):
                iou_matrix[d, t] = self._iou(det.bbox, track.bbox)

        # 使用匈牙利算法進行匹配
        # 注意：linear_sum_assignment 最小化成本，所以我們使用 1-IoU
        cost_matrix = 1 - iou_matrix
        matched_indices = linear_sum_assignment(cost_matrix)
        matched_indices = np.array(list(zip(*matched_indices)))

        # 過濾低IoU的匹配
        matches = []
        unmatched_detections = []
        unmatched_tracks = []

        for d, t in matched_indices:
            if iou_matrix[d, t] < self.iou_threshold:
                unmatched_detections.append(d)
                unmatched_tracks.append(t)
            else:
                matches.append((d, t))
                # 更新追蹤
                tracks[t].update(detections[d].bbox, detections[d].confidence)

        # 找出所有未匹配的檢測和追蹤
        matched_det_indices = set([m[0] for m in matches])
        matched_track_indices = set([m[1] for m in matches])

        unmatched_detections.extend(
            [d for d in range(len(detections)) if d not in matched_det_indices]
        )
        unmatched_tracks.extend(
            [t for t in range(len(tracks)) if t not in matched_track_indices]
        )

        # 標記未匹配的追蹤為未命中
        for t in unmatched_tracks:
            tracks[t].mark_missed()

        return unmatched_tracks, unmatched_detections

    def get_tracker_info(self) -> dict:
        """
        獲取追蹤器信息

        返回:
            追蹤器信息字典
        """
        info = self.get_stats()
        info.update({
            "tracker_type": "ByteTrack",
            "track_thresh": self.track_thresh,
            "match_thresh": self.match_thresh,
            "track_buffer": self.max_age
        })
        return info
