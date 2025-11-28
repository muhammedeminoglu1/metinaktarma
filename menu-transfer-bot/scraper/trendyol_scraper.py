"""
Trendyol Yemek scraper
"""
import asyncio
from typing import Optional
from playwright.async_api import TimeoutError as PlaywrightTimeoutError

from scraper.base_scraper import BaseScraper
from models.menu import Menu, Category, Product


class TrendyolScraper(BaseScraper):
    """Trendyol Yemek için scraper"""

    def __init__(self, url: str, headless: bool = False):
        super().__init__(url, headless)
        self.platform_name = "Trendyol Yemek"

    async def scrape_menu(self) -> Optional[Menu]:
        """Trendyol Yemek'ten menüyü scrape et"""
        try:
            self.log(f"{self.platform_name} menüsü çekiliyor...")
            self.update_progress(10, "Sayfaya gidiliyor...")

            # Sayfaya git
            await self.page.goto(self.url, wait_until='networkidle', timeout=30000)
            await asyncio.sleep(2)

            if self.is_cancelled():
                return None

            self.update_progress(20, "Restoran adı alınıyor...")

            # Restoran adını al
            # NOT: Bu selector'lar örnek olarak verilmiştir, gerçek selector'lar farklı olabilir
            restaurant_name = await self._get_restaurant_name()

            if not restaurant_name:
                self.log("Restoran adı bulunamadı!", "error")
                return None

            self.log(f"Restoran: {restaurant_name}")

            menu = Menu(
                restaurant_name=restaurant_name,
                source_platform=self.platform_name,
                source_url=self.url
            )

            self.update_progress(30, "Kategoriler alınıyor...")

            # Kategorileri scrape et
            categories = await self._scrape_categories()

            if self.is_cancelled():
                return None

            if not categories:
                self.log("Kategori bulunamadı!", "error")
                return None

            self.log(f"{len(categories)} kategori bulundu")

            # Her kategori için ürünleri al
            total_categories = len(categories)
            for idx, category in enumerate(categories):
                if self.is_cancelled():
                    return None

                progress = 30 + int((idx / total_categories) * 60)
                self.update_progress(progress, f"Kategori işleniyor: {category.name}")

                menu.add_category(category)
                self.log(f"Kategori eklendi: {category}")

            self.update_progress(95, "Menü tamamlandı")
            self.log(f"Menü scraping tamamlandı: {menu}")

            return menu

        except PlaywrightTimeoutError:
            self.log("Sayfa yükleme zaman aşımı!", "error")
            return None
        except Exception as e:
            self.log(f"Scraping hatası: {str(e)}", "error")
            return None

    async def _get_restaurant_name(self) -> Optional[str]:
        """Restoran adını al"""
        try:
            # Örnek selector - gerçek selector'a göre değiştirilmeli
            selectors = [
                'h1.restaurant-name',
                '[data-testid="restaurant-name"]',
                '.merchant-info h1',
                'h1'
            ]

            for selector in selectors:
                try:
                    element = await self.page.wait_for_selector(selector, timeout=5000)
                    if element:
                        name = await element.inner_text()
                        if name and name.strip():
                            return name.strip()
                except:
                    continue

            return None

        except Exception as e:
            self.log(f"Restoran adı alma hatası: {str(e)}", "error")
            return None

    async def _scrape_categories(self) -> list[Category]:
        """Kategorileri scrape et"""
        categories = []

        try:
            # Kategori bölümlerini bul
            # NOT: Bu selector'lar örnek olarak verilmiştir
            category_selectors = [
                '.menu-category',
                '[data-testid="menu-category"]',
                '.category-section'
            ]

            category_elements = None
            for selector in category_selectors:
                try:
                    category_elements = await self.page.query_selector_all(selector)
                    if category_elements and len(category_elements) > 0:
                        break
                except:
                    continue

            if not category_elements:
                self.log("Kategori elementleri bulunamadı", "warning")
                return categories

            for cat_elem in category_elements:
                if self.is_cancelled():
                    break

                # Kategori adını al
                cat_name = await self._get_category_name(cat_elem)
                if not cat_name:
                    continue

                category = Category(name=cat_name)

                # Kategorideki ürünleri al
                products = await self._scrape_products_in_category(cat_elem)
                category.products = products

                categories.append(category)

            return categories

        except Exception as e:
            self.log(f"Kategori scraping hatası: {str(e)}", "error")
            return categories

    async def _get_category_name(self, category_element) -> Optional[str]:
        """Kategori elementinden kategori adını al"""
        try:
            name_selectors = [
                'h2',
                '.category-title',
                '[data-testid="category-title"]'
            ]

            for selector in name_selectors:
                try:
                    elem = await category_element.query_selector(selector)
                    if elem:
                        name = await elem.inner_text()
                        if name and name.strip():
                            return name.strip()
                except:
                    continue

            return None

        except Exception as e:
            return None

    async def _scrape_products_in_category(self, category_element) -> list[Product]:
        """Kategori içindeki ürünleri scrape et"""
        products = []

        try:
            product_selectors = [
                '.product-item',
                '[data-testid="product-item"]',
                '.menu-item'
            ]

            product_elements = None
            for selector in product_selectors:
                try:
                    product_elements = await category_element.query_selector_all(selector)
                    if product_elements and len(product_elements) > 0:
                        break
                except:
                    continue

            if not product_elements:
                return products

            for prod_elem in product_elements:
                if self.is_cancelled():
                    break

                product = await self._extract_product_data(prod_elem)
                if product:
                    products.append(product)

            return products

        except Exception as e:
            self.log(f"Ürün scraping hatası: {str(e)}", "error")
            return products

    async def _extract_product_data(self, product_element) -> Optional[Product]:
        """Ürün elementinden ürün bilgilerini çıkar"""
        try:
            # Ürün adı
            name = await self._get_text(product_element, ['.product-name', 'h3', '.item-name'])
            if not name:
                return None

            # Açıklama
            description = await self._get_text(product_element, ['.product-description', '.item-description', 'p'])
            if not description:
                description = ""

            # Fiyat
            price = await self._get_price(product_element)

            # Görsel URL
            image_url = await self._get_image_url(product_element)

            return Product(
                name=name,
                description=description,
                price=price,
                image_url=image_url
            )

        except Exception as e:
            return None

    async def _get_text(self, element, selectors: list) -> Optional[str]:
        """Element içinden text al"""
        for selector in selectors:
            try:
                elem = await element.query_selector(selector)
                if elem:
                    text = await elem.inner_text()
                    if text and text.strip():
                        return text.strip()
            except:
                continue
        return None

    async def _get_price(self, product_element) -> float:
        """Fiyatı al ve float'a çevir"""
        try:
            price_selectors = ['.price', '.product-price', '[data-testid="price"]']
            price_text = await self._get_text(product_element, price_selectors)

            if price_text:
                # Fiyat string'inden sayıyı çıkar (örn: "25,50 TL" -> 25.50)
                import re
                numbers = re.findall(r'[\d,\.]+', price_text)
                if numbers:
                    price_str = numbers[0].replace(',', '.')
                    return float(price_str)

            return 0.0

        except:
            return 0.0

    async def _get_image_url(self, product_element) -> Optional[str]:
        """Ürün görsel URL'ini al"""
        try:
            img_selectors = ['img', '.product-image img']
            for selector in img_selectors:
                try:
                    img_elem = await product_element.query_selector(selector)
                    if img_elem:
                        src = await img_elem.get_attribute('src')
                        if src:
                            return src
                except:
                    continue

            return None

        except:
            return None

    async def upload_menu(self, menu: Menu) -> bool:
        """
        Menüyü Trendyol Yemek'e yükle
        NOT: Bu fonksiyon platforma özel admin panel yapısına göre implemente edilmelidir
        """
        try:
            self.log(f"{self.platform_name}'e menü yükleniyor...")
            self.update_progress(10, "Admin paneline gidiliyor...")

            # Admin panel URL'sine git
            await self.page.goto(self.url, wait_until='networkidle')
            await asyncio.sleep(2)

            if self.is_cancelled():
                return False

            # Burada platforma özel upload implementasyonu olacak
            # Her platform için farklı olacağından, bu kısım örnektir

            self.log("Upload fonksiyonu henüz implemente edilmedi", "warning")
            self.log("Bu kısım platforma özel admin panel yapısına göre kodlanmalı", "warning")

            return False

        except Exception as e:
            self.log(f"Upload hatası: {str(e)}", "error")
            return False
