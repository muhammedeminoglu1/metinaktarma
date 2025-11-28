"""
Logging utilities
"""
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional


class AppLogger:
    """Uygulama için özelleştirilmiş logger sınıfı"""

    def __init__(self, name: str = "MenuTransferBot", log_file: Optional[str] = None):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)

        # Log formatı
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )

        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)

        # File handler (opsiyonel)
        if log_file:
            log_path = Path(log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)

            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setLevel(logging.DEBUG)
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)

    def debug(self, message: str):
        """Debug seviyesi log"""
        self.logger.debug(message)

    def info(self, message: str):
        """Info seviyesi log"""
        self.logger.info(message)

    def warning(self, message: str):
        """Warning seviyesi log"""
        self.logger.warning(message)

    def error(self, message: str):
        """Error seviyesi log"""
        self.logger.error(message)

    def critical(self, message: str):
        """Critical seviyesi log"""
        self.logger.critical(message)


# Global logger instance
_logger_instance: Optional[AppLogger] = None


def get_logger(name: str = "MenuTransferBot", log_file: Optional[str] = None) -> AppLogger:
    """Global logger instance'ını döndür"""
    global _logger_instance

    if _logger_instance is None:
        # Varsayılan log dosyası
        if log_file is None:
            log_dir = Path.home() / '.menu-transfer-bot' / 'logs'
            log_dir.mkdir(parents=True, exist_ok=True)
            log_file = str(log_dir / f'app_{datetime.now().strftime("%Y%m%d")}.log')

        _logger_instance = AppLogger(name, log_file)

    return _logger_instance
