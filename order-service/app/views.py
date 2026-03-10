from rest_framework.views import APIView
from rest_framework.response import Response
from django.db import transaction
import requests

# Import đầy đủ Model và Serializer
from .models import Order, OrderItem
from .serializers import OrderSerializer

PAY_SERVICE_URL = "http://pay-service:8000"

# 1. Tạo đơn hàng (Kèm chi tiết mảng sách)
class CreateOrder(APIView):
    def post(self, request):
        data = request.data
        # Rút mảng items ra khỏi data chính để xử lý riêng
        items_data = data.pop('items', []) 
        
        serializer = OrderSerializer(data=data)
        if serializer.is_valid():
            try:
                # Dùng transaction: Nếu có bất kỳ lỗi nào xảy ra ở dưới, dữ liệu sẽ KHÔNG bị lưu nửa vời
                with transaction.atomic():
                    order = serializer.save()
                    
                    # Lưu từng cuốn sách vào bảng OrderItem
                    for item in items_data:
                        OrderItem.objects.create(
                            order=order,
                            book_id=item.get('book_id'),
                            quantity=item.get('quantity'),
                            price=item.get('price')
                        )
                
                # --- TÍCH HỢP PAY-SERVICE (TÙY CHỌN) ---
                # Sau khi tạo Order thành công, gọi sang Pay Service để tạo bản ghi thanh toán
                try:
                    payment_data = {
                        "order_id": order.id,
                        "customer_id": order.customer_id,
                        "amount": float(order.total_amount),
                        "payment_method": request.data.get("payment_method", "cod"), # Mặc định là COD nếu không gửi
                        "status": "Pending"
                    }
                    requests.post(f"{PAY_SERVICE_URL}/create-payment/", json=payment_data, timeout=3)
                except Exception as e:
                    print(f"Không thể kết nối Pay Service: {e}")
                    # Vẫn cho qua vì Order đã tạo thành công, lỗi này xử lý sau

                # Lấy lại data đã lưu (sẽ tự động bao gồm cả items nhờ Nested Serializer)
                return Response(OrderSerializer(order).data, status=201)

            except Exception as e:
                return Response({"error": f"Lỗi khi lưu chi tiết đơn hàng: {str(e)}"}, status=500)
                
        return Response(serializer.errors, status=400)

# 2. Lấy danh sách đơn hàng của 1 khách hàng cụ thể
class CustomerOrders(APIView):
    def get(self, request, customer_id):
        # Lấy từ mới nhất đến cũ nhất
        orders = Order.objects.filter(customer_id=customer_id).order_by('-created_at')
        return Response(OrderSerializer(orders, many=True).data, status=200)

# 3. Lấy tất cả đơn hàng (Dành cho trang Quản trị của Staff)
class AllOrders(APIView):
    def get(self, request):
        orders = Order.objects.all().order_by('-created_at')
        return Response(OrderSerializer(orders, many=True).data, status=200)

# 4. Cập nhật trạng thái đơn hàng (Khi Staff bấm nút Giao hàng)
class UpdateOrderStatus(APIView):
    def put(self, request, order_id):
        try:
            order = Order.objects.get(id=order_id)
            new_status = request.data.get('status')
            
            if new_status:
                order.status = new_status
                order.save()
                return Response({"message": "Cập nhật trạng thái thành công!", "status": order.status}, status=200)
            else:
                return Response({"error": "Thiếu dữ liệu 'status'"}, status=400)
                
        except Order.DoesNotExist:
            return Response({"error": "Không tìm thấy đơn hàng"}, status=404)