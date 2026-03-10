from django.db import models

class Review(models.Model):
    book_id = models.IntegerField()        # Để biết đang đánh giá sách nào
    customer_id = models.IntegerField()    # Để biết ai đánh giá
    customer_name = models.CharField(max_length=255) # Hiện tên người đánh giá
    rating = models.IntegerField()         # Số sao (1 đến 5)
    comment = models.TextField()           # Nội dung bình luận
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Book {self.book_id} - {self.rating} sao bởi {self.customer_name}"