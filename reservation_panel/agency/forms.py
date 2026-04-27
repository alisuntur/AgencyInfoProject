# agency/forms.py
from django import forms
from .models import Customer, Tour, Vehicle, Reservation, Payment

class TailwindModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-teal-500 focus:border-teal-500 outline-none transition-colors'

class CustomerForm(TailwindModelForm):
    class Meta:
        model = Customer
        fields = ['full_name', 'phone', 'email', 'notes']

class TourForm(TailwindModelForm):
    class Meta:
        model = Tour
        fields = ['name', 'description', 'price']

class VehicleForm(TailwindModelForm):
    class Meta:
        model = Vehicle
        fields = ['vehicle_type', 'brand_model', 'license_plate', 'daily_price']

class ReservationForm(TailwindModelForm):
    class Meta:
        model = Reservation
        fields = ['customer', 'tour', 'vehicle', 'start_date', 'end_date', 'total_price', 'status']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
        }

class PaymentForm(TailwindModelForm):
    class Meta:
        model = Payment
        fields = ['amount', 'payment_method', 'notes']
