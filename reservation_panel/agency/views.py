# agency/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Q
from django.http import HttpResponse, FileResponse, Http404
from functools import wraps
from django.db import transaction
from django.db.models import Q as DocumentQuery
from .models import Customer, Tour, Vehicle, Reservation, Payment, Expense, UserProfile
from .forms import CustomerForm, TourForm, VehicleForm, ReservationForm, PaymentForm, ExpenseForm, UserCreateForm
import openpyxl

from django.db.models.functions import TruncMonth
import json

def agency_member(view_func):
    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        if getattr(request.user, 'profile', None) is None:
            return HttpResponse("Agency membership required.", status=403)
        return view_func(request, *args, **kwargs)
    return wrapped

@login_required
@agency_member
def protected_document(request, document_path):
    customer = Customer.objects.filter(agency=request.user.profile.agency).filter(
        DocumentQuery(identity_image=document_path) | DocumentQuery(license_image=document_path)
    ).first()
    if customer is None:
        raise Http404()
    document = customer.identity_image if customer.identity_image.name == document_path else customer.license_image
    if not document:
        raise Http404()
    try:
        stream = document.open('rb')
    except (FileNotFoundError, OSError):
        raise Http404()
    response = FileResponse(stream, as_attachment=True, filename=document.name.rsplit('/', 1)[-1], content_type='application/octet-stream')
    response['Cache-Control'] = 'private, no-store'
    return response

def admin_only(view_func):
    @wraps(view_func)
    def wrapper_func(request, *args, **kwargs):
        if getattr(getattr(request.user, 'profile', None), 'role', None) == 'ADMIN':
            return view_func(request, *args, **kwargs)
        else:
            return HttpResponse("Bu sayfaya erişim yetkiniz yok.", status=403)
    return wrapper_func

@login_required
@agency_member
def dashboard(request):
    import json
    from django.utils import timezone
    from datetime import timedelta
    agency = request.user.profile.agency
    today = timezone.now().date()
    soon = today + timedelta(days=15)

    # Temel İstatistikler
    total_customers = Customer.objects.filter(agency=agency).count()
    total_tours = Tour.objects.filter(agency=agency).count()
    total_vehicles = Vehicle.objects.filter(agency=agency).count()
    revenue = Reservation.objects.filter(agency=agency, status__in=['PENDING', 'CONFIRMED']).aggregate(Sum('total_price'))['total_price__sum'] or 0.00
    total_expenses_sum = Expense.objects.filter(agency=agency).aggregate(Sum('amount'))['amount__sum'] or 0.00
    net_profit = float(revenue) - float(total_expenses_sum)

    # Yaklaşan Bakım/Sigorta Uyarıları
    maintenance_alerts = Vehicle.objects.filter(
        agency=agency
    ).filter(
        Q(next_maintenance_date__lte=soon) | Q(insurance_expiry_date__lte=soon)
    ).order_by('next_maintenance_date')

    recent_reservations = Reservation.objects.filter(agency=agency).order_by('-created_at')[:5]
    
    # 1. Hizmet Türü Dağılımı (Pie Chart)
    tour_count = Reservation.objects.filter(agency=agency, tour__isnull=False).count()
    vehicle_count = Reservation.objects.filter(agency=agency, vehicle__isnull=False).count()
    
    # 2. Son 6 Aylık Finansal Trend (Bar Chart)
    six_months_ago = today - timedelta(days=180)
    monthly_revenue = Reservation.objects.filter(agency=agency, start_date__gte=six_months_ago).annotate(month=TruncMonth('start_date')).values('month').annotate(total=Sum('total_price')).order_by('month')
    monthly_expenses = Expense.objects.filter(agency=agency, expense_date__gte=six_months_ago).annotate(month=TruncMonth('expense_date')).values('month').annotate(total=Sum('amount')).order_by('month')

    # Verileri Birleştirme (Kronolojik ve Türkçe Sıralama)
    turkish_months = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]
    stats_dict = {}
    
    # Son 6 ayı hesapla ve Türkçe isimlerini ekle
    for i in range(5, -1, -1):
        target_date = today.replace(day=1) - timedelta(days=i*30)
        # Basitçe ay-yıl formatı oluştur (Türkçe ay ismiyle)
        m_name = turkish_months[target_date.month - 1]
        m_str = f"{m_name} {target_date.year}"
        stats_dict[m_str] = {'revenue': 0, 'expense': 0}

    for r in monthly_revenue:
        if r['month']:
            m_name = turkish_months[r['month'].month - 1]
            m_str = f"{m_name} {r['month'].year}"
            if m_str in stats_dict:
                stats_dict[m_str]['revenue'] = float(r['total'])
    
    for e in monthly_expenses:
        if e['month']:
            m_name = turkish_months[e['month'].month - 1]
            m_str = f"{m_name} {e['month'].year}"
            if m_str in stats_dict:
                stats_dict[m_str]['expense'] = float(e['total'])

    months = list(stats_dict.keys())
    revenue_data = [v['revenue'] for v in stats_dict.values()]
    expense_data = [v['expense'] for v in stats_dict.values()]

    context = {
        'total_customers': total_customers,
        'total_tours': total_tours,
        'total_vehicles': total_vehicles,
        'total_revenue': revenue,
        'total_expenses': total_expenses_sum,
        'net_profit': net_profit,
        'recent_reservations': recent_reservations,
        'maintenance_alerts': maintenance_alerts,
        'today': today,
        'soon': soon,
        'chart_labels': json.dumps(['Tur', 'Araç/ATV']),
        'chart_data': json.dumps([tour_count, vehicle_count]),
        'trend_labels': json.dumps(months),
        'revenue_trend': json.dumps(revenue_data),
        'expense_trend': json.dumps(expense_data),
    }
    return render(request, 'agency/dashboard.html', context)

