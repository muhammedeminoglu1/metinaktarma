#!/usr/bin/env python3
"""
Menu Transfer Bot - Ana uygulama başlatıcı
"""
import sys
from PyQt5.QtWidgets import QApplication
from gui.main_window import MainWindow
from utils.logger import get_logger


def main():
    """Ana fonksiyon"""
    # Logger'ı başlat
    logger = get_logger()
    logger.info("Menu Transfer Bot başlatılıyor...")

    # PyQt5 uygulamasını oluştur
    app = QApplication(sys.argv)

    # Ana pencereyi oluştur ve göster
    window = MainWindow()
    window.show()

    logger.info("Uygulama başlatıldı")

    # Uygulamayı çalıştır
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
