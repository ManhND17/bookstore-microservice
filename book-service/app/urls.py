from django.urls import path
from .views import BookListCreate, CategoryListCreate, PublisherListCreate, BookDetail

urlpatterns = [
    path('books/', BookListCreate.as_view()),
    path('categories/', CategoryListCreate.as_view()),
    path('publishers/', PublisherListCreate.as_view()),
    path('books/<int:pk>/', BookDetail.as_view()),
]