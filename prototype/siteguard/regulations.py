"""Site policy selection and U.S. OSHA references."""
from .errors import Problem
NOTICE = 'Visual screening only. No OSHA compliance certification or authorization to work. A qualified site safety reviewer must verify hazards, PPE specifications, condition and fit.'
RULES = [
    {'title': '29 CFR 1926.100 — Head protection', 'url': 'https://www.osha.gov/laws-regs/regulations/standardnumber/1926/1926.100'},
    {'title': '29 CFR 1926.95 — PPE criteria and fit', 'url': 'https://www.osha.gov/laws-regs/regulations/standardnumber/1926/1926.95'},
    {'title': 'OSHA highway work zone high-visibility interpretation', 'url': 'https://www.osha.gov/laws-regs/standardinterpretations/2009-08-05'}
]
def context(d):
    if not isinstance(d, dict):
        raise Problem('Invalid request.')
    site = str(d.get('site', '')).strip()[:100] or 'Unnamed site'
    head = d.get('head', 'unknown')
    vest = d.get('vest', 'unknown')
    if head not in ['required', 'unknown', 'not_required'] or vest not in ['site', 'road', 'unknown', 'not_required']:
        raise Problem('Invalid site policy.')
    return {'site': site, 'head': head, 'vest': vest}
