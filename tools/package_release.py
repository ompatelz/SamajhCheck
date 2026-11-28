"""Build a source archive without secrets, local databases or UI screenshots."""
from pathlib import Path
import hashlib
import json
import zipfile

ROOT=Path(__file__).resolve().parents[1]
OUTPUT=ROOT.parent/'SamajhCheck_Prototype.zip'
EXCLUDE={'__pycache__','.pytest_cache','test-results','node_modules','.git','.venv'}
files=[]
for path in ROOT.rglob('*'):
    if not path.is_file() or any(p in EXCLUDE for p in path.relative_to(ROOT).parts):
        continue
    if path.relative_to(ROOT).as_posix().startswith(('ml/data/','ml/cache/')):
        continue
    if path.name.startswith('.env') and path.name!='.env.example':
        continue
    if '.sqlite3' in path.name or path.suffix=='.log':
        continue
    files.append(path)
manifest=[{'file':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,
           'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(files)]
with zipfile.ZipFile(OUTPUT,'w',zipfile.ZIP_DEFLATED) as archive:
    for path in sorted(files):
        archive.write(path,'SamajhCheck/'+path.relative_to(ROOT).as_posix())
    archive.writestr('SamajhCheck/MANIFEST.json',json.dumps(manifest,indent=2))
with zipfile.ZipFile(OUTPUT) as archive:
    assert archive.testzip() is None
    for entry in manifest:
        data=archive.read('SamajhCheck/'+entry['file'])
        assert hashlib.sha256(data).hexdigest()==entry['sha256']
    assert 'SamajhCheck/submission/SamajhCheck_Pitch.pdf' in archive.namelist()
print(json.dumps({'archive':str(OUTPUT),'source_files':len(files),'bytes':OUTPUT.stat().st_size,
                  'sha256':hashlib.sha256(OUTPUT.read_bytes()).hexdigest(),'verified':True}))
