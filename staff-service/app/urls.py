from django.urls import path
from .views import StaffLogin

urlpatterns = [
    path('staff-login/', StaffLogin.as_view()),
]