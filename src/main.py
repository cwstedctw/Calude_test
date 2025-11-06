"""
YOLO物體檢測與追蹤系統主程序
整合檢測器、追蹤器和評估器，提供完整的MOT評估流程
"""
import argparse
import cv2
from pathlib import Path
from typing import Dict, List
from tqdm import tqdm

from detector.yolo_detector import YOLODetector
from tracker.tracker_factory import TrackerFactory
from evaluator.mot_evaluator import MOTEvaluator
from utils.config_loader import ConfigLoader
from utils.logger import setup_logger, get_logger
from utils.visualizer import Visualizer


class MOTTracker:
    """多物體追蹤系統"""

    def __init__(self, config_path: str = "configs/config.yaml"):
        """
        初始化MOT追蹤系統

        參數:
            config_path: 配置文件路徑
        """
        # 加載配置
        self.config = ConfigLoader(config_path)

        # 設置日誌
        log_config = self.config.config.get('logging', {})
        self.logger = setup_logger(
            log_file=log_config.get('file', 'logs/tracking.log'),
            level=log_config.get('level', 'INFO'),
            console=log_config.get('console', True)
        )

        # 初始化檢測器
        detector_config = self.config.get_detector_config()
        self.detector = YOLODetector(
            model_path=detector_config.get('model_name', 'yolov8n.pt'),
            conf_threshold=detector_config.get('conf_threshold', 0.25),
            iou_threshold=detector_config.get('iou_threshold', 0.45),
            max_det=detector_config.get('max_det', 300),
            device=detector_config.get('device', 'cuda'),
            classes=detector_config.get('classes', [0])
        )

        # 初始化追蹤器
        tracker_config = self.config.get_tracker_config()
        tracker_type = tracker_config.get('type', 'bytetrack')
        self.tracker = TrackerFactory.create_tracker(tracker_type, tracker_config)

        # 初始化評估器
        eval_config = self.config.get_evaluation_config()
        self.evaluator = MOTEvaluator(
            data_root=eval_config.get('data_root', 'data/mot17'),
            output_dir=eval_config.get('output_dir', 'data/output')
        )

        # 初始化視覺化器
        vis_config = self.config.get_visualization_config()
        self.visualizer = Visualizer(
            line_thickness=vis_config.get('line_thickness', 2),
            text_thickness=vis_config.get('text_thickness', 1),
            text_scale=vis_config.get('text_scale', 0.5)
        )

        self.logger.info("MOT追蹤系統初始化完成")

    def process_video(
        self,
        video_path: str,
        output_path: str = None,
        display: bool = False
    ) -> Dict[int, List]:
        """
        處理視頻文件

        參數:
            video_path: 視頻路徑
            output_path: 輸出視頻路徑
            display: 是否顯示結果

        返回:
            追蹤結果字典 {frame_id: [Track, ...]}
        """
        self.logger.info(f"開始處理視頻: {video_path}")

        # 打開視頻
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"無法打開視頻: {video_path}")

        # 獲取視頻信息
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        # 創建視頻寫入器
        writer = None
        if output_path:
            writer = self.visualizer.create_video_writer(
                output_path, fps, (width, height)
            )

        # 追蹤結果
        tracking_results = {}
        frame_id = 0

        # 處理每一幀
        with tqdm(total=total_frames, desc="處理進度") as pbar:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                frame_id += 1

                # 檢測物體
                detections = self.detector.detect(frame)

                # 更新追蹤
                tracks = self.tracker.update(detections)

                # 保存結果
                tracking_results[frame_id] = tracks

                # 視覺化
                if display or writer:
                    vis_frame = self.visualizer.draw_tracks(frame, tracks)
                    vis_frame = self.visualizer.draw_frame_number(vis_frame, frame_id)
                    vis_frame = self.visualizer.draw_detection_count(
                        vis_frame, len(tracks)
                    )

                    if display:
                        cv2.imshow("Tracking", vis_frame)
                        if cv2.waitKey(1) & 0xFF == ord('q'):
                            break

                    if writer:
                        writer.write(vis_frame)

                pbar.update(1)

        # 釋放資源
        cap.release()
        if writer:
            writer.release()
        if display:
            cv2.destroyAllWindows()

        self.logger.info(f"視頻處理完成: {frame_id} 幀")
        return tracking_results

    def evaluate_mot17(
        self,
        sequences: List[str] = None,
        save_videos: bool = True
    ) -> Dict[str, float]:
        """
        在MOT17數據集上評估

        參數:
            sequences: 序列列表，None表示使用配置文件中的序列
            save_videos: 是否保存視頻

        返回:
            評估指標字典
        """
        eval_config = self.config.get_evaluation_config()

        if sequences is None:
            sequences = eval_config.get('sequences', [])

        self.logger.info(f"開始MOT17評估: {len(sequences)} 個序列")

        # 重置評估器
        self.evaluator.reset()

        for seq_name in sequences:
            self.logger.info(f"處理序列: {seq_name}")

            # 加載真值
            ground_truth = self.evaluator.load_ground_truth(seq_name)

            # 構建視頻路徑
            video_path = Path(eval_config['data_root']) / seq_name / "img1"

            if not video_path.exists():
                self.logger.warning(f"序列不存在: {video_path}")
                continue

            # 重置追蹤器
            self.tracker.reset()

            # 獲取所有圖像
            image_files = sorted(video_path.glob("*.jpg"))

            # 處理每一幀
            tracking_results = {}

            for frame_id, img_file in enumerate(tqdm(image_files, desc=seq_name), start=1):
                # 讀取圖像
                frame = cv2.imread(str(img_file))

                # 檢測物體
                detections = self.detector.detect(frame)

                # 更新追蹤
                tracks = self.tracker.update(detections)

                # 保存結果
                tracking_results[frame_id] = tracks

                # 更新評估器
                gt_frame = ground_truth.get(frame_id, [])
                self.evaluator.update(frame_id, gt_frame, tracks)

            # 保存追蹤結果
            self.evaluator.save_tracking_results(tracking_results, seq_name)

        # 計算指標
        metrics = self.evaluator.compute_metrics()

        return metrics


def main():
    """主函數"""
    parser = argparse.ArgumentParser(
        description="YOLO物體檢測與追蹤系統"
    )

    parser.add_argument(
        '--config',
        type=str,
        default='configs/config.yaml',
        help='配置文件路徑'
    )

    parser.add_argument(
        '--mode',
        type=str,
        choices=['video', 'mot17'],
        default='video',
        help='運行模式: video (處理視頻) 或 mot17 (MOT17評估)'
    )

    parser.add_argument(
        '--video',
        type=str,
        help='輸入視頻路徑 (mode=video時必需)'
    )

    parser.add_argument(
        '--output',
        type=str,
        help='輸出視頻路徑'
    )

    parser.add_argument(
        '--display',
        action='store_true',
        help='是否顯示結果'
    )

    parser.add_argument(
        '--sequences',
        type=str,
        nargs='+',
        help='MOT17序列列表'
    )

    args = parser.parse_args()

    # 創建追蹤系統
    tracker_system = MOTTracker(args.config)

    if args.mode == 'video':
        if not args.video:
            parser.error("--video 參數在 video 模式下是必需的")

        # 處理視頻
        results = tracker_system.process_video(
            args.video,
            output_path=args.output,
            display=args.display
        )

        print(f"\n處理完成! 追蹤了 {len(results)} 幀")

    elif args.mode == 'mot17':
        # MOT17評估
        metrics = tracker_system.evaluate_mot17(
            sequences=args.sequences
        )

        # 打印結果
        tracker_system.evaluator.print_metrics(metrics)

        # 保存結果
        tracker_system.evaluator.save_metrics(metrics)


if __name__ == "__main__":
    main()
