# agency/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.http import HttpResponse
from .models import Customer, Tour, Vehicle, Reservation, Payment, Expense
from .forms import CustomerForm, TourForm, VehicleForm, ReservationForm, PaymentForm, ExpenseForm
import openpyxl

from django.db.models.functions import TruncMonth
import json

@login_required
def dashboard(request):
    agency = request.user.agency
    total_customers = Customer.objects.filter(agency=agency).count()
    total_tours = Tour.objects.filter(agency=agency).count()
    total_vehicles = Vehicle.objects.filter(agency=agency).count()
    revenue = Reservation.objects.filter(agency=agency, status__in=['PENDING', 'CONFIRMED']).aggregate(Sum('total_price'))['total_price__sum'] or 0.00
    total_expenses = Expense.objects.filter(agency=agency).aggregate(Sum('amount'))['amount__sum'] or 0.00
    net_profit = float(revenue) - float(total_expenses)

    recent_reservations = Reservation.objects.filter(agency=agency).order_by('-created_at')[:5]
    
    # 1. Hizmet Türü Dağılımı (Pie Chart)
    tour_count = Reservation.objects.filter(agency=agency, tour__isnull=False).count()
    vehicle_count = Reservation.objects.filter(agency=agency, vehicle__isnull=False).count()
    
    # 2. Son Aylara Göre Rezervasyon Trendi (Bar Chart)
    monthly_stats = Reservation.objects.filter(agency=agency).annotate(month=TruncMonth('start_date')).values('month').annotate(total=Sum('total_price')).order_by('month')
    months = []
    revenues = []
    for stat in monthly_stats:
        if stat['month']:
            months.append(stat['month'].strftime('%b %Y'))
            revenues.append(float(stat['total'] or 0))

    context = {
        'total_customers': total_customers,
        'total_tours': total_tours,
        'total_vehicles': total_vehicles,
        'total_revenue': revenue,
        'total_expenses': total_expenses,
        'net_profit': net_profit,
        'recent_reservations': recent_reservations,
        'chart_labels': json.dumps(['Tur', 'Araç/ATV']),
        'chart_data': json.dumps([tour_count, vehicle_count]),
        'trend_labels': json.dumps(months),
        'trend_data': json.dumps(revenues),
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

from django.http import JsonResponse

@login_required
def calendar_view(request):
    return render(request, 'agency/calendar.html')

@login_required
def api_reservations(request):
    reservations = Reservation.objects.filter(agency=request.user.agency)
    events = []
    for res in reservations:
        if res.tour:
            title = f"{res.customer.full_name} - {res.tour.name}"
            color = '#8b5cf6' # Purple
        elif res.vehicle:
            title = f"{res.customer.full_name} - {res.vehicle.brand_model}"
            color = '#f97316' # Orange
        else:
            title = f"{res.customer.full_name} - Diğer"
            color = '#64748b' # Slate

        events.append({
            'id': res.pk,
            'title': title,
            'start': res.start_date.isoformat(),
            'end': (res.end_date.isoformat() if res.end_date else res.start_date.isoformat()),
            'color': color,
            'url': f'/agency/reservations/edit/{res.pk}/'
        })
    return JsonResponse(events, safe=False)

# --- EXPENSE VIEWS ---
@login_required
def expense_list(request):
    expenses = Expense.objects.filter(agency=request.user.agency).order_by('-expense_date')
    return render(request, 'agency/expense_list.html', {'expenses': expenses})

@login_required
def expense_edit(request, pk=None): return generic_edit(request, ExpenseForm, Expense, 'expense_list', pk)

# --- PDF RECEIPT ---
from django.template.loader import get_template
from xhtml2pdf import pisa

@login_required
def generate_receipt_pdf(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk, agency=request.user.agency)
    template_path = 'agency/receipt_pdf.html'
    
    paid = reservation.payments.aggregate(Sum('amount'))['amount__sum'] or 0
    kalan = float(reservation.total_price) - float(paid)

    context = {
        'reservation': reservation,
        'agency': request.user.agency,
        'paid': paid,
        'kalan': kalan
    }
    
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="makbuz_{reservation.pk}.pdf"'
    
    template = get_template(template_path)
    html = template.render(context)
    
    pisa_status = pisa.CreatePDF(html, dest=response)
    if pisa_status.err:
        return HttpResponse('Makbuz oluşturulurken bir hata oluştu.')
    return response