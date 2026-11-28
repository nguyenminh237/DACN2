"""Lightweight validation of planning artifacts; not a backend test suite."""
from pathlib import Path
import json
import re
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parent
namespace = {'m': 'http://maven.apache.org/POM/4.0.0'}
pom = ET.parse(root / 'templates/pom.xml').getroot()
assert pom.find('m:parent/m:version', namespace).text == '3.2.3'
assert pom.find('m:properties/m:java.version', namespace).text == '21'
dependencies = pom.findall('m:dependencies/m:dependency', namespace)
coordinates = [(d.find('m:groupId', namespace).text,
                d.find('m:artifactId', namespace).text) for d in dependencies]
assert len(coordinates) == len(set(coordinates)), 'Duplicate dependencies'

examples = json.loads((root / 'contracts/examples.json').read_text(encoding='utf-8'))
overview = examples['initialOverview']
assert sum(int(w['balance']) for w in overview['wallets']) == int(overview['totals']['balance'])
assert sum(int(w['available']) for w in overview['wallets']) == int(overview['totals']['available'])
assert all(w['kind'] in ('REGULAR', 'SAVINGS') for w in overview['wallets'])
assert examples['unknownVoiceDraft']['actionType'] == 'UNKNOWN'
assert examples['unknownVoiceDraft']['status'] != 'READY'
assert examples['unknownVoiceDraft']['transaction'] is None
assert examples['unknownVoiceDraft']['transfer'] is None
assert examples['transferVoiceDraft']['actionType'] == 'TRANSFER'

broken = []
docs = [file for file in root.rglob('*.md')
        if not {'node_modules', '.npm-cache', '.git', 'target'}.intersection(file.relative_to(root).parts)]
for file in docs:
    text = file.read_text(encoding='utf-8')
    assert '\ufffd' not in text, f'Invalid Unicode in {file}'
    for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)', text):
        if link.startswith(('https://', 'http://', '#')):
            continue
        target = link.split('#')[0]
        if not (file.parent / target).exists():
            broken.append((str(file), target))
assert not broken, broken
print(f'PASS: {len(docs)} Markdown files, relative links, UTF-8, POM XML, '
      f'{len(dependencies)} unique dependencies, JSON examples and wallet totals.')
print('NOT RUN BY THIS SCRIPT: Maven/build, OpenAPI validation, TypeScript or MySQL tests. '
      'Run contracts/npm.cmd run check separately for OpenAPI and TypeScript.')
