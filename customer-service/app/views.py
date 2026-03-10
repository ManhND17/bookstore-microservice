from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Customer
from .serializers import CustomerSerializer
import requests

CART_SERVICE_URL = "http://cart-service:8000"

class CustomerListCreate(APIView):
    def get(self, request):
        customers = Customer.objects.all()
        serializer = CustomerSerializer(customers, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = CustomerSerializer(data=request.data)
        if serializer.is_valid():
            customer = serializer.save()
            # Call cart-service
            requests.post(
                f"{CART_SERVICE_URL}/carts/",
                json={"customer_id": customer.id}
            )
            return Response(serializer.data)
        return Response(serializer.errors)
    
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Customer, Address
from .serializers import CustomerSerializer, AddressSerializer

class CustomerCreate(APIView):
    def post(self, request):
        serializer = CustomerSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)

class Login(APIView):
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')
        try:
            customer = Customer.objects.get(email=email, password=password)
            # Ghép họ và tên để trả về Gateway hiển thị lên Header
            fn = customer.full_name
            full_name_str = f"{fn.last_name} {fn.middle_name or ''} {fn.first_name}".strip()
            
            return Response({
                "id": customer.id,
                "name": full_name_str,
                "email": customer.email
            }, status=200)
        except Customer.DoesNotExist:
            return Response({"error": "Sai thông tin đăng nhập"}, status=400)

class AddAddress(APIView):
    def post(self, request, customer_id):
        try:
            customer = Customer.objects.get(id=customer_id)
        except Customer.DoesNotExist:
            return Response({"error": "Không tìm thấy khách hàng"}, status=404)
        
        serializer = AddressSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(customer=customer)
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)