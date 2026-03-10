from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Review
from .serializers import ReviewSerializer

class CreateReview(APIView):
    def post(self, request):
        serializer = ReviewSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)

class GetBookReviews(APIView):
    def get(self, request, book_id):
        # Lấy tất cả đánh giá của 1 cuốn sách, sắp xếp mới nhất lên đầu
        reviews = Review.objects.filter(book_id=book_id).order_by('-created_at')
        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data, status=200)