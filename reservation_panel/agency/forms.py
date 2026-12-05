# agency/forms.py
from django import forms
from django.db.models import Q
from .models import Customer, Tour, Vehicle, Reservation, Payment, Expense

class TailwindModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-teal-500 focus:border-teal-500 outline-none transition-colors'

class CustomerForm(TailwindModelForm):
    class Meta:
        model = Customer
        fields = ['full_name', 'phone', 'email', 'identity_image', 'license_image', 'notes']

class TourForm(TailwindModelForm):
    class Meta:
        model = Tour
        fields = ['name', 'description', 'price']

class VehicleForm(TailwindModelForm):
    class Meta:
        model = Vehicle
        fields = ['vehicle_type', 'brand_model', 'license_plate', 'daily_price', 'next_maintenance_date', 'insurance_expiry_date']
        widgets = {
            'next_maintenance_date': forms.DateInput(attrs={'type': 'date'}),
            'insurance_expiry_date': forms.DateInput(attrs={'type': 'date'}),
        }

class ReservationForm(TailwindModelForm):
    def __init__(self, *args, agency=None, **kwargs):
        super().__init__(*args, **kwargs)
        for field, model in [('customer', Customer), ('tour', Tour), ('vehicle', Vehicle)]:
            self.fields[field].queryset = model.objects.filter(agency=agency) if agency is not None else model.objects.none()

    class Meta:
        model = Reservation
        fields = ['customer', 'tour', 'vehicle', 'start_date', 'end_date', 'total_price', 'status']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        vehicle = cleaned_data.get('vehicle')
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')

        # Çakışma kontrolü sadece Araç/ATV kiralandıysa ve onaylı/bekleyen rezervasyonlar için yapılır
        if vehicle and start_date and end_date:
            overlapping = Reservation.objects.filter(
                vehicle=vehicle,
                status__in=['PENDING', 'CONFIRMED'],
                start_date__lte=end_date,
                end_date__gte=start_date
            )
            # Eğer düzenleme (update) yapılıyorsa kendi ID'sini hariç tut
            if self.instance and self.instance.pk:
                overlapping = overlapping.exclude(pk=self.instance.pk)

            if overlapping.exists():
                raise forms.ValidationError(
                    "Bu araç belirtilen tarihler arasında zaten rezerve edilmiş. Lütfen başka bir tarih veya araç seçin."
                )
        return cleaned_data

class PaymentForm(TailwindModelForm):
    class Meta:
        model = Payment
        fields = ['amount', 'payment_method', 'notes']

class ExpenseForm(TailwindModelForm):
    class Meta:
        model = Expense
        fields = ['title', 'category', 'amount', 'expense_date', 'notes']
        widgets = {
            'expense_date': forms.DateInput(attrs={'type': 'date'}),
        }
from django.contrib.auth.models import User

from django.contrib.auth.password_validation import validate_password

class UserCreateForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput, label="Şifre")
    role = forms.ChoiceField(choices=(('ADMIN', 'Yönetici'), ('STAFF', 'Personel')), label="Rol")

    class Meta:
        model = User
        fields = ['username', 'email', 'password']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-teal-500 focus:border-teal-500 outline-none transition-colors'

    def clean_password(self):
        password = self.cleaned_data['password']
        validate_password(password, User(username=self.data.get('username', ''), email=self.data.get('email', '')))
        return password

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
        return user
