from django.urls import path

from .views import ImageDeleteView, ImageListView

urlpatterns = [
    path('', ImageListView.as_view(), name='image-list'),
    path('<int:pk>/', ImageDeleteView.as_view(), name='image-delete'),
]
