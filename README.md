# 🚀 AgencyInfo - Modern Seyahat Acentesi Yönetim Paneli

AgencyInfo, seyahat acentelerinin günlük operasyonlarını (Rezervasyon, Müşteri, Araç, Gider) profesyonel ve kolay bir şekilde yönetmesi için geliştirilmiş, **modern arayüze (UI/UX)** sahip bir yönetim panelidir.

![Dashboard Preview](reservation_panel/screens/dashboard.png)

---

## ✨ Öne Çıkan Özellikler

### 📊 Akıllı Dashboard
- **Finansal Trend:** Son 6 aylık gelir ve gider dengesini grafiklerle takip edin.
- **Hizmet Dağılımı:** Hangi tur veya araç tipinin daha çok tercih edildiğini görün.
- **Acil Uyarılar:** Bakımı yaklaşan veya sigortası biten araçları anında fark edin.

### 🔐 Rol Bazlı Yetkilendirme (RBAC)
- **Yönetici:** Tüm finansal verilere, personel yönetimine ve ayarlara tam erişim.
- **Personel:** Sadece operasyonel işlemleri (Rezervasyon, Müşteri) yürütme yetkisi.

### 📝 Rezervasyon & Finans
- **Excel Makbuz:** Tek tıkla müşteriye özel profesyonel Excel makbuzu oluşturun.
- **Gider Takibi:** Yakıt, maaş ve ofis gibi giderleri kategorize ederek kârlılığınızı ölçün.
- **Takvim Görünümü:** Tüm rezervasyonları interaktif bir takvim üzerinden görselleştirin.

### 📑 Evrak Yönetimi
- **Dosya Yükleme:** Müşterilerin kimlik ve ehliyet görsellerini sistemde güvenle saklayın.
- **Hızlı Filtreleme:** Müşteri, araç veya tur verilerine anında ulaşın.

---

## 📸 Ekran Görüntüleri

| Giriş Paneli | Müşteri Yönetimi |
| :---: | :---: |
| ![Login](reservation_panel/screens/login_page.png) | ![Customers](reservation_panel/screens/customers.png) |

| Takvim Görünümü | Rezervasyon Listesi |
| :---: | :---: |
| ![Calendar](reservation_panel/screens/calendar.png) | ![Reservations](reservation_panel/screens/reservations.png) |

---

## 🛠 Teknoloji Yığını

- **Backend:** Django 6.0 (Python 3.x)
- **Frontend:** Tailwind CSS, Glassmorphism UI
- **Veritabanı:** SQLite3
- **Grafikler:** Chart.js
- **Dosya İşleme:** Openpyxl (Excel Export)

---

## 🚀 Kurulum

1. **Depoyu Klonlayın:**
   ```bash
   git clone https://github.com/alisuntur/AgencyInfoProject.git
   cd AgencyInfoProject
   ```

2. **Gerekli Kütüphaneleri Kurun:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Veritabanını Hazırlayın:**
   ```bash
   cd reservation_panel
   python manage.py migrate
   ```

4. **Demo Verileri Yükleyin (Opsiyonel):**
   ```bash
   python create_demo.py
   ```

5. **Uygulamayı Çalıştırın:**
   ```bash
   python manage.py runserver
   ```

---

## 📧 İletişim

**Geliştirici:** Ali Suntur  
**Proje Durumu:** MVP Tamamlandı (v1.0)

---
*Bu proje modern seyahat acenteciliği için hız ve verimlilik odaklı geliştirilmiştir.*
