"""
配置文件加載器
提供YAML配置文件的加載和驗證功能
"""
import yaml
from pathlib import Path
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


class ConfigLoader:
    """配置加載器類別"""

    def __init__(self, config_path: str = "configs/config.yaml"):
        """
        初始化配置加載器

        參數:
            config_path: 配置文件路徑
        """
        self.config_path = Path(config_path)
        self.config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """
        加載YAML配置文件

        返回:
            配置字典

        異常:
            FileNotFoundError: 配置文件不存在
            yaml.YAMLError: YAML格式錯誤
        """
        if not self.config_path.exists():
            raise FileNotFoundError(f"配置文件不存在: {self.config_path}")

        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            logger.info(f"成功加載配置文件: {self.config_path}")
            return config
        except yaml.YAMLError as e:
            logger.error(f"YAML格式錯誤: {e}")
            raise

    def get(self, key: str, default: Any = None) -> Any:
        """
        獲取配置值，支援點號分隔的多層級訪問

        參數:
            key: 配置鍵，例如 "detector.model_name"
            default: 默認值

        返回:
            配置值
        """
        keys = key.split('.')
        value = self.config

        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default

        return value

    def get_detector_config(self) -> Dict[str, Any]:
        """獲取檢測器配置"""
        return self.config.get('detector', {})

    def get_tracker_config(self) -> Dict[str, Any]:
        """獲取追蹤器配置"""
        return self.config.get('tracker', {})

    def get_evaluation_config(self) -> Dict[str, Any]:
        """獲取評估配置"""
        return self.config.get('evaluation', {})

    def get_visualization_config(self) -> Dict[str, Any]:
        """獲取視覺化配置"""
        return self.config.get('visualization', {})

    def update(self, key: str, value: Any) -> None:
        """
        更新配置值

        參數:
            key: 配置鍵
            value: 新值
        """
        keys = key.split('.')
        config = self.config

        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]

        config[keys[-1]] = value
        logger.debug(f"更新配置: {key} = {value}")

    def save(self, output_path: str = None) -> None:
        """
        保存配置到文件

        參數:
            output_path: 輸出路徑，默認為原路徑
        """
        if output_path is None:
            output_path = self.config_path

        with open(output_path, 'w', encoding='utf-8') as f:
            yaml.dump(self.config, f, allow_unicode=True, default_flow_style=False)
        logger.info(f"配置已保存到: {output_path}")
