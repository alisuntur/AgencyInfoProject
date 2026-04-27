# agency/models.py
from django.db import models
from django.contrib.auth.models import User

class Agency(models.Model):
    name = models.CharField(max_length=100)
    contact_email = models.EmailField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class UserProfile(models.Model):
    ROLES = (
        ('ADMIN', 'Yönetici'),
        ('STAFF', 'Personel'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    agency = models.ForeignKey(Agency, on_delete=models.CASCADE, related_name='members')
    role = models.CharField(max_length=10, choices=ROLES, default='STAFF')

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()}) - {self.agency.name}"

class Customer(models.Model):
    agency = models.ForeignKey(Agency, on_delete=models.CASCADE, related_name='customers')
    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    identity_image = models.ImageField(upload_to='customers/identity/', blank=True, null=True, verbose_name='Kimlik Fotoğrafı')
    license_image = models.ImageField(upload_to='customers/license/', blank=True, null=True, verbose_name='Ehliyet Fotoğrafı')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.full_name

class Tour(models.Model):
    agency = models.ForeignKey(Agency, on_delete=models.CASCADE, related_name='tours')
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Vehicle(models.Model):
    VEHICLE_TYPES = (
        ('CAR', 'Araba'),
        ('ATV', 'ATV'),
    )
    agency = models.ForeignKey(Agency, on_delete=models.CASCADE, related_name='vehicles')
    vehicle_type = models.CharField(max_length=3, choices=VEHICLE_TYPES, default='CAR')
    brand_model = models.CharField(max_length=100)
    license_plate = models.CharField(max_length=20, blank=True, null=True)
    daily_price = models.DecimalField(max_digits=10, decimal_places=2)
    next_maintenance_date = models.DateField(blank=True, null=True, verbose_name='Gelecek Bakım Tarihi')
    insurance_expiry_date = models.DateField(blank=True, null=True, verbose_name='Sigorta Bitiş Tarihi')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_vehicle_type_display()} - {self.brand_model}"

class Reservation(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Bekliyor'),
        ('CONFIRMED', 'Onaylandı'),
        ('CANCELLED', 'İptal Edildi'),
    )
    agency = models.ForeignKey(Agency, on_delete=models.CASCADE, related_name='reservations')
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='reservations')
    
    tour = models.ForeignKey(Tour, on_delete=models.SET_NULL, blank=True, null=True, related_name='reservations')
    vehicle = models.ForeignKey(Vehicle, on_delete=models.SET_NULL, blank=True, null=True, related_name='reservations')
    
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Rez: {self.customer.full_name} - {self.start_date}"

class Payment(models.Model):
    PAYMENT_METHODS = (
        ('CASH', 'Nakit'),
        ('CARD', 'Kredi Kartı'),
        ('TRANSFER', 'Havale/EFT'),
    )
    reservation = models.ForeignKey(Reservation, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateTimeField(auto_now_add=True)
    payment_method = models.CharField(max_length=10, choices=PAYMENT_METHODS, default='CASH')
    notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.reservation.customer.full_name} - ₺{self.amount} ({self.get_payment_method_display()})"

class Expense(models.Model):
    EXPENSE_CATEGORIES = (
        ('FUEL', 'Yakıt'),
        ('SALARY', 'Maaş'),
        ('OFFICE', 'Ofis Giderleri'),
        ('MARKETING', 'Reklam/Pazarlama'),
        ('OTHER', 'Diğer'),
    )
    agency = models.ForeignKey(Agency, on_delete=models.CASCADE, related_name='expenses')
    title = models.CharField(max_length=150)
    category = models.CharField(max_length=20, choices=EXPENSE_CATEGORIES, default='OTHER')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    expense_date = models.DateField()
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - ₺{self.amount}"