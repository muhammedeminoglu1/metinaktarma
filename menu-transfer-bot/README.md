# 🍽️ Menu Transfer Bot

Restoran menülerini bir platformdan diğerine otomatik olarak kopyalamak için geliştirilmiş Python masaüstü uygulaması.

## 📋 Özellikler

- ✅ Modern ve kullanıcı dostu PyQt5 arayüzü
- ✅ Playwright tabanlı browser automation
- ✅ Desteklenen platformlar:
  - Trendyol Yemek
  - Yemeksepeti
  - Getir Yemek (yakında)
- ✅ İşlem sırasında durdurma/iptal etme özelliği
- ✅ Gerçek zamanlı ilerleme göstergesi
- ✅ Detaylı log mesajları
- ✅ Non-blocking GUI (thread kullanımı)

## 🏗️ Proje Yapısı

```
menu-transfer-bot/
├── main.py                  # Ana uygulama başlatıcı
├── gui/
│   ├── __init__.py
│   └── main_window.py       # PyQt5 GUI kodları
├── scraper/
│   ├── __init__.py
│   ├── base_scraper.py      # Abstract base class
│   ├── trendyol_scraper.py  # Trendyol Yemek scraper
│   └── yemeksepeti_scraper.py # Yemeksepeti scraper
├── transfer/
│   ├── __init__.py
│   └── menu_transfer.py     # Transfer logic
├── models/
│   ├── __init__.py
│   └── menu.py              # Menu, Category, Product dataclass'ları
├── utils/
│   ├── __init__.py
│   └── logger.py            # Logging utilities
├── requirements.txt
└── README.md
```

## 🚀 Kurulum

### 1. Python Kurulumu

Python 3.8 veya üzeri gereklidir. [Python.org](https://www.python.org/downloads/) adresinden indirebilirsiniz.

### 2. Proje Kurulumu

```bash
# Projeyi klonlayın veya indirin
git clone <repository-url>
cd menu-transfer-bot

# Virtual environment oluşturun (önerilir)
python -m venv venv

# Virtual environment'ı aktif edin
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Gerekli paketleri yükleyin
pip install -r requirements.txt

# Playwright browser'ları yükleyin
playwright install chromium
```

## 📖 Kullanım

### Uygulamayı Başlatma

```bash
python main.py
```

### Menü Aktarımı Yapma

1. **Kaynak Platform**: Menüyü çekeceğiniz platformu seçin
2. **Kaynak Menü Linki**: Kaynak platformdaki restoran menü URL'sini girin
3. **Hedef Platform**: Menüyü yükleyeceğiniz platformu seçin
4. **Hedef Panel Linki**: Hedef platformun admin panel URL'sini girin
5. **Başlat** butonuna tıklayın
6. İşlem sırasında progress bar ve log mesajlarını takip edin
7. İşlemi durdurmak için **Vazgeç / Durdur** butonuna tıklayın

## 🔧 Geliştirici Notları

### Yeni Platform Ekleme

Yeni bir platform eklemek için:

1. `scraper/` klasöründe yeni bir scraper dosyası oluşturun (örn: `getir_scraper.py`)
2. `BaseScraper` sınıfından türetin
3. `scrape_menu()` ve `upload_menu()` metodlarını implemente edin
4. `transfer/menu_transfer.py` dosyasına platformu ekleyin
5. Platform enum'ına yeni platformu ekleyin

Örnek:

```python
from scraper.base_scraper import BaseScraper
from models.menu import Menu

class GetirScraper(BaseScraper):
    def __init__(self, url: str, headless: bool = False):
        super().__init__(url, headless)
        self.platform_name = "Getir Yemek"

    async def scrape_menu(self) -> Optional[Menu]:
        # Implementasyon
        pass

    async def upload_menu(self, menu: Menu) -> bool:
        # Implementasyon
        pass
```

### Selector'ları Güncelleme

Her platform için CSS selector'lar farklı olabilir. Gerçek selector'ları bulmak için:

1. Platform sitesini browser'da açın
2. Developer Tools (F12) ile elementleri inceleyin
3. Uygun selector'ları bulun
4. İlgili scraper dosyasındaki selector'ları güncelleyin

### Async/Await Kullanımı

Playwright async API kullanır. Tüm browser işlemleri `async/await` ile yapılmalıdır:

```python
async def scrape_menu(self):
    await self.page.goto(self.url)
    element = await self.page.query_selector('.selector')
    text = await element.inner_text()
```

### Threading

GUI thread'inin bloklanmaması için transfer işlemleri `TransferWorker` QThread'inde çalışır. Signals kullanarak GUI ile iletişim kurulur.

## 📝 Veri Modelleri

### Product
```python
@dataclass
class Product:
    name: str
    description: str
    price: float
    image_url: Optional[str] = None
```

### Category
```python
@dataclass
class Category:
    name: str
    products: List[Product]
    description: Optional[str] = None
```

### Menu
```python
@dataclass
class Menu:
    restaurant_name: str
    categories: List[Category]
    source_platform: Optional[str] = None
    source_url: Optional[str] = None
```

## 🐛 Bilinen Sorunlar

- Upload fonksiyonları henüz tam olarak implemente edilmemiştir. Her platform için admin panel yapısına göre özelleştirilmesi gerekmektedir.
- Bazı platformlar CAPTCHA veya bot koruması kullanabilir.
- Selector'lar platform güncellemeleriyle değişebilir.

## 🔮 Gelecek Özellikler

- [ ] Getir Yemek desteği
- [ ] Menü önizleme özelliği
- [ ] Excel'e export özelliği
- [ ] Görsel indirme ve yükleme
- [ ] Toplu restoran işlemi
- [ ] Otomatik selector tespiti

## 📄 Lisans

MIT License

## 👨‍💻 Geliştirici

Bu proje Menu Transfer Bot ekibi tarafından geliştirilmiştir.

## 🙏 Katkıda Bulunma

Pull request'ler memnuniyetle karşılanır. Büyük değişiklikler için lütfen önce bir issue açarak ne değiştirmek istediğinizi tartışın.

## ⚠️ Yasal Uyarı

Bu araç eğitim amaçlıdır. Kullanırken platformların kullanım şartlarına uygun hareket edin. Otomatik scraping işlemleri bazı platformlar tarafından yasaklanmış olabilir.
