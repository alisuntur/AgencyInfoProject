# agency/views.py
from django.shortcuts import render
from django.contrib.auth.decorators import login_required

@login_required
def dashboard(request):
    return render(request, 'agency/dashboard.html', {'agency': request.user.agency})