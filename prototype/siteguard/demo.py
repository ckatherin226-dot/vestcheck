"""Fictional sample data; never substituted for uploaded photos."""
from .regulations import context
from .reporting import report

def sample_report():
    observations = {'quality': 'adequate', 'scene_notes': 'Fictional prewritten observations; no AI call was made.',
        'workers': [
            {'location': 'Left', 'helmet': 'present', 'vest': 'present', 'notes': 'Both items illustrated.'},
            {'location': 'Center', 'helmet': 'absent', 'vest': 'present', 'notes': 'Head visibly uncovered.'},
            {'location': 'Right', 'helmet': 'present', 'vest': 'absent', 'notes': 'No high-visibility apparel illustrated.'}
        ]}
    result = report(observations, context({'site': 'Demo site – east entrance', 'head': 'required', 'vest': 'site'}))
    result.update(id='DEMO', mode='demo', model='None — fictional example')
    return result
