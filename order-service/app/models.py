from django.db import models

class Order(models.Model):
    customer_id = models.IntegerField()
    total_amount = models.DecimalField(max_digits=12, decimal_places=2) 
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0) 
    voucher_code = models.CharField(max_length=50, null=True, blank=True) 
    address = models.CharField(max_length=255, default="")
    status = models.CharField(max_length=50, default="Chờ xác nhận")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.id}"

# [BỔ SUNG MỚI] Bảng chi tiết đơn hàng
class OrderItem(models.Model):
    # Liên kết với bảng Order (1 Order có nhiều OrderItem)
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    book_id = models.IntegerField()
    quantity = models.IntegerField()
    # Phải lưu giá tại thời điểm mua, đề phòng sau này sách tăng/giảm giá
    price = models.DecimalField(max_digits=10, decimal_places=2) 

    def __str__(self):
        return f"Item {self.book_id} of Order {self.order.id}"