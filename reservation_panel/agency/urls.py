# agency/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    
    path('customers/', views.customer_list, name='customer_list'),
    path('customers/add/', views.customer_edit, name='customer_add'),
    path('customers/edit/<int:pk>/', views.customer_edit, name='customer_edit'),
    
    path('tours/', views.tour_list, name='tour_list'),
    path('tours/add/', views.tour_edit, name='tour_add'),
    path('tours/edit/<int:pk>/', views.tour_edit, name='tour_edit'),
    path('tours/export/', views.export_tours_excel, name='export_tours_excel'),
    
    path('vehicles/', views.vehicle_list, name='vehicle_list'),
    path('vehicles/add/', views.vehicle_edit, name='vehicle_add'),
    path('vehicles/edit/<int:pk>/', views.vehicle_edit, name='vehicle_edit'),
    
    path('reservations/', views.reservation_list, name='reservation_list'),
    path('reservations/add/', views.reservation_edit, name='reservation_add'),
    path('reservations/edit/<int:pk>/', views.reservation_edit, name='reservation_edit'),
    path('reservations/<int:reservation_id>/pay/', views.add_payment, name='add_payment'),
    path('reservations/export/', views.export_reservations_excel, name='export_reservations_excel'),
]