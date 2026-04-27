from django.contrib import admin
from .models import Agency, Customer, Tour, Vehicle, Reservation

@admin.register(Agency)
class AgencyAdmin(admin.ModelAdmin):
    list_display = ('name','contact_email', 'created_at')

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'phone', 'email')

@admin.register(Tour)
class TourAdmin(admin.ModelAdmin):
    list_display = ('name', 'price')

@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ('brand_model', 'vehicle_type', 'license_plate', 'daily_price')

@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('customer', 'start_date', 'status', 'total_price')
