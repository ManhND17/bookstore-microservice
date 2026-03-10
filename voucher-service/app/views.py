from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Voucher
from .serializers import VoucherSerializer
from decimal import Decimal

class VoucherListCreate(APIView):
    def get(self, request):
        vouchers = Voucher.objects.all()
        return Response(VoucherSerializer(vouchers, many=True).data)

    def post(self, request):
        serializer = VoucherSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)

class ApplyVoucher(APIView):
    def post(self, request):
        code = request.data.get('code', '').strip()
        try:
            order_value = Decimal(str(request.data.get('order_value', 0)))
        except:
            order_value = Decimal('0')
        
        try:
            voucher = Voucher.objects.get(code=code)
            if voucher.is_valid(order_value):
                if voucher.discount_percent > 0:
                    discount = (order_value * voucher.discount_percent) / 100
                else:
                    discount = voucher.discount_amount
                
                return Response({
                    "valid": True,
                    "discount_amount": float(discount),
                    "message": f"Áp dụng thành công! Được giảm {float(discount):,.0f} VNĐ"
                }, status=200)
            else:
                return Response({"valid": False, "message": "Mã không đủ điều kiện hoặc đã hết hạn!"}, status=200)
        except Voucher.DoesNotExist:
            return Response({"valid": False, "message": "Mã giảm giá này không tồn tại!"}, status=200)