from django.urls import path
from .views import CreateOrder, CustomerOrders, AllOrders, UpdateOrderStatus

urlpatterns = [
    path('create-order/', CreateOrder.as_view(), name='create_order'),
    path('orders/customer/<int:customer_id>/', CustomerOrders.as_view(), name='customer_orders'),
    path('orders-all/', AllOrders.as_view(), name='all_orders'),
    path('update-status/<int:order_id>/', UpdateOrderStatus.as_view(), name='update_order_status'),
]