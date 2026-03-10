from django.urls import path
from .views import CreateReview, GetBookReviews

urlpatterns = [
    path('add/', CreateReview.as_view()),
    path('book/<int:book_id>/', GetBookReviews.as_view()),
]