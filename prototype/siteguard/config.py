import os
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
DB = Path(os.environ.get('SITEGUARD_DB', str(ROOT / 'inspections.sqlite3')))
MAX = 15_000_000
MODEL = os.environ.get('OPENAI_MODEL', 'gpt-4.1-mini')
STATES = ['present', 'absent', 'unclear']
