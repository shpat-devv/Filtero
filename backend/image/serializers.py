from rest_framework import serializers

from .filters import apply_filter, prepare_picture
from .models import Image

MAX_UPLOAD_SIZE = 10 * 1024 * 1024  # 10 MB
MAX_PIXELS = 50_000_000
# MPO is a JPEG variant that many phone cameras produce
ALLOWED_FORMATS = ["JPEG", "MPO", "PNG", "WEBP", "BMP"]


class ImageSerializer(serializers.ModelSerializer):
    # The original upload. Only the filtered result is stored, in "file".
    image = serializers.ImageField(write_only=True)

    class Meta:
        model = Image
        fields = ["id", "image", "file", "filter_type", "uploaded_at"]
        read_only_fields = ["id", "file", "uploaded_at"]

    def validate_image(self, upload):
        if upload.size > MAX_UPLOAD_SIZE:
            raise serializers.ValidationError("The image is too large. The limit is 10 MB.")
        if upload.image.format not in ALLOWED_FORMATS:
            raise serializers.ValidationError("Please use a JPEG, PNG, WebP or BMP image.")
        if upload.image.width * upload.image.height > MAX_PIXELS:
            raise serializers.ValidationError("The image has too many pixels.")
        return upload

    def create(self, validated_data):
        upload = validated_data.pop("image")
        try:
            picture = prepare_picture(upload)
        except (OSError, SyntaxError, ValueError) as error:
            # Pillow raises one of these when a file is cut off or damaged
            raise serializers.ValidationError(
                {"image": ["This image is damaged and can't be read."]}
            ) from error

        file = apply_filter(picture, validated_data["filter_type"])
        return Image.objects.create(file=file, **validated_data)
