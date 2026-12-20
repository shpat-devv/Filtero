"""Applies filters to images using the C program in image_process/."""

import subprocess
import tempfile
from io import BytesIO
from pathlib import Path

from django.core.files.base import ContentFile
from PIL import Image as PillowImage
from PIL import ImageOps

FILTER_PROGRAM = Path(__file__).resolve().parent / "image_process" / "filter"

# The option the C program expects for each filter
FILTER_FLAGS = {
    "blur": "-b",
    "grayscale": "-g",
    "sepia": "-s",
    "mirror": "-r",
}

MAX_SIDE = 2000  # pixels


def apply_filter(picture, filter_type):
    """Filter a prepared picture and return the result as a JPEG file."""
    result = run_filter_program(picture, filter_type)

    output = BytesIO()
    result.save(output, format="JPEG", quality=90)
    return ContentFile(output.getvalue(), name="image.jpg")


def prepare_picture(uploaded_file):
    """Open an image, turn it upright, shrink it if needed and remove transparency."""
    with PillowImage.open(uploaded_file) as original:
        picture = ImageOps.exif_transpose(original)
        picture.thumbnail((MAX_SIDE, MAX_SIDE))

        if picture.has_transparency_data:
            picture = picture.convert("RGBA")
            background = PillowImage.new("RGBA", picture.size, "white")
            picture = PillowImage.alpha_composite(background, picture)

        return picture.convert("RGB")


def run_filter_program(picture, filter_type):
    """Run the C program on a picture. It reads and writes BMP files."""
    if not FILTER_PROGRAM.exists():
        raise RuntimeError("The C filter is not built. Run 'make' in image/image_process.")

    # Every request gets its own folder, so users can never receive each other's images.
    with tempfile.TemporaryDirectory() as folder:
        input_path = Path(folder) / "input.bmp"
        output_path = Path(folder) / "output.bmp"
        picture.save(input_path)

        subprocess.run(
            [FILTER_PROGRAM, FILTER_FLAGS[filter_type], input_path, output_path],
            check=True,
            capture_output=True,
            timeout=30,
        )

        with PillowImage.open(output_path) as result:
            return result.copy()
