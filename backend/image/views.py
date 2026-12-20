from rest_framework import generics

from .models import Image
from .serializers import ImageSerializer


class ImageListView(generics.ListCreateAPIView):
    """GET lists your gallery. POST filters an image and adds it to the gallery."""

    serializer_class = ImageSerializer

    def get_queryset(self):
        return Image.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class ImageDeleteView(generics.DestroyAPIView):
    def get_queryset(self):
        # Only your own images can be found, so nobody can delete someone else's.
        return Image.objects.filter(owner=self.request.user)

    def perform_destroy(self, instance):
        file = instance.file
        instance.delete()
        file.delete(save=False)
