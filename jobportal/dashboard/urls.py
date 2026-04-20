# dashboard/urls.py
from django.urls import path
from .views import recruiter_dashboard, seeker_dashboard

app_name = 'dashboard'

urlpatterns = [
    path('', recruiter_dashboard, name='recruiter_dashboard'),   # Default
    path('seeker/', seeker_dashboard, name='seeker_dashboard'),
]