from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .views import CreateUserView, UserProfileView

urlpatterns = [
    path('register/', CreateUserView.as_view(), name='user-register'),
    path('login/', TokenObtainPairView.as_view(), name='user-login'),
    path('refresh/', TokenRefreshView.as_view(), name='user-refresh'),
    path('me/', UserProfileView.as_view(), name='user-profile'),
]
