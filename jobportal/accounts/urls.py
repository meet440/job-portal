# accounts/urls.py
from django.urls import path
from .views import CustomLoginView, register
from django.contrib.auth.views import LogoutView

app_name = 'accounts'

urlpatterns = [
    path('login/', CustomLoginView.as_view(), name='login'),
    path('register/', register, name='register'),
    path('logout/', LogoutView.as_view(next_page='jobs:job_list'), name='logout'),  # Fixed
]