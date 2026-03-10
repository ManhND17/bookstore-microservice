from django.urls import path
from .views import CreatePayment, PaymentInfo

urlpatterns = [
    path('create-payment/', CreatePayment.as_view()),
    path('payment-info/<int:order_id>/', PaymentInfo.as_view()),
]