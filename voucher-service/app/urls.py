from django.urls import path
from .views import ApplyVoucher, VoucherListCreate

urlpatterns = [
    path('vouchers/', VoucherListCreate.as_view()),
    path('apply-voucher/', ApplyVoucher.as_view()),
]