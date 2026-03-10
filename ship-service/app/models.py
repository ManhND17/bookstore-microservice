from django.db import models

class Shipment(models.Model):
    order_id = models.IntegerField(unique=True) # Liên kết với Order Service
    tracking_code = models.CharField(max_length=50, unique=True) # Mã vận đơn (VD: GHTK12345)
    carrier = models.CharField(max_length=100, default="Giao hàng tiêu chuẩn") # Đơn vị vận chuyển
    status = models.CharField(max_length=50, default="Chờ lấy hàng")
    shipping_fee = models.DecimalField(max_digits=10, decimal_places=2, default=30000)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Shipment {self.tracking_code} - {self.status}"