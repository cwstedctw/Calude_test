"""
MOT (Multiple Object Tracking) 評估器
使用 motmetrics 計算多物體追蹤性能指標
"""
import motmetrics as mm
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import cv2

from ..tracker.base_tracker import Track
from ..utils.logger import get_logger

logger = get_logger(__name__)


class MOTEvaluator:
    """MOT 評估器類別"""

    def __init__(
        self,
        data_root: str = "data/mot17",
        output_dir: str = "data/output"
    ):
        """
        初始化 MOT 評估器

        參數:
            data_root: MOT17 數據集根目錄
            output_dir: 輸出目錄
        """
        self.data_root = Path(data_root)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # 初始化累加器
        self.accumulator = mm.MOTAccumulator(auto_id=True)

        logger.info(f"MOT評估器初始化完成: {data_root}")

    def load_ground_truth(self, sequence_name: str) -> Dict[int, List[Tuple]]:
        """
        加載真值標註

        參數:
            sequence_name: 序列名稱 (例如: "MOT17-02-DPM")

        返回:
            字典 {frame_id: [(track_id, x, y, w, h), ...]}

        MOT格式說明:
            frame, id, bb_left, bb_top, bb_width, bb_height, conf, class, visibility
        """
        gt_file = self.data_root / sequence_name / "gt" / "gt.txt"

        if not gt_file.exists():
            logger.warning(f"真值文件不存在: {gt_file}")
            return {}

        ground_truth = {}

        with open(gt_file, 'r') as f:
            for line in f:
                parts = line.strip().split(',')
                if len(parts) < 7:
                    continue

                frame_id = int(parts[0])
                track_id = int(parts[1])
                x = float(parts[2])
                y = float(parts[3])
                w = float(parts[4])
                h = float(parts[5])
                conf = float(parts[6]) if len(parts) > 6 else 1.0
                cls = int(parts[7]) if len(parts) > 7 else 1

                # 只考慮行人類別 (class=1) 和有效的邊界框
                if cls == 1 and conf == 1 and w > 0 and h > 0:
                    if frame_id not in ground_truth:
                        ground_truth[frame_id] = []
                    ground_truth[frame_id].append((track_id, x, y, w, h))

        logger.info(f"加載真值標註: {sequence_name}, {len(ground_truth)} 幀")
        return ground_truth

    def update(
        self,
        frame_id: int,
        ground_truth: List[Tuple],
        predictions: List[Track]
    ) -> None:
        """
        更新評估累加器

        參數:
            frame_id: 幀ID
            ground_truth: 真值列表 [(track_id, x, y, w, h), ...]
            predictions: 預測追蹤列表
        """
        # 提取真值ID和邊界框
        gt_ids = []
        gt_boxes = []
        for gt in ground_truth:
            track_id, x, y, w, h = gt
            gt_ids.append(track_id)
            gt_boxes.append([x, y, x + w, y + h])  # 轉換為 xyxy 格式

        # 提取預測ID和邊界框
        pred_ids = []
        pred_boxes = []
        for track in predictions:
            pred_ids.append(track.track_id)
            pred_boxes.append(list(track.bbox))

        # 計算距離矩陣 (使用IoU距離)
        if len(gt_boxes) > 0 and len(pred_boxes) > 0:
            distances = self._compute_iou_distance(gt_boxes, pred_boxes)
        else:
            distances = np.array([])

        # 更新累加器
        self.accumulator.update(
            gt_ids,
            pred_ids,
            distances
        )

    def _compute_iou_distance(
        self,
        gt_boxes: List[List[float]],
        pred_boxes: List[List[float]]
    ) -> np.ndarray:
        """
        計算IoU距離矩陣

        參數:
            gt_boxes: 真值邊界框列表
            pred_boxes: 預測邊界框列表

        返回:
            距離矩陣 (1 - IoU)
        """
        iou_matrix = np.zeros((len(gt_boxes), len(pred_boxes)))

        for i, gt_box in enumerate(gt_boxes):
            for j, pred_box in enumerate(pred_boxes):
                iou = self._iou(gt_box, pred_box)
                iou_matrix[i, j] = iou

        # 返回距離 (1 - IoU)
        return 1 - iou_matrix

    @staticmethod
    def _iou(
        bbox1: List[float],
        bbox2: List[float]
    ) -> float:
        """
        計算兩個邊界框的IoU

        參數:
            bbox1: [x1, y1, x2, y2]
            bbox2: [x1, y1, x2, y2]

        返回:
            IoU值
        """
        x1_1, y1_1, x2_1, y2_1 = bbox1
        x1_2, y1_2, x2_2, y2_2 = bbox2

        x1_i = max(x1_1, x1_2)
        y1_i = max(y1_1, y1_2)
        x2_i = min(x2_1, x2_2)
        y2_i = min(y2_1, y2_2)

        if x2_i < x1_i or y2_i < y1_i:
            return 0.0

        intersection = (x2_i - x1_i) * (y2_i - y1_i)
        area1 = (x2_1 - x1_1) * (y2_1 - y1_1)
        area2 = (x2_2 - x1_2) * (y2_2 - y1_2)
        union = area1 + area2 - intersection

        return intersection / union if union > 0 else 0.0

    def compute_metrics(self) -> Dict[str, float]:
        """
        計算MOT評估指標

        返回:
            評估指標字典
        """
        # 計算指標
        mh = mm.metrics.create()
        summary = mh.compute(
            self.accumulator,
            metrics=[
                'num_frames',
                'mota', 'motp', 'idf1',
                'num_matches', 'num_false_positives', 'num_misses',
                'num_switches', 'num_fragmentations',
                'precision', 'recall'
            ],
            name='Overall'
        )

        # 轉換為字典
        metrics = summary.to_dict('records')[0]

        # 格式化輸出
        formatted_metrics = {
            'MOTA': metrics.get('mota', 0) * 100,  # 轉換為百分比
            'MOTP': metrics.get('motp', 0) * 100,
            'IDF1': metrics.get('idf1', 0) * 100,
            'Precision': metrics.get('precision', 0) * 100,
            'Recall': metrics.get('recall', 0) * 100,
            'Num_Frames': int(metrics.get('num_frames', 0)),
            'Num_Matches': int(metrics.get('num_matches', 0)),
            'False_Positives': int(metrics.get('num_false_positives', 0)),
            'False_Negatives': int(metrics.get('num_misses', 0)),
            'ID_Switches': int(metrics.get('num_switches', 0)),
            'Fragmentations': int(metrics.get('num_fragmentations', 0))
        }

        logger.info("評估指標計算完成")
        return formatted_metrics

    def print_metrics(self, metrics: Dict[str, float]) -> None:
        """
        打印評估指標

        參數:
            metrics: 評估指標字典
        """
        print("\n" + "=" * 60)
        print("MOT 評估結果")
        print("=" * 60)
        print(f"MOTA (多物體追蹤準確度):    {metrics['MOTA']:.2f}%")
        print(f"MOTP (多物體追蹤精確度):    {metrics['MOTP']:.2f}%")
        print(f"IDF1 (ID F1分數):           {metrics['IDF1']:.2f}%")
        print(f"Precision (精確率):         {metrics['Precision']:.2f}%")
        print(f"Recall (召回率):            {metrics['Recall']:.2f}%")
        print("-" * 60)
        print(f"總幀數:                     {metrics['Num_Frames']}")
        print(f"正確匹配:                   {metrics['Num_Matches']}")
        print(f"誤檢 (FP):                  {metrics['False_Positives']}")
        print(f"漏檢 (FN):                  {metrics['False_Negatives']}")
        print(f"ID切換:                     {metrics['ID_Switches']}")
        print(f"碎片化:                     {metrics['Fragmentations']}")
        print("=" * 60 + "\n")

    def save_metrics(
        self,
        metrics: Dict[str, float],
        filename: str = "metrics.txt"
    ) -> None:
        """
        保存評估指標到文件

        參數:
            metrics: 評估指標字典
            filename: 文件名
        """
        output_file = self.output_dir / filename

        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("=" * 60 + "\n")
            f.write("MOT 評估結果\n")
            f.write("=" * 60 + "\n")
            for key, value in metrics.items():
                if isinstance(value, float):
                    f.write(f"{key}: {value:.2f}\n")
                else:
                    f.write(f"{key}: {value}\n")
            f.write("=" * 60 + "\n")

        logger.info(f"評估指標已保存: {output_file}")

    def save_tracking_results(
        self,
        results: Dict[int, List[Track]],
        sequence_name: str
    ) -> None:
        """
        保存追蹤結果為MOT格式

        參數:
            results: 追蹤結果 {frame_id: [Track, ...]}
            sequence_name: 序列名稱
        """
        output_file = self.output_dir / f"{sequence_name}.txt"

        with open(output_file, 'w') as f:
            for frame_id in sorted(results.keys()):
                tracks = results[frame_id]
                for track in tracks:
                    x, y, w, h = track.to_tlwh()
                    # MOT格式: frame, id, bb_left, bb_top, bb_width, bb_height, conf, -1, -1, -1
                    f.write(
                        f"{frame_id},{track.track_id},{x:.2f},{y:.2f},"
                        f"{w:.2f},{h:.2f},{track.confidence:.2f},-1,-1,-1\n"
                    )

        logger.info(f"追蹤結果已保存: {output_file}")

    def reset(self) -> None:
        """重置評估器"""
        self.accumulator = mm.MOTAccumulator(auto_id=True)
        logger.info("評估器已重置")
