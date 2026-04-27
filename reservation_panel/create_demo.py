"""
Demo hesap ve veri oluşturma scripti.
"""
import os
import django
import random
from datetime import timedelta
from django.utils import timezone

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'reservation_panel.settings')
django.setup()

from django.contrib.auth.models import User
from agency.models import Agency, Customer, Tour, Vehicle, Reservation, UserProfile, Expense

def create_demo_data():
    # 1. Admin Kullanıcısını Hazırla
    if User.objects.filter(username='admin').exists():
        admin_user = User.objects.get(username='admin')
        admin_user.set_password('admin123')
        admin_user.save()
    else:
        admin_user = User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    
    # Acente Oluştur (Eski verileri temizleyelim ki çakışmasın)
    Agency.objects.all().delete()
    agency = Agency.objects.create(name='Anka Acente A.Ş.', contact_email='info@anka.com')
    
    # Admin Profili
    UserProfile.objects.get_or_create(user=admin_user, agency=agency, role='ADMIN')
    
    # Personel Kullanıcısı Oluştur
    staff_user, _ = User.objects.get_or_create(username='personel')
    staff_user.set_password('pers123')
    staff_user.save()
    UserProfile.objects.get_or_create(user=staff_user, agency=agency, role='STAFF')

    print(f"[OK] Acente ve Kullanıcılar oluşturuldu: {agency.name}")

    # 2. Müşteriler Oluştur
    customer_names = [
        "Ahmet Yılmaz", "Ayşe Demir", "Mehmet Kaya", "Fatma Çelik", 
        "Mustafa Şahin", "Zeynep Yıldız", "Ali Can", "Elif Öztürk", 
        "Hasan Aydın", "Merve Arslan"
    ]
    customers = []
    for name in customer_names:
        c = Customer.objects.create(
            agency=agency,
            full_name=name,
            phone=f"0555{random.randint(100000, 999999)}",
            email=f"{name.lower().replace(' ', '.')}@example.com",
            notes="VIP müşteri" if random.random() > 0.8 else ""
        )
        customers.append(c)
    print(f"[OK] {len(customers)} Müşteri eklendi.")

    # 3. Turlar Oluştur
    tour_data = [
        ("Kapadokya Balon Turu", "Gündoğumunda eşsiz bir balon turu deneyimi.", 1500.00),
        ("Şehir İçi Kültür Turu", "Rehber eşliğinde tarihi mekan gezisi.", 400.00),
        ("ATV Safari", "Doğa ile iç içe macera dolu ATV turu.", 600.00),
        ("Tekne Turu", "Öğle yemeği dahil tam gün tekne turu.", 850.00),
        ("Doğa Yürüyüşü", "Rehberli trekking ve doğa yürüyüşü.", 250.00)
    ]
    tours = []
    for name, desc, price in tour_data:
        t = Tour.objects.create(agency=agency, name=name, description=desc, price=price)
        tours.append(t)
    print(f"[OK] {len(tours)} Tur eklendi.")

    # 4. Araçlar Oluştur
    vehicle_data = [
        ('CAR', 'Renault Clio', '34 ABC 123', 800.00),
        ('CAR', 'Fiat Egea', '06 DEF 456', 850.00),
        ('CAR', 'Ford Focus', '35 GHI 789', 1100.00),
        ('ATV', 'Kuba 200', '07 ATV 01', 500.00),
        ('ATV', 'Yamaha Grizzly', '07 ATV 02', 750.00)
    ]
    vehicles = []
    for v_type, model, plate, price in vehicle_data:
        v = Vehicle.objects.create(
            agency=agency, vehicle_type=v_type, brand_model=model, 
            license_plate=plate, daily_price=price,
            next_maintenance_date=timezone.now().date() + timedelta(days=random.randint(-10, 30)),
            insurance_expiry_date=timezone.now().date() + timedelta(days=random.randint(-10, 30))
        )
        vehicles.append(v)
    print(f"[OK] {len(vehicles)} Araç/ATV eklendi.")

    # 5. Rezervasyonlar Oluştur
    statuses = ['PENDING', 'CONFIRMED', 'CANCELLED']
    for i in range(25):
        cust = random.choice(customers)
        is_tour = random.choice([True, False])
        status = random.choice(statuses)
        start_date = timezone.now().date() + timedelta(days=random.randint(-30, 30))
        
        if is_tour:
            tour = random.choice(tours)
            Reservation.objects.create(
                agency=agency, customer=cust, tour=tour,
                start_date=start_date, total_price=tour.price, status=status
            )
        else:
            vehicle = random.choice(vehicles)
            days = random.randint(1, 5)
            end_date = start_date + timedelta(days=days)
            Reservation.objects.create(
                agency=agency, customer=cust, vehicle=vehicle,
                start_date=start_date, end_date=end_date, 
                total_price=vehicle.daily_price * days, status=status
            )
    print("[OK] 25 Rezervasyon eklendi.")

    # 6. Örnek Giderler Ekle
    expense_cats = ['FUEL', 'SALARY', 'OFFICE', 'MARKETING', 'OTHER']
    for i in range(10):
        Expense.objects.create(
            agency=agency,
            title=f"Örnek Gider {i+1}",
            category=random.choice(expense_cats),
            amount=random.randint(200, 5000),
            expense_date=timezone.now().date() - timedelta(days=random.randint(0, 90))
        )
    print("[OK] 10 Örnek Gider eklendi.")

    print("\n[BİLGİ] Veritabanı başarıyla dolduruldu.")
    print("Yönetici: admin / admin123")
    print("Personel: personel / pers123")

if __name__ == "__main__":
    create_demo_data()
