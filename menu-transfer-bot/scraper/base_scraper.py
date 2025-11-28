"""
Base scraper sınıfı - tüm platform scraper'ları bu sınıftan türeyecek
"""
from abc import ABC, abstractmethod
from typing import Optional, Callable
from playwright.async_api import async_playwright, Browser, Page
import asyncio

from models.menu import Menu
from utils.logger import get_logger


class BaseScraper(ABC):
    """Abstract base class for all platform scrapers"""

    def __init__(self, url: str, headless: bool = False):
        self.url = url
        self.headless = headless
        self.logger = get_logger()
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        self.playwright = None
        self._is_cancelled = False
        self.progress_callback: Optional[Callable] = None
        self.log_callback: Optional[Callable] = None

    def set_progress_callback(self, callback: Callable):
        """Progress callback fonksiyonunu ayarla"""
        self.progress_callback = callback

    def set_log_callback(self, callback: Callable):
        """Log callback fonksiyonunu ayarla"""
        self.log_callback = callback

    def log(self, message: str, level: str = "info"):
        """Log mesajı gönder"""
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
        """İşlemi iptal et"""
        self._is_cancelled = True
        self.log("İşlem iptal ediliyor...", "warning")

    def is_cancelled(self) -> bool:
        """İptal edildi mi kontrol et"""
        return self._is_cancelled

    async def init_browser(self, user_data_dir: Optional[str] = None):
        """Browser'ı başlat"""
        try:
            self.log("Browser başlatılıyor...")
            self.playwright = await async_playwright().start()

            launch_options = {
                'headless': self.headless,
                'args': ['--start-maximized']
            }

            # Eğer user data dir verilmişse kullan (giriş yapmış session için)
            if user_data_dir:
                launch_options['user_data_dir'] = user_data_dir

            self.browser = await self.playwright.chromium.launch(**launch_options)

            context = await self.browser.new_context(
                viewport={'width': 1920, 'height': 1080}
            )
            self.page = await context.new_page()

            self.log("Browser başarıyla başlatıldı")
            return True

        except Exception as e:
            self.log(f"Browser başlatma hatası: {str(e)}", "error")
            return False

    async def close_browser(self):
        """Browser'ı kapat"""
        try:
            if self.page:
                await self.page.close()
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()
            self.log("Browser kapatıldı")
        except Exception as e:
            self.log(f"Browser kapatma hatası: {str(e)}", "error")

    @abstractmethod
    async def scrape_menu(self) -> Optional[Menu]:
        """
        Menüyü scrape et - her platform kendi implementasyonunu yapacak
        Returns:
            Menu object veya None (hata durumunda)
        """
        pass

    @abstractmethod
    async def upload_menu(self, menu: Menu) -> bool:
        """
        Menüyü platforma yükle - her platform kendi implementasyonunu yapacak
        Args:
            menu: Yüklenecek Menu objesi
        Returns:
            bool: Başarılı ise True
        """
        pass

    async def run_scrape(self) -> Optional[Menu]:
        """
        Scraping işlemini çalıştır (browser init/close ile birlikte)
        """
        try:
            if not await self.init_browser():
                return None

            if self.is_cancelled():
                return None

            menu = await self.scrape_menu()

            if not self.is_cancelled():
                await self.close_browser()

            return menu

        except Exception as e:
            self.log(f"Scraping hatası: {str(e)}", "error")
            await self.close_browser()
            return None

    async def run_upload(self, menu: Menu) -> bool:
        """
        Upload işlemini çalıştır (browser init/close ile birlikte)
        """
        try:
            if not await self.init_browser():
                return False

            if self.is_cancelled():
                return False

            success = await self.upload_menu(menu)

            if not self.is_cancelled():
                await self.close_browser()

            return success

        except Exception as e:
            self.log(f"Upload hatası: {str(e)}", "error")
            await self.close_browser()
            return False
