"""Validate, rotate, resize and encode a photograph."""
import base64
import io
from PIL import Image, ImageOps
from .errors import Problem

def normalize_image(value):
    try:
        prefix, encoded = value.split(',', 1)
        if prefix not in ['data:image/jpeg;base64', 'data:image/png;base64', 'data:image/webp;base64']:
            raise ValueError()
        raw = base64.b64decode(encoded, validate=True)
        if len(raw) > 10_000_000:
            raise ValueError()
        with Image.open(io.BytesIO(raw)) as im:
            if im.width * im.height > 30_000_000 or im.format not in ['JPEG', 'PNG', 'WEBP']:
                raise ValueError()
            im = ImageOps.exif_transpose(im).convert('RGB')
            im.thumbnail((2048, 2048))
            out = io.BytesIO()
            im.save(out, format='JPEG', quality=90)
        return 'data:image/jpeg;base64,' + base64.b64encode(out.getvalue()).decode()
    except Exception:
        raise Problem('Upload a valid JPEG, PNG or WebP image under 10 MB (maximum 30 megapixels).')

def image_data_url(raw: bytes, mime: str):
    if len(raw) > 10_000_000:
        raise Problem('Upload a valid image under 10 MB.')
    return f'data:{mime};base64,' + base64.b64encode(raw).decode('ascii')
