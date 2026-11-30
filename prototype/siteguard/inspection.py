"""Orchestrate consent, image validation, AI, rules and persistence."""
from .regulations import context
from .image_processing import normalize_image
from .ai_engine import detect_ppe
from .reporting import report
from .database import save
from .errors import Problem

def analyze(data):
    ctx = context(data)
    if data.get('consent') is not True:
        raise Problem('Confirm authorization to transmit the photo for AI processing.')
    image = normalize_image(data.get('image', ''))
    observations = detect_ppe(image)
    result = report(observations, ctx)
    save(result)
    return result
