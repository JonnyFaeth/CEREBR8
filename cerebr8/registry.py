import json
from importlib.resources import files
from pathlib import Path

CATALOG = Path(__file__).resolve().parent.parent / 'data' / 'sources.json'

def sources(division=None):
    items = json.loads(CATALOG.read_text(encoding='utf-8'))
    return [s for s in items if division is None or s['division'] == division]

def validate_sources(items):
    ids = [x['id'] for x in items]
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate source ID')
    required = {'id','name','kind','division','url','license_status','provenance'}
    for item in items:
        if not required.issubset(item) or not item['url'].startswith('https://'):
            raise ValueError(f'Invalid source entry: {item}')
    return True
