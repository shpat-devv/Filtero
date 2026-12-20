from rest_framework import generics
from rest_framework.permissions import AllowAny

from .serializers import UserSerializer


class CreateUserView(generics.CreateAPIView):
    serializer_class = UserSerializer
    permission_classes = [AllowAny]
    # Ignore any old token the browser still sends
    authentication_classes = []


class UserProfileView(generics.RetrieveUpdateAPIView):
    """Lets the logged-in user view and edit their own profile."""

    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user
