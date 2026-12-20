import uuid

from django.conf import settings
from django.db import models


def image_path(instance, filename):
    """Store images under a random name, so their addresses can't be guessed."""
    return f"images/{uuid.uuid4().hex}.jpg"


class Image(models.Model):
    """A filtered image in a user's gallery."""

    class Filter(models.TextChoices):
        BLUR = "blur"
        GRAYSCALE = "grayscale"
        SEPIA = "sepia"
        MIRROR = "mirror"

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="images"
    )
    file = models.ImageField(upload_to=image_path)
    filter_type = models.CharField(max_length=20, choices=Filter.choices)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self):
        return f"{self.filter_type} image by {self.owner}"
