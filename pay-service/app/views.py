from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Payment
from .serializers import PaymentSerializer

class CreatePayment(APIView):
    def post(self, request):
        # Dùng update_or_create để nếu khách F5 lại thì không bị tạo đúp
        payment, created = Payment.objects.update_or_create(
            order_id=request.data.get('order_id'),
            defaults={
                'customer_id': request.data.get('customer_id'),
                'amount': request.data.get('amount'),
                'payment_method': request.data.get('payment_method', 'cod'),
                'status': request.data.get('status', 'Pending')
            }
        )
        return Response(PaymentSerializer(payment).data, status=201)

class PaymentInfo(APIView):
    def get(self, request, order_id):
        try:
            payment = Payment.objects.get(order_id=order_id)
            return Response(PaymentSerializer(payment).data, status=200)
        except Payment.DoesNotExist:
            return Response({"error": "Không tìm thấy thanh toán"}, status=404)