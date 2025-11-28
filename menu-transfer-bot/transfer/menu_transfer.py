"""
Menu transfer logic - Bir platformdan diğerine menü aktarımı
"""
import asyncio
from typing import Optional, Callable
from enum import Enum

from models.menu import Menu
from scraper.base_scraper import BaseScraper
from scraper.trendyol_scraper import TrendyolScraper
from scraper.yemeksepeti_scraper import YemeksepetiScraper
from utils.logger import get_logger


class Platform(Enum):
    """Desteklenen platformlar"""
    TRENDYOL = "Trendyol Yemek"
    YEMEKSEPETI = "Yemeksepeti"
    GETIR = "Getir Yemek"


class MenuTransfer:
    """Menu transfer işlemlerini yöneten sınıf"""

    def __init__(self):
        self.logger = get_logger()
        self._is_cancelled = False
        self.source_scraper: Optional[BaseScraper] = None
        self.target_scraper: Optional[BaseScraper] = None
        self.progress_callback: Optional[Callable] = None
        self.log_callback: Optional[Callable] = None

    def set_progress_callback(self, callback: Callable):
        """Progress callback ayarla"""
        self.progress_callback = callback

    def set_log_callback(self, callback: Callable):
        """Log callback ayarla"""
        self.log_callback = callback

    def log(self, message: str, level: str = "info"):
        """Log mesajı"""
        if level == "info":
            self.logger.info(message)
        elif level == "error":
            self.logger.error(message)
        elif level == "warning":
            self.logger.warning(message)

        if self.log_callback:
            self.log_callback(message)

    def update_progress(self, value: int, message: str = ""):
        """Progress güncelle"""
        if self.progress_callback:
            self.progress_callback(value, message)

    def cancel(self):
        """Transfer işlemini iptal et"""
        self._is_cancelled = True
        self.log("Transfer işlemi iptal ediliyor...", "warning")

        # Scraper'ları da iptal et
        if self.source_scraper:
            self.source_scraper.cancel()
        if self.target_scraper:
            self.target_scraper.cancel()

    def is_cancelled(self) -> bool:
        """İptal edildi mi kontrol et"""
        return self._is_cancelled

    def get_scraper(self, platform: Platform, url: str, headless: bool = False) -> Optional[BaseScraper]:
        """Platform için uygun scraper'ı döndür"""
        scraper_map = {
            Platform.TRENDYOL: TrendyolScraper,
            Platform.YEMEKSEPETI: YemeksepetiScraper,
            # Platform.GETIR: GetirScraper,  # Henüz eklenmedi
        }

        scraper_class = scraper_map.get(platform)
        if scraper_class:
            return scraper_class(url, headless)

        return None

    async def transfer_menu(
        self,
        source_platform: Platform,
        source_url: str,
        target_platform: Platform,
        target_url: str,
        headless: bool = False
    ) -> bool:
        """
        Menüyü kaynak platformdan hedef platforma transfer et

        Args:
            source_platform: Kaynak platform
            source_url: Kaynak URL
            target_platform: Hedef platform
            target_url: Hedef URL
            headless: Browser headless modda mı çalışacak

        Returns:
            bool: Başarılı ise True
        """
        try:
            self.log("Transfer işlemi başlıyor...")
            self.update_progress(0, "Başlatılıyor...")

            if self.is_cancelled():
                return False

            # Kaynak scraper oluştur
            self.log(f"Kaynak platform: {source_platform.value}")
            self.source_scraper = self.get_scraper(source_platform, source_url, headless)

            if not self.source_scraper:
                self.log(f"{source_platform.value} için scraper bulunamadı!", "error")
                return False

            # Callback'leri ayarla
            self.source_scraper.set_progress_callback(self.progress_callback)
            self.source_scraper.set_log_callback(self.log_callback)

            # Menüyü kaynak platformdan çek
            self.log("Kaynak platformdan menü çekiliyor...")
            self.update_progress(5, "Menü çekiliyor...")

            menu = await self.source_scraper.run_scrape()

            if self.is_cancelled():
                self.log("Transfer iptal edildi", "warning")
                return False

            if not menu:
                self.log("Menü çekilemedi!", "error")
                return False

            self.log(f"Menü başarıyla çekildi: {menu}")
            self.update_progress(50, "Menü çekildi, hedef platforma aktarılıyor...")

            # Hedef scraper oluştur
            self.log(f"Hedef platform: {target_platform.value}")
            self.target_scraper = self.get_scraper(target_platform, target_url, headless)

            if not self.target_scraper:
                self.log(f"{target_platform.value} için scraper bulunamadı!", "error")
                return False

            # Callback'leri ayarla
            self.target_scraper.set_progress_callback(self.progress_callback)
            self.target_scraper.set_log_callback(self.log_callback)

            # Menüyü hedef platforma yükle
            self.log("Menü hedef platforma yükleniyor...")

            success = await self.target_scraper.run_upload(menu)

            if self.is_cancelled():
                self.log("Transfer iptal edildi", "warning")
                return False

            if success:
                self.update_progress(100, "Transfer tamamlandı!")
                self.log("Transfer başarıyla tamamlandı!", "info")
                return True
            else:
                self.log("Menü yüklenemedi!", "error")
                return False

        except Exception as e:
            self.log(f"Transfer hatası: {str(e)}", "error")
            return False

    async def scrape_menu_only(
        self,
        platform: Platform,
        url: str,
        headless: bool = False
    ) -> Optional[Menu]:
        """
        Sadece menü çekme işlemi (transfer yapmadan)

        Args:
            platform: Platform
            url: URL
            headless: Browser headless modda mı çalışacak

        Returns:
            Menu object veya None
        """
        try:
            self.log(f"{platform.value} platformundan menü çekiliyor...")
            self.update_progress(0, "Başlatılıyor...")

            scraper = self.get_scraper(platform, url, headless)

            if not scraper:
                self.log(f"{platform.value} için scraper bulunamadı!", "error")
                return None

            scraper.set_progress_callback(self.progress_callback)
            scraper.set_log_callback(self.log_callback)

            menu = await scraper.run_scrape()

            if menu:
                self.update_progress(100, "Menü çekildi!")
                self.log(f"Menü başarıyla çekildi: {menu}")

            return menu

        except Exception as e:
            self.log(f"Scraping hatası: {str(e)}", "error")
            return None