# --- LIST VIEWS ---
@login_required
@agency_member
def customer_list(request):
    customers = Customer.objects.filter(agency=request.user.profile.agency).order_by('-created_at')
    return render(request, 'agency/customer_list.html', {'customers': customers})

@login_required
@agency_member
def tour_list(request):
    tours = Tour.objects.filter(agency=request.user.profile.agency).order_by('-created_at')
    return render(request, 'agency/tour_list.html', {'tours': tours})

@login_required
@agency_member
def vehicle_list(request):
    from django.utils import timezone
    from datetime import timedelta
    today = timezone.now().date()
    soon = today + timedelta(days=15)
    vehicles = Vehicle.objects.filter(agency=request.user.profile.agency).order_by('-created_at')
    return render(request, 'agency/vehicle_list.html', {
        'vehicles': vehicles,
        'today': today,
        'soon': soon
    })

@login_required
@agency_member
def reservation_list(request):
    reservations = Reservation.objects.filter(agency=request.user.profile.agency).order_by('-start_date')
    return render(request, 'agency/reservation_list.html', {'reservations': reservations})

# --- CREATE & UPDATE VIEWS ---
def generic_edit(request, form_class, model_class, list_url_name, pk=None, template_name='agency/generic_form.html'):
    agency = request.user.profile.agency
    instance = get_object_or_404(model_class, pk=pk, agency=agency) if pk else None
    
    if request.method == 'POST':
        form = form_class(request.POST, request.FILES, instance=instance, **({'agency': agency} if form_class is ReservationForm else {}))
        if form.is_valid():
            obj = form.save(commit=False)
            obj.agency = agency
            obj.save()
            return redirect(list_url_name)
    else:
        form = form_class(instance=instance, **({'agency': agency} if form_class is ReservationForm else {}))
    
    context = {
        'form': form,
        'title': f"{model_class._meta.verbose_name.title()} {'Düzenle' if pk else 'Ekle'}",
        'list_url_name': list_url_name
    }
    return render(request, template_name, context)

@login_required
@agency_member
def customer_edit(request, pk=None): return generic_edit(request, CustomerForm, Customer, 'customer_list', pk)

@login_required
@agency_member
def tour_edit(request, pk=None): return generic_edit(request, TourForm, Tour, 'tour_list', pk)

@login_required
@agency_member
def vehicle_edit(request, pk=None): return generic_edit(request, VehicleForm, Vehicle, 'vehicle_list', pk)

@login_required
@agency_member
def reservation_edit(request, pk=None): return generic_edit(request, ReservationForm, Reservation, 'reservation_list', pk)

# --- PAYMENT ---
@login_required
@agency_member
def add_payment(request, reservation_id):
    reservation = get_object_or_404(Reservation, pk=reservation_id, agency=request.user.profile.agency)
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
@agency_member
def export_tours_excel(request):
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=turlar.xlsx'
    
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Turlar"
    
    # Headers
    headers = ["Tur Adı", "Açıklama", "Fiyat", "Oluşturulma Tarihi"]
    ws.append(headers)
    
    tours = Tour.objects.filter(agency=request.user.profile.agency)
    for tour in tours:
        ws.append([tour.name, tour.description, tour.price, tour.created_at.strftime('%Y-%m-%d')])
        
    wb.save(response)
    return response

