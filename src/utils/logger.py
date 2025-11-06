"""
日誌工具模組
提供統一的日誌配置和管理
"""
import logging
import sys
from pathlib import Path
from typing import Optional


def setup_logger(
    name: str = "yolo_tracker",
    log_file: Optional[str] = None,
    level: str = "INFO",
    console: bool = True
) -> logging.Logger:
    """
    設置並返回日誌記錄器

    參數:
        name: 日誌記錄器名稱
        log_file: 日誌文件路徑
        level: 日誌級別 (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        console: 是否輸出到控制台

    返回:
        配置好的日誌記錄器
    """
    # 創建日誌記錄器
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))

    # 清除現有的處理器
    logger.handlers.clear()

    # 日誌格式
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # 控制台處理器
    if console:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.DEBUG)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    # 文件處理器
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


def get_logger(name: str = "yolo_tracker") -> logging.Logger:
    """
    獲取日誌記錄器

    參數:
        name: 日誌記錄器名稱

    返回:
        日誌記錄器
    """
    return logging.getLogger(name)
