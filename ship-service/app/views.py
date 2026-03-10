from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Shipment
from .serializers import ShipmentSerializer
import uuid

class CreateShipment(APIView):
    def post(self, request):
        order_id = request.data.get('order_id')
        # Tự động tạo mã vận đơn ngẫu nhiên (VD: SHIP-8A2B)
        tracking_code = f"SHIP-{str(uuid.uuid4())[:6].upper()}"
        
        shipment = Shipment.objects.create(
            order_id=order_id,
            tracking_code=tracking_code,
            carrier=request.data.get('carrier', 'Giao hàng tiêu chuẩn')
        )
        return Response(ShipmentSerializer(shipment).data, status=201)

class UpdateShipmentStatus(APIView):
    def put(self, request, order_id):
        try:
            shipment = Shipment.objects.get(order_id=order_id)
            shipment.status = request.data.get('status', shipment.status)
            shipment.save()
            return Response({"message": "Cập nhật vận chuyển thành công", "status": shipment.status}, status=200)
        except Shipment.DoesNotExist:
            return Response({"error": "Không tìm thấy thông tin vận chuyển"}, status=404)

class GetShipment(APIView):
    def get(self, request, order_id):
        try:
            shipment = Shipment.objects.get(order_id=order_id)
            return Response(ShipmentSerializer(shipment).data, status=200)
        except Shipment.DoesNotExist:
            return Response({"error": "Chưa có thông tin vận chuyển"}, status=404)