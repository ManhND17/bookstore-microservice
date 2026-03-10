from django.urls import path
from .views import CustomerCreate, Login, AddAddress

urlpatterns = [
    path('customers/', CustomerCreate.as_view()),
    path('login/', Login.as_view()),
    path('customers/<int:customer_id>/addresses/', AddAddress.as_view()),
]