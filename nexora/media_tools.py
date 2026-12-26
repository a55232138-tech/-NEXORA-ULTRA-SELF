"""Safe local media/file helpers for NEXORA ULTRA SELF."""
from __future__ import annotations

from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED


def create_qr(text: str, output: str | Path) -> Path:
    if not text.strip() or len(text) > 4000:
        raise ValueError("QR text must contain 1..4000 characters")
    try:
        import qrcode
    except ImportError as exc:
        raise RuntimeError("برای QR ابتدا نصب کن: pip install 'qrcode[pil]'") from exc
    target = Path(output).expanduser()
    target.parent.mkdir(parents=True, exist_ok=True)
    image = qrcode.make(text)
    image.save(target)
    return target


def create_zip(source: str | Path, output: str | Path) -> Path:
    src = Path(source).expanduser().resolve()
    target = Path(output).expanduser()
    if not src.exists():
        raise FileNotFoundError(src)
    target.parent.mkdir(parents=True, exist_ok=True)
    target_resolved = target.resolve()
    if src == target_resolved:
        raise ValueError("ZIP output cannot overwrite its source")
    with ZipFile(target, "w", ZIP_DEFLATED) as archive:
        if src.is_file():
            archive.write(src, arcname=src.name)
        else:
            for item in src.rglob("*"):
                if item.is_file() and item.resolve() != target_resolved:
                    archive.write(item, arcname=item.relative_to(src))
    return target


def extract_zip(archive_path: str | Path, destination: str | Path) -> Path:
    archive = Path(archive_path).expanduser()
    dest = Path(destination).expanduser().resolve()
    dest.mkdir(parents=True, exist_ok=True)
    with ZipFile(archive) as zf:
        for member in zf.infolist():
            resolved = (dest / member.filename).resolve()
            if resolved != dest and dest not in resolved.parents:
                raise ValueError("ZIP contains an unsafe path")
        zf.extractall(dest)
    return dest


def image_to_text(image_path: str | Path, language: str = "eng") -> str:
    try:
        from PIL import Image
        import pytesseract
    except ImportError as exc:
        raise RuntimeError("برای OCR نصب کن: pip install -r requirements-media.txt") from exc
    with Image.open(Path(image_path).expanduser()) as image:
        return pytesseract.image_to_string(image, lang=language).strip()
