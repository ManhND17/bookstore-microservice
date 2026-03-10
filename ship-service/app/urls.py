from django.urls import path
from .views import CreateShipment, UpdateShipmentStatus, GetShipment

urlpatterns = [
    path('create/', CreateShipment.as_view()),
    path('update/<int:order_id>/', UpdateShipmentStatus.as_view()),
    path('info/<int:order_id>/', GetShipment.as_view()),
]