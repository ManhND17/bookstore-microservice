from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Staff

class StaffLogin(APIView):
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        try:
            staff = Staff.objects.get(username=username, password=password)
            return Response({"id": staff.id, "name": staff.full_name, "role": staff.role}, status=200)
        except Staff.DoesNotExist:
            return Response({"error": "Sai tài khoản hoặc mật khẩu"}, status=400)