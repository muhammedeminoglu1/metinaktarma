"""
Ana GUI penceresi - PyQt5
"""
import sys
import asyncio
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QProgressBar, QTextEdit, QComboBox,
    QGroupBox, QMessageBox
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont, QPalette, QColor

from transfer.menu_transfer import MenuTransfer, Platform
from utils.logger import get_logger


class TransferWorker(QThread):
    """Transfer işlemini ayrı thread'de çalıştıran worker"""

    # Signals
    progress_updated = pyqtSignal(int, str)
    log_message = pyqtSignal(str)
    transfer_completed = pyqtSignal(bool)

    def __init__(
        self,
        source_platform: Platform,
        source_url: str,
        target_platform: Platform,
        target_url: str
    ):
        super().__init__()
        self.source_platform = source_platform
        self.source_url = source_url
        self.target_platform = target_platform
        self.target_url = target_url
        self.transfer = MenuTransfer()
        self.transfer.set_progress_callback(self._on_progress)
        self.transfer.set_log_callback(self._on_log)

    def _on_progress(self, value: int, message: str):
        """Progress callback"""
        self.progress_updated.emit(value, message)

    def _on_log(self, message: str):
        """Log callback"""
        self.log_message.emit(message)

    def run(self):
        """Thread çalıştırma"""
        try:
            # Asyncio event loop oluştur
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

            # Transfer işlemini çalıştır
            success = loop.run_until_complete(
                self.transfer.transfer_menu(
                    self.source_platform,
                    self.source_url,
                    self.target_platform,
                    self.target_url,
                    headless=False
                )
            )

            loop.close()
            self.transfer_completed.emit(success)

        except Exception as e:
            self.log_message.emit(f"Hata: {str(e)}")
            self.transfer_completed.emit(False)

    def cancel(self):
        """Transfer işlemini iptal et"""
        self.transfer.cancel()


class MainWindow(QMainWindow):
    """Ana uygulama penceresi"""

    def __init__(self):
        super().__init__()
        self.logger = get_logger()
        self.worker = None
        self.init_ui()

    def init_ui(self):
        """UI bileşenlerini oluştur"""
        self.setWindowTitle("Menu Transfer Bot")
        self.setGeometry(100, 100, 900, 700)
        self.setMinimumSize(800, 600)

        # Ana widget ve layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)

        # Başlık
        title_label = QLabel("🍽️ Restoran Menü Transfer Botu")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # Kaynak platform grubu
        source_group = self.create_source_group()
        main_layout.addWidget(source_group)

        # Hedef platform grubu
        target_group = self.create_target_group()
        main_layout.addWidget(target_group)

        # Butonlar
        button_layout = self.create_button_layout()
        main_layout.addLayout(button_layout)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 2px solid #3498db;
                border-radius: 5px;
                text-align: center;
                height: 25px;
            }
            QProgressBar::chunk {
                background-color: #3498db;
            }
        """)
        main_layout.addWidget(self.progress_bar)

        # Progress mesajı
        self.progress_label = QLabel("")
        self.progress_label.setAlignment(Qt.AlignCenter)
        self.progress_label.setStyleSheet("color: #3498db; font-weight: bold;")
        main_layout.addWidget(self.progress_label)

        # Log text area
        log_label = QLabel("İşlem Logları:")
        log_label.setStyleSheet("font-weight: bold;")
        main_layout.addWidget(log_label)

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(200)
        self.log_text.setStyleSheet("""
            QTextEdit {
                background-color: #2c3e50;
                color: #ecf0f1;
                border: 2px solid #34495e;
                border-radius: 5px;
                padding: 10px;
                font-family: 'Courier New', monospace;
                font-size: 11px;
            }
        """)
        main_layout.addWidget(self.log_text)

        # Stil ayarları
        self.setStyleSheet("""
            QMainWindow {
                background-color: #ecf0f1;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
            QLabel {
                color: #2c3e50;
            }
            QLineEdit {
                padding: 8px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                background-color: white;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
            QComboBox {
                padding: 8px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                background-color: white;
            }
            QComboBox:focus {
                border: 2px solid #3498db;
            }
        """)

    def create_source_group(self) -> QGroupBox:
        """Kaynak platform grup box oluştur"""
        group = QGroupBox("📥 Kaynak Platform")
        layout = QVBoxLayout()

        # Platform seçimi
        platform_layout = QHBoxLayout()
        platform_label = QLabel("Platform:")
        platform_label.setFixedWidth(100)
        self.source_platform_combo = QComboBox()
        self.source_platform_combo.addItems([p.value for p in Platform])
        platform_layout.addWidget(platform_label)
        platform_layout.addWidget(self.source_platform_combo)
        layout.addLayout(platform_layout)

        # URL girişi
        url_layout = QHBoxLayout()
        url_label = QLabel("Menü Linki:")
        url_label.setFixedWidth(100)
        self.source_url_input = QLineEdit()
        self.source_url_input.setPlaceholderText("Kaynak platform menü URL'sini girin...")
        url_layout.addWidget(url_label)
        url_layout.addWidget(self.source_url_input)
        layout.addLayout(url_layout)

        group.setLayout(layout)
        return group

    def create_target_group(self) -> QGroupBox:
        """Hedef platform grup box oluştur"""
        group = QGroupBox("📤 Hedef Platform")
        layout = QVBoxLayout()

        # Platform seçimi
        platform_layout = QHBoxLayout()
        platform_label = QLabel("Platform:")
        platform_label.setFixedWidth(100)
        self.target_platform_combo = QComboBox()
        self.target_platform_combo.addItems([p.value for p in Platform])
        platform_layout.addWidget(platform_label)
        platform_layout.addWidget(self.target_platform_combo)
        layout.addLayout(platform_layout)

        # URL girişi
        url_layout = QHBoxLayout()
        url_label = QLabel("Panel Linki:")
        url_label.setFixedWidth(100)
        self.target_url_input = QLineEdit()
        self.target_url_input.setPlaceholderText("Hedef platform panel URL'sini girin...")
        url_layout.addWidget(url_label)
        url_layout.addWidget(self.target_url_input)
        layout.addLayout(url_layout)

        group.setLayout(layout)
        return group

    def create_button_layout(self) -> QHBoxLayout:
        """Buton layout oluştur"""
        layout = QHBoxLayout()

        # Başlat butonu
        self.start_button = QPushButton("▶ Başlat")
        self.start_button.setMinimumHeight(45)
        self.start_button.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                font-size: 14px;
                font-weight: bold;
                border-radius: 5px;
                border: none;
            }
            QPushButton:hover {
                background-color: #2ecc71;
            }
            QPushButton:pressed {
                background-color: #229954;
            }
            QPushButton:disabled {
                background-color: #95a5a6;
            }
        """)
        self.start_button.clicked.connect(self.start_transfer)

        # Durdur butonu
        self.stop_button = QPushButton("⏹ Vazgeç / Durdur")
        self.stop_button.setMinimumHeight(45)
        self.stop_button.setEnabled(False)
        self.stop_button.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                font-size: 14px;
                font-weight: bold;
                border-radius: 5px;
                border: none;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
            QPushButton:pressed {
                background-color: #a93226;
            }
            QPushButton:disabled {
                background-color: #95a5a6;
            }
        """)
        self.stop_button.clicked.connect(self.stop_transfer)

        layout.addWidget(self.start_button)
        layout.addWidget(self.stop_button)

        return layout

    def start_transfer(self):
        """Transfer işlemini başlat"""
        # Input kontrolü
        source_url = self.source_url_input.text().strip()
        target_url = self.target_url_input.text().strip()

        if not source_url or not target_url:
            QMessageBox.warning(
                self,
                "Eksik Bilgi",
                "Lütfen kaynak ve hedef URL'lerini girin!"
            )
            return

        # Platform seçimlerini al
        source_platform_name = self.source_platform_combo.currentText()
        target_platform_name = self.target_platform_combo.currentText()

        source_platform = self.get_platform_by_name(source_platform_name)
        target_platform = self.get_platform_by_name(target_platform_name)

        # UI'yı güncelle
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.progress_bar.setValue(0)
        self.log_text.clear()
        self.add_log("Transfer başlatılıyor...")

        # Worker thread oluştur ve başlat
        self.worker = TransferWorker(
            source_platform,
            source_url,
            target_platform,
            target_url
        )
        self.worker.progress_updated.connect(self.on_progress_updated)
        self.worker.log_message.connect(self.add_log)
        self.worker.transfer_completed.connect(self.on_transfer_completed)
        self.worker.start()

    def stop_transfer(self):
        """Transfer işlemini durdur"""
        if self.worker:
            self.add_log("İşlem iptal ediliyor...")
            self.worker.cancel()

    def on_progress_updated(self, value: int, message: str):
        """Progress güncellendiğinde"""
        self.progress_bar.setValue(value)
        self.progress_label.setText(message)

    def add_log(self, message: str):
        """Log mesajı ekle"""
        self.log_text.append(f"[{self.get_timestamp()}] {message}")
        # Auto-scroll
        self.log_text.verticalScrollBar().setValue(
            self.log_text.verticalScrollBar().maximum()
        )

    def on_transfer_completed(self, success: bool):
        """Transfer tamamlandığında"""
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)

        if success:
            QMessageBox.information(
                self,
                "Başarılı",
                "Menü transferi başarıyla tamamlandı!"
            )
            self.add_log("✓ Transfer başarıyla tamamlandı!")
        else:
            QMessageBox.warning(
                self,
                "Hata",
                "Transfer sırasında bir hata oluştu. Lütfen logları kontrol edin."
            )
            self.add_log("✗ Transfer başarısız oldu!")

        self.progress_label.setText("")

    def get_platform_by_name(self, name: str) -> Platform:
        """Platform adından Platform enum döndür"""
        for platform in Platform:
            if platform.value == name:
                return platform
        return Platform.TRENDYOL

    def get_timestamp(self) -> str:
        """Timestamp döndür"""
        from datetime import datetime
        return datetime.now().strftime("%H:%M:%S")

    def closeEvent(self, event):
        """Pencere kapanırken"""
        if self.worker and self.worker.isRunning():
            reply = QMessageBox.question(
                self,
                'Çıkış',
                'Transfer işlemi devam ediyor. Yine de çıkmak istiyor musunuz?',
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )

            if reply == QMessageBox.Yes:
                self.worker.cancel()
                self.worker.wait()
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()
