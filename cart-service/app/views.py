from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemSerializer
import requests

BOOK_SERVICE_URL = "http://book-service:8000"

class CartCreate(APIView):
    def post(self, request):
        serializer = CartSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)

class AddCartItem(APIView):
    def post(self, request):
        customer_id = request.data.get("customer_id")
        book_id = request.data.get("book_id")
        quantity = int(request.data.get("quantity", 1))

        # 1. Gọi sang book-service để kiểm tra sách
        try:
            r = requests.get(f"{BOOK_SERVICE_URL}/books/")
            books = r.json()
            if not any(b["id"] == book_id for b in books):
                return Response({"error": "Sách không tồn tại"}, status=404)
        except Exception:
            return Response({"error": "Không thể kết nối đến kho sách"}, status=503)
        
        # 2. Lấy giỏ hàng của khách (chưa có thì tạo mới)
        cart, created = Cart.objects.get_or_create(customer_id=customer_id)

        # 3. Thêm sách vào giỏ (nếu có rồi thì cộng dồn)
        item, item_created = CartItem.objects.get_or_create(
            cart=cart, 
            book_id=book_id,
            defaults={'quantity': quantity}
        )
        if not item_created:
            item.quantity += quantity
            item.save()

        return Response({"message": "Đã thêm sách vào giỏ hàng thành công!"}, status=200)
    


class ViewCart(APIView):
    def get(self, request, customer_id):
        try:
            cart = Cart.objects.get(customer_id=customer_id)
            items = CartItem.objects.filter(cart=cart)
            serializer = CartItemSerializer(items, many=True)
            return Response(serializer.data)
        except Cart.DoesNotExist:
            return Response([], status=200) # Nếu chưa có giỏ hàng thì trả về mảng rỗng
        
class ClearCart(APIView):
    def delete(self, request, customer_id):
        try:
            # Tìm giỏ hàng của khách
            cart = Cart.objects.get(customer_id=customer_id)
            # Xóa toàn bộ các sách (CartItem) nằm trong giỏ này
            CartItem.objects.filter(cart=cart).delete()
            return Response({"message": "Đã dọn sạch giỏ hàng!"}, status=200)
        except Cart.DoesNotExist:
            return Response({"message": "Không tìm thấy giỏ hàng"}, status=404)