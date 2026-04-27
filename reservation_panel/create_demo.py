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
from agency.models import Agency, Customer, Tour, Vehicle, Reservation

def create_demo_data():
    username = 'demo'
    password = 'demo1234'
    email = 'demo@agency.com'

    # 1. Kullanıcı ve Acente Oluştur
    if User.objects.filter(username=username).exists():
        User.objects.filter(username=username).delete()

    user = User.objects.create_user(username=username, password=password, email=email, first_name='Demo', last_name='Kullanıcı')
    agency = Agency.objects.create(user=user, name='Demo Acente A.Ş.', contact_email=email)
    print(f"[OK] Acente oluşturuldu: {agency.name}")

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
        v = Vehicle.objects.create(agency=agency, vehicle_type=v_type, brand_model=model, license_plate=plate, daily_price=price)
        vehicles.append(v)
    print(f"[OK] {len(vehicles)} Araç/ATV eklendi.")

    # 5. Rezervasyonlar Oluştur
    statuses = ['PENDING', 'CONFIRMED', 'CANCELLED']
    for i in range(15):
        cust = random.choice(customers)
        is_tour = random.choice([True, False])
        status = random.choice(statuses)
        start_date = timezone.now().date() + timedelta(days=random.randint(1, 30))
        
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
    print("[OK] 15 Rezervasyon eklendi.")
    print("\n[BİLGİ] Veritabanı canlı verilerle dolduruldu. http://127.0.0.1:8000/login/ adresinden girebilirsiniz.")

if __name__ == "__main__":
    create_demo_data()
