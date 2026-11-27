from __future__ import annotations
from pathlib import Path
from typing import Callable
import io, re
from PIL import Image, ImageOps
import fitz

SUPPORTED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}
SUPPORTED_EXTENSIONS = SUPPORTED_IMAGE_EXTENSIONS | {".pdf"}

def safe_stem(path: Path) -> str:
    return re.sub(r'[<>:"/\\|?*]+', "_", path.stem).strip(" .") or "converted"

def open_image_frames(path: Path):
    with Image.open(path) as source:
        for index in range(getattr(source, "n_frames", 1)):
            source.seek(index)
            frame = ImageOps.exif_transpose(source.copy())
            frame.load()
            yield frame

def _flatten_for_jpeg(image: Image.Image, background: str = "#FFFFFF") -> Image.Image:
    if image.mode in ("RGBA", "LA") or (image.mode == "P" and "transparency" in image.info):
        rgba = image.convert("RGBA")
        canvas = Image.new("RGBA", rgba.size, background)
        canvas.alpha_composite(rgba)
        return canvas.convert("RGB")
    return image.convert("RGB") if image.mode != "RGB" else image

def _prepare_image(image: Image.Image, fmt: str, background: str = "#FFFFFF") -> Image.Image:
    fmt = fmt.upper()
    if fmt in ("JPG", "JPEG"): return _flatten_for_jpeg(image, background)
    if fmt == "BMP": return image.convert("RGB") if image.mode not in ("RGB", "L") else image
    if fmt == "TIFF": return image.copy()
    if fmt in ("PNG", "WEBP"): return image.copy()
    return image.copy()

def convert_image_file(source: Path, output_dir: Path, output_format: str, quality: int = 85,
                      resize_width: int | None = None, resize_height: int | None = None,
                      background: str = "#FFFFFF", progress: Callable[[str], None] | None = None) -> list[Path]:
    output_format = output_format.upper().replace("JPEG", "JPG")
    if output_format == "PDF": return images_to_pdf([source], output_dir / f"{safe_stem(source)}.pdf")
    extension = "jpg" if output_format == "JPG" else output_format.lower()
    output_dir.mkdir(parents=True, exist_ok=True)
    results = []; frames = list(open_image_frames(source))
    for index, frame in enumerate(frames, start=1):
        if resize_width or resize_height:
            w, h = frame.size
            ratio = min(resize_width / w, resize_height / h) if resize_width and resize_height else (resize_width / w if resize_width else resize_height / h)
            frame = frame.resize((max(1, round(w * ratio)), max(1, round(h * ratio))), Image.Resampling.LANCZOS)
        prepared = _prepare_image(frame, output_format, background)
        suffix = f"_page{index}" if len(frames) > 1 else ""
        destination = output_dir / f"{safe_stem(source)}{suffix}.{extension}"
        options = {}
        if output_format in ("JPG", "WEBP"):
            options["quality"] = quality
            if output_format == "JPG": options.update(optimize=True, progressive=True)
        elif output_format == "PNG": options["optimize"] = True
        elif output_format == "TIFF": options["compression"] = "tiff_adobe_deflate"
        prepared.save(destination, format="JPEG" if output_format == "JPG" else output_format, **options)
        results.append(destination)
        if progress: progress(f"Converted {destination.name}")
    return results

def pdf_to_images(source: Path, output_dir: Path, output_format: str = "PNG", dpi: int = 150,
                progress: Callable[[str], None] | None = None) -> list[Path]:
    output_format = output_format.upper().replace("JPEG", "JPG")
    if output_format == "PDF": raise ValueError("The output format must be an image format.")
    output_dir.mkdir(parents=True, exist_ok=True); doc = fitz.open(source); results=[]
    try:
        matrix = fitz.Matrix(dpi / 72, dpi / 72)
        for page_number, page in enumerate(doc, start=1):
            pix = page.get_pixmap(matrix=matrix, alpha=(output_format in ("PNG", "WEBP")))
            image = Image.frombytes("RGBA" if pix.alpha else "RGB", [pix.width, pix.height], pix.samples)
            ext = "jpg" if output_format == "JPG" else output_format.lower()
            if output_format == "JPG": image = _flatten_for_jpeg(image)
            destination = output_dir / f"{safe_stem(source)}_page{page_number}.{ext}"
            options = {"quality": 85, "optimize": True} if output_format in ("JPG", "WEBP") else {}
            image.save(destination, format="JPEG" if output_format == "JPG" else output_format, **options)
            results.append(destination)
            if progress: progress(f"Rendered page {page_number}/{len(doc)}")
    finally: doc.close()
    return results

def images_to_pdf(sources: list[Path], destination: Path) -> list[Path]:
    destination.parent.mkdir(parents=True, exist_ok=True); doc=fitz.open()
    try:
        for source in sources:
            if source.suffix.lower() == ".pdf":
                with fitz.open(source) as existing: doc.insert_pdf(existing)
                continue
            for image in open_image_frames(source):
                rgb = _flatten_for_jpeg(image); buffer=io.BytesIO(); rgb.save(buffer, format="JPEG", quality=95)
                page=doc.new_page(width=rgb.width, height=rgb.height); page.insert_image(page.rect, stream=buffer.getvalue())
        if len(doc) == 0: raise ValueError("No pages were created. Please select valid image files.")
        doc.save(destination, garbage=4, deflate=True)
    finally: doc.close()
    return [destination]

def convert_file(source: Path, output_dir: Path, output_format: str, quality: int = 85,
                resize_width: int | None = None, resize_height: int | None = None,
                background: str = "#FFFFFF", progress: Callable[[str], None] | None = None) -> list[Path]:
    if source.suffix.lower() == ".pdf":
        if output_format.upper() == "PDF": return [source]
        return pdf_to_images(source, output_dir, output_format, progress=progress)
    return convert_image_file(source, output_dir, output_format, quality, resize_width, resize_height, background, progress)
