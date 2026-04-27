# agency/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.http import HttpResponse
from .models import Customer, Tour, Vehicle, Reservation, Payment
from .forms import CustomerForm, TourForm, VehicleForm, ReservationForm, PaymentForm
import openpyxl

@login_required
def dashboard(request):
    agency = request.user.agency
    total_customers = Customer.objects.filter(agency=agency).count()
    total_tours = Tour.objects.filter(agency=agency).count()
    total_vehicles = Vehicle.objects.filter(agency=agency).count()
    revenue = Reservation.objects.filter(agency=agency, status__in=['PENDING', 'CONFIRMED']).aggregate(Sum('total_price'))['total_price__sum'] or 0.00
    recent_reservations = Reservation.objects.filter(agency=agency).order_by('-created_at')[:5]
    context = {
        'total_customers': total_customers,
        'total_tours': total_tours,
        'total_vehicles': total_vehicles,
        'total_revenue': revenue,
        'recent_reservations': recent_reservations,
    }
    return render(request, 'agency/dashboard.html', context)

# --- LIST VIEWS ---
@login_required
def customer_list(request):
    customers = Customer.objects.filter(agency=request.user.agency).order_by('-created_at')
    return render(request, 'agency/customer_list.html', {'customers': customers})

@login_required
def tour_list(request):
    tours = Tour.objects.filter(agency=request.user.agency).order_by('-created_at')
    return render(request, 'agency/tour_list.html', {'tours': tours})

@login_required
def vehicle_list(request):
    vehicles = Vehicle.objects.filter(agency=request.user.agency).order_by('-created_at')
    return render(request, 'agency/vehicle_list.html', {'vehicles': vehicles})

@login_required
def reservation_list(request):
    reservations = Reservation.objects.filter(agency=request.user.agency).order_by('-start_date')
    return render(request, 'agency/reservation_list.html', {'reservations': reservations})

# --- CREATE & UPDATE VIEWS ---
def generic_edit(request, form_class, model_class, list_url_name, pk=None, template_name='agency/generic_form.html'):
    agency = request.user.agency
    instance = get_object_or_404(model_class, pk=pk, agency=agency) if pk else None
    
    if request.method == 'POST':
        form = form_class(request.POST, instance=instance)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.agency = agency
            obj.save()
            return redirect(list_url_name)
    else:
        form = form_class(instance=instance)
    
    context = {
        'form': form,
        'title': f"{model_class._meta.verbose_name.title()} {'Düzenle' if pk else 'Ekle'}",
        'list_url_name': list_url_name
    }
    return render(request, template_name, context)

@login_required
def customer_edit(request, pk=None): return generic_edit(request, CustomerForm, Customer, 'customer_list', pk)

@login_required
def tour_edit(request, pk=None): return generic_edit(request, TourForm, Tour, 'tour_list', pk)

@login_required
def vehicle_edit(request, pk=None): return generic_edit(request, VehicleForm, Vehicle, 'vehicle_list', pk)

@login_required
def reservation_edit(request, pk=None): return generic_edit(request, ReservationForm, Reservation, 'reservation_list', pk)

# --- PAYMENT ---
@login_required
def add_payment(request, reservation_id):
    reservation = get_object_or_404(Reservation, pk=reservation_id, agency=request.user.agency)
    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.reservation = reservation
            payment.save()
            return redirect('reservation_list')
    else:
        # Kalan tutarı varsayılan olarak öner
        paid = reservation.payments.aggregate(Sum('amount'))['amount__sum'] or 0
        remaining = reservation.total_price - paid
        form = PaymentForm(initial={'amount': remaining})
        
    return render(request, 'agency/generic_form.html', {
        'form': form,
        'title': f"Ödeme Al: {reservation}",
        'list_url_name': 'reservation_list'
    })

# --- EXPORTS ---
@login_required
def export_tours_excel(request):
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=turlar.xlsx'
    
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Turlar"
    
    # Headers
    headers = ["Tur Adı", "Açıklama", "Fiyat", "Oluşturulma Tarihi"]
    ws.append(headers)
    
    tours = Tour.objects.filter(agency=request.user.agency)
    for tour in tours:
        ws.append([tour.name, tour.description, tour.price, tour.created_at.strftime('%Y-%m-%d')])
        
    wb.save(response)
    return response

@login_required
def export_reservations_excel(request):
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=rezervasyonlar.xlsx'
    
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Rezervasyonlar"
    
    headers = ["Müşteri", "Hizmet Türü", "Başlangıç", "Bitiş", "Durum", "Toplam Fiyat", "Ödenen", "Kalan"]
    ws.append(headers)
    
    reservations = Reservation.objects.filter(agency=request.user.agency)
    for res in reservations:
        hizmet = res.tour.name if res.tour else (res.vehicle.brand_model if res.vehicle else "-")
        paid = res.payments.aggregate(Sum('amount'))['amount__sum'] or 0
        kalan = res.total_price - paid
        ws.append([
            res.customer.full_name,
            hizmet,
            res.start_date.strftime('%Y-%m-%d'),
            res.end_date.strftime('%Y-%m-%d') if res.end_date else "-",
            res.get_status_display(),
            res.total_price,
            paid,
            kalan
        ])
        
    wb.save(response)
    return response