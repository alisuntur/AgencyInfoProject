# reservation_panel/urls.py
from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from django.views.generic import RedirectView

from django.conf import settings
from agency.views import protected_document

urlpatterns = [
    path('media/<path:document_path>', protected_document, name='protected_document'),
    path('admin/', admin.site.urls),
    path('login/', auth_views.LoginView.as_view(template_name='agency/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/login/'), name='logout'),
    path('', RedirectView.as_view(url='/login/', permanent=False)),  # Kök URL'yi login'e yönlendir
    path('agency/', include('agency.urls')),  # Acente URL'leri
]

