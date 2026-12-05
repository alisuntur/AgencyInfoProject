# AgencyInfo — Travel Agency Management System

**Business software prototype | Django · SQLite · Chart.js · Excel reporting**

[English overview](#english-overview) · [Türkçe](#türkçe-dokümantasyon)

## English overview

AgencyInfo is a portfolio MVP for travel agencies, centralizing reservations, customers, tours, vehicles, payments, expenses and management reports. It demonstrates how tourism operations can be represented through relational data models and web-based workflows.

| Module | Business purpose |
|---|---|
| Dashboard | Revenue and expense trends, service distribution and vehicle alerts |
| Reservations | Booking records, calendar and payment tracking |
| Customers and tours | Customer records, tour management and search |
| Fleet | Vehicle records, maintenance and insurance reminders |
| Reporting | Excel exports and reservation receipts |
| Users | Django authentication and selected administrator-only operations |

### Architecture

```mermaid
flowchart LR
    U[Browser] --> V[Django URLs and views]
    V --> A[Authentication and role checks]
    V --> F[Django forms]
    F --> M[Agency models and ORM]
    V --> M
    M --> D[(SQLite)]
    V --> T[HTML templates and Chart.js]
    V --> X[Excel exports]
```

The application uses Django models for agencies, user profiles, customers, tours, vehicles, reservations, payments and expenses. Views coordinate requests, forms, database queries and reports. Authentication and some administrator restrictions are present, but complete role and agency-level authorization has not been verified.

### Quick start

Use Python 3.12 or newer compatible with the selected dependencies, in an isolated virtual environment.

```bash
git clone https://github.com/alisuntur/AgencyInfoProject.git
cd AgencyInfoProject
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
python -m pip install -r requirements.txt
cd reservation_panel
python manage.py migrate
python manage.py runserver
```

On Windows PowerShell, activate the environment with ` .\.venv\Scripts\Activate.ps1` instead of the source command. Open http://127.0.0.1:8000. Create a local administrator with `python manage.py createsuperuser` if needed.

The repository contains two dependency lists with different Django versions (root: 6.0.4; nested: 5.2). The root list is used in the existing setup instructions and contains additional packages beyond the apparent needs of this app. A clean installation has not been verified; consolidating dependencies is a planned improvement.

### Scope and security

**Local demonstration only.** Development settings enable DEBUG and SQLite; the application includes identity and driving-license image fields. Do not upload real identity documents or expose the application publicly until authorization, private media access, secret management and deployment configuration have been audited. The presence of upload fields does not establish secure document storage or legal compliance.

Planned improvements include complete role and agency-level access controls, protected uploads, environment-based settings, a minimal dependency manifest, automated tests and CI. No application code or test results were changed in this documentation revision.

## Türkçe dokümantasyon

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
- **Personel:** Operasyonel işlemler için tasarlanmış rol. Tüm endpointlerde yetki sınırları henüz doğrulanmamıştır.

### 📝 Rezervasyon & Finans
- **Excel Makbuz:** Tek tıkla müşteriye özel profesyonel Excel makbuzu oluşturun.
- **Gider Takibi:** Yakıt, maaş ve ofis gibi giderleri kategorize ederek kârlılığınızı ölçün.
- **Takvim Görünümü:** Tüm rezervasyonları interaktif bir takvim üzerinden görselleştirin.

### 📑 Evrak Yönetimi
- **Dosya Yükleme:** Müşterilerin kimlik ve ehliyet görselleri için yükleme alanları bulunur. Güvenli ve yetkili erişim henüz doğrulanmamıştır; gerçek belge yüklemeyin.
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

- **Backend:** Django (kök requirements: 6.0.4; alt dizin requirements: 5.2)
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

2. **Sanal Ortam ve Gerekli Kütüphaneler:**
   Python 3.12+ ile izole bir sanal ortam oluşturup etkinleştirin. Kök ve alt dizindeki bağımlılık listeleri farklıdır; temiz kurulum henüz doğrulanmamıştır.
   ```bash
   pip install -r requirements.txt
   ```

3. **Veritabanını Hazırlayın:**
   ```bash
   cd reservation_panel
   python manage.py migrate
   ```

4. **Demo Verileri Yükleyin (Opsiyonel):** Yalnızca boş veya yedeklenmiş yerel demo veritabanında kullanın.
   ```bash
   python create_demo.py
   ```

5. **Uygulamayı Çalıştırın:**
   ```bash
   python manage.py runserver
   ```

---

## Teknik sınırlılıklar ve geliştirme yol haritası

- DEBUG açık ve ayarlar geliştirme ortamına yönelik; üretime hazır kabul edilmemelidir.
- Rol bazlı ve acente bazlı erişim kontrolleri tüm işlemlerde test edilmelidir.
- Kimlik/ehliyet görselleri için özel erişim, dosya doğrulaması ve saklama politikası gereklidir.
- Bağımlılık listeleri sadeleştirilmeli ve tek sürüm stratejisi oluşturulmalıdır.
- Django testleri ve CI kontrolleri eklenmelidir. Mevcut tests.py dosyası başlangıç şablonudur.

## 📧 İletişim

**Geliştirici:** Ali Suntur  
**Proje Durumu:** MVP Tamamlandı (v1.0)

---
*Bu proje modern seyahat acenteciliği için hız ve verimlilik odaklı geliştirilmiştir.*

## Security configuration

Set DJANGO_SECRET_KEY to a new random secret of at least 50 characters. For local HTTP development explicitly set DJANGO_DEBUG=1; otherwise HTTPS and secure cookies are required. Set DJANGO_ALLOWED_HOSTS to the deployment host names. Rotate previously deployed secrets. Do not serve MEDIA_ROOT directly through a web server: document requests must pass the agency-scoped authorization view. Reservation choices are restricted to the current agency and expense editing requires the administrator role. The existing demo creation script is destructive and must only be used on a disposable database; this revision does not modify that script. Login throttling, upload limits, complete role audit and runtime tests remain outstanding. Do not use real customer documents before these checks are complete.
