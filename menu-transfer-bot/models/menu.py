"""
Menu veri modelleri
"""
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Product:
    """Ürün bilgilerini tutan model"""
    name: str
    description: str
    price: float
    image_url: Optional[str] = None
    options: List[dict] = field(default_factory=list)  # Seçenekler için (boy, ekstra malzeme vb.)

    def __str__(self):
        return f"{self.name} - {self.price} TL"


@dataclass
class Category:
    """Kategori bilgilerini tutan model"""
    name: str
    products: List[Product] = field(default_factory=list)
    description: Optional[str] = None

    def __str__(self):
        return f"{self.name} ({len(self.products)} ürün)"

    def add_product(self, product: Product):
        """Kategoriye ürün ekle"""
        self.products.append(product)


@dataclass
class Menu:
    """Restoran menüsünü tutan model"""
    restaurant_name: str
    categories: List[Category] = field(default_factory=list)
    source_platform: Optional[str] = None
    source_url: Optional[str] = None

    def __str__(self):
        total_products = sum(len(cat.products) for cat in self.categories)
        return f"{self.restaurant_name} - {len(self.categories)} kategori, {total_products} ürün"

    def add_category(self, category: Category):
        """Menüye kategori ekle"""
        self.categories.append(category)

    def get_total_products(self) -> int:
        """Toplam ürün sayısını döndür"""
        return sum(len(cat.products) for cat in self.categories)

    def get_summary(self) -> dict:
        """Menü özetini döndür"""
        return {
            'restaurant_name': self.restaurant_name,
            'total_categories': len(self.categories),
            'total_products': self.get_total_products(),
            'source_platform': self.source_platform,
            'categories': [
                {
                    'name': cat.name,
                    'product_count': len(cat.products)
                } for cat in self.categories
            ]
        }
