import shutil
import tempfile
from io import BytesIO
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, override_settings
from PIL import Image as PillowImage
from rest_framework import status
from rest_framework.test import APITestCase

from .filters import prepare_picture, run_filter_program
from .models import Image

User = get_user_model()

RED, GREEN, BLUE = (255, 0, 0), (0, 255, 0), (0, 0, 255)


def make_upload(size=(40, 30), image_format="PNG", color=RED, mode="RGB"):
    data = BytesIO()
    PillowImage.new(mode, size, color).save(data, format=image_format)
    return SimpleUploadedFile(f"photo.{image_format.lower()}", data.getvalue())


class FilterTest(SimpleTestCase):
    """Checks the C program itself, pixel by pixel."""

    def setUp(self):
        self.picture = PillowImage.new("RGB", (3, 1))
        for x, color in enumerate([RED, GREEN, BLUE]):
            self.picture.putpixel((x, 0), color)

    def pixels(self, filter_type):
        result = run_filter_program(self.picture, filter_type)
        return [result.getpixel((x, 0)) for x in range(3)]

    def test_mirror(self):
        self.assertEqual(self.pixels("mirror"), [BLUE, GREEN, RED])

    def test_grayscale(self):
        self.assertEqual(self.pixels("grayscale"), [(85, 85, 85)] * 3)

    def test_sepia(self):
        self.assertEqual(self.pixels("sepia")[0], (100, 88, 69))

    def test_blur(self):
        self.assertEqual(self.pixels("blur")[1], (85, 85, 85))

    def test_blur_large_image(self):
        """Large images used to crash the blur filter."""
        picture = PillowImage.new("RGB", (4000, 3000), RED)
        self.assertEqual(run_filter_program(picture, "blur").size, (4000, 3000))

    def test_prepare_picture(self):
        """Pictures are shrunk, and transparent areas become white."""
        upload = make_upload((2500, 1000), mode="RGBA", color=(0, 0, 0, 0))
        picture = prepare_picture(upload)
        self.assertEqual(picture.size, (2000, 800))
        self.assertEqual(picture.getpixel((0, 0)), (255, 255, 255))


class ImageAPITest(APITestCase):
    url = "/image/"

    def setUp(self):
        # Save test images in a temporary folder instead of the real media folder
        media_folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, media_folder)
        settings = override_settings(MEDIA_ROOT=media_folder)
        settings.enable()
        self.addCleanup(settings.disable)

        self.bob = User.objects.create_user("bob@example.com", "pass", username="bob")
        self.alice = User.objects.create_user("alice@example.com", "pass", username="alice")
        self.client.force_authenticate(self.bob)

    def upload(self, image=None, filter_type="sepia"):
        return self.client.post(
            self.url,
            {"image": image or make_upload(), "filter_type": filter_type},
            format="multipart",
        )

    def test_login_is_required(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(self.url).status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(self.upload().status_code, status.HTTP_401_UNAUTHORIZED)

    def test_upload_every_filter(self):
        for filter_type in Image.Filter.values:
            response = self.upload(filter_type=filter_type)
            self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
            self.assertTrue(response.data["file"].endswith(".jpg"))

        with PillowImage.open(Image.objects.first().file.path) as saved:
            self.assertEqual((saved.format, saved.size), ("JPEG", (40, 30)))

    def test_upload_supported_formats(self):
        for image_format in ["JPEG", "PNG", "WEBP", "BMP"]:
            response = self.upload(make_upload(image_format=image_format))
            self.assertEqual(response.status_code, status.HTTP_201_CREATED, image_format)

    def test_invalid_uploads_are_rejected(self):
        cut_off = make_upload((300, 300), "JPEG").read()[:-400]
        too_large = make_upload().read() + b"0" * (10 * 1024 * 1024)
        bad_files = {
            "text": b"this is not an image",
            "cut off": cut_off,
            "too large": too_large,
            "unsupported": make_upload(image_format="GIF").read(),
        }
        for name, content in bad_files.items():
            response = self.upload(SimpleUploadedFile("photo.jpg", content))
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST, name)
            self.assertIn("image", response.data, name)

        response = self.upload(filter_type="unknown")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("filter_type", response.data)
        self.assertEqual(Image.objects.count(), 0)

    def test_gallery_is_private(self):
        image_id = self.upload().data["id"]
        self.assertEqual(len(self.client.get(self.url).data), 1)

        self.client.force_authenticate(self.alice)
        self.assertEqual(self.client.get(self.url).data, [])
        response = self.client.delete(f"{self.url}{image_id}/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertTrue(Image.objects.filter(pk=image_id).exists())

    def test_delete_removes_image_and_file(self):
        image_id = self.upload().data["id"]
        path = Path(Image.objects.get(pk=image_id).file.path)
        self.assertTrue(path.exists())

        response = self.client.delete(f"{self.url}{image_id}/")

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Image.objects.exists())
        self.assertFalse(path.exists())
