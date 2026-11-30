"""Convert visual observations into a reviewable screening report."""
import uuid
import json
from datetime import datetime, timezone
from .config import MODEL, STATES
from .errors import Problem
from .regulations import NOTICE, RULES

def report(obs, ctx):
    if not isinstance(obs, dict) or obs.get('quality') not in ['adequate', 'limited', 'unusable'] or not isinstance(obs.get('workers'), list):
        raise Problem('Invalid AI output.', 502)
    workers = []
    for i, w in enumerate(obs['workers']):
        if not isinstance(w, dict) or any(w.get(k) not in STATES for k in ['helmet', 'vest']) or any(not isinstance(w.get(k), str) for k in ['location', 'notes']):
            raise Problem('Invalid AI PPE observation.', 502)
        if obs['quality'] == 'unusable':
            w = dict(w, helmet='unclear', vest='unclear')
        issues, unknown = [], []
        for item, policy in [('helmet', ctx['head']), ('vest', ctx['vest'])]:
            state = w[item]
            if state == 'unclear':
                unknown.append(f'{item}: not visually verifiable')
            if policy == 'unknown':
                unknown.append(f'{item}: requirement not established')
            if state == 'absent' and policy in ['required', 'site', 'road']:
                issues.append(f'{item}: apparent missing PPE under selected requirement')
        status = 'flag' if issues else 'review' if unknown or obs['quality'] != 'adequate' else 'observed'
        workers.append({'id': i+1, **{k: str(w[k])[:400] for k in ['location', 'helmet', 'vest', 'notes']},
                        'status': status, 'issues': issues + unknown})
    flags = sum(w['status'] == 'flag' for w in workers)
    unclear = sum(w['status'] == 'review' for w in workers)
    status = 'Potential PPE concern' if flags else 'Needs visual / policy review' if unclear or not workers or obs['quality'] != 'adequate' else 'No apparent gap in selected checks'
    return {'id': str(uuid.uuid4()), 'created': datetime.now(timezone.utc).isoformat(),
            'mode': 'ai', 'model': MODEL, 'context': ctx, 'quality': obs['quality'],
            'scene_notes': str(obs.get('scene_notes', ''))[:1500], 'workers': workers,
            'summary': {'people': len(workers), 'flags': flags, 'unclear': unclear, 'observed': len(workers)-flags-unclear},
            'status': status, 'notice': NOTICE, 'rules': RULES,
            'actions': [
                'Qualified safety personnel must review all findings and verify actual site hazards and requirements.',
                'Verify helmet markings, type/class, condition and fit in person.',
                'Verify high-visibility apparel class, condition and fit when required.',
                'If a possible missing required item is flagged, follow site safety procedures and have a supervisor resolve the concern before exposure.',
                'Retake unclear images from a safe position; never enter a hazardous area for a photo.'
            ]}

def export_json(result):
    return json.dumps(result, indent=2, ensure_ascii=False).encode('utf-8')
