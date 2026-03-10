from django.db import models
from django.utils import timezone

class Voucher(models.Model):
    code = models.CharField(max_length=50, unique=True) # Mã voucher (ví dụ: GIAM20)
    discount_percent = models.IntegerField(default=0)    # Giảm theo %
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0) # Giảm thẳng tiền
    min_order_value = models.DecimalField(max_digits=10, decimal_places=2, default=0) # Đơn tối thiểu để áp dụng
    expiry_date = models.DateTimeField() # Ngày hết hạn
    is_active = models.BooleanField(default=True)

    def is_valid(self, order_value):
        # Kiểm tra voucher còn hạn, còn hoạt động và đủ điều kiện đơn hàng không
        return self.is_active and self.expiry_date > timezone.now() and order_value >= self.min_order_value

    def __str__(self):
        return self.code