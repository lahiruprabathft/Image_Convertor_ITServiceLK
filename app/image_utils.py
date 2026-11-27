from pathlib import Path
from PIL import Image, ImageOps


def image_info(path: Path) -> tuple[int, int, str]:
    with Image.open(path) as image:
        image = ImageOps.exif_transpose(image)
        return image.width, image.height, image.format or path.suffix.lstrip(".").upper()


def human_size(size: int) -> str:
    value = float(size)
    for unit in ("B", "KB", "MB", "GB"):
        if value < 1024 or unit == "GB":
            return f"{value:.1f} {unit}" if unit != "B" else f"{int(value)} B"
        value /= 1024
    return f"{value:.1f} GB"