@login_required
@agency_member
def export_reservations_excel(request):
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=rezervasyonlar.xlsx'
    
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Rezervasyonlar"
    
    headers = ["Müşteri", "Hizmet Türü", "Başlangıç", "Bitiş", "Durum", "Toplam Fiyat", "Ödenen", "Kalan"]
    ws.append(headers)
    
    reservations = Reservation.objects.filter(agency=request.user.profile.agency)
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
@agency_member
def calendar_view(request):
    return render(request, 'agency/calendar.html')

@login_required
@agency_member
def api_reservations(request):
    reservations = Reservation.objects.filter(agency=request.user.profile.agency)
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
@agency_member
@admin_only
def expense_list(request):
    expenses = Expense.objects.filter(agency=request.user.profile.agency).order_by('-expense_date')
    return render(request, 'agency/expense_list.html', {'expenses': expenses})

@login_required
@agency_member
@admin_only
def expense_edit(request, pk=None): return generic_edit(request, ExpenseForm, Expense, 'expense_list', pk)

import openpyxl
from django.utils import timezone

@login_required
@agency_member
def generate_receipt_excel(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk, agency=request.user.profile.agency)
    
    paid = reservation.payments.aggregate(Sum('amount'))['amount__sum'] or 0
    kalan = float(reservation.total_price) - float(paid)

    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.title = f"Makbuz_{reservation.pk}"

    # Sütun Genişlikleri
    sheet.column_dimensions['A'].width = 30
    sheet.column_dimensions['B'].width = 20
    sheet.column_dimensions['C'].width = 20

    # Başlık
    sheet['A1'] = request.user.profile.agency.name
    sheet.merge_cells('A1:C1')
    sheet['A1'].font = openpyxl.styles.Font(bold=True, size=16)
    sheet['A1'].alignment = openpyxl.styles.Alignment(horizontal='center')

    sheet['A2'] = "Rezervasyon ve Ödeme Makbuzu"
    sheet.merge_cells('A2:C2')
    sheet['A2'].alignment = openpyxl.styles.Alignment(horizontal='center')

    # Müşteri Bilgileri
    sheet['A4'] = "Müşteri:"
    sheet['B4'] = reservation.customer.full_name
    
    sheet['A5'] = "Tarih:"
    sheet['B5'] = timezone.now().strftime("%d %m %Y")
    
    sheet['A6'] = "Rezervasyon ID:"
    sheet['B6'] = f"#{reservation.id}"

    # Tablo Başlıkları
    sheet['A8'] = "Açıklama"
    sheet['B8'] = "Başlangıç"
    sheet['C8'] = "Bitiş"
    for cell in ['A8', 'B8', 'C8']:
        sheet[cell].font = openpyxl.styles.Font(bold=True)
        sheet[cell].fill = openpyxl.styles.PatternFill(start_color="F0F0F0", end_color="F0F0F0", fill_type="solid")

    # Detaylar
    if reservation.tour:
        desc = f"Tur: {reservation.tour.name}"
    elif reservation.vehicle:
        desc = f"Araç: {reservation.vehicle.brand_model}"
    else:
        desc = "Diğer"
        
    sheet['A9'] = desc
    sheet['B9'] = reservation.start_date.strftime("%d %m %Y")
    sheet['C9'] = reservation.end_date.strftime("%d %m %Y") if reservation.end_date else "-"

    # Finansal Özet
    sheet['B11'] = "Toplam Tutar:"
    sheet['C11'] = f"{reservation.total_price} TL"
    
    sheet['B12'] = "Ödenen:"
    sheet['C12'] = f"{paid} TL"
    
    sheet['B13'] = "Kalan Bakiye:"
    sheet['C13'] = f"{kalan} TL"
    sheet['B13'].font = openpyxl.styles.Font(bold=True, color="FF0000")
    sheet['C13'].font = openpyxl.styles.Font(bold=True, color="FF0000")

    # Alt Bilgi
    sheet['A15'] = "Bizi tercih ettiginiz icin tesekkur ederiz!"
    sheet.merge_cells('A15:C15')
    sheet['A15'].alignment = openpyxl.styles.Alignment(horizontal='center')

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="makbuz_{reservation.pk}.xlsx"'
    workbook.save(response)
    
    return response

@login_required
@agency_member
@admin_only
def user_list(request):
    profiles = UserProfile.objects.filter(agency=request.user.profile.agency)
    return render(request, 'agency/user_list.html', {'profiles': profiles})

@login_required
@agency_member
@admin_only
def user_create(request):
    if request.method == 'POST':
        form = UserCreateForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                user = form.save()
                UserProfile.objects.create(user=user, agency=request.user.profile.agency, role=form.cleaned_data['role'])
            return redirect('user_list')
    else:
        form = UserCreateForm()
    
    return render(request, 'agency/generic_form.html', {
        'form': form,
        'title': "Yeni Personel Ekle",
        'list_url_name': 'user_list'
    })