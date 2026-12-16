"""Parola/önbellek dosyalarını hariç tutarak Classroom teslim ZIP'ini üretir."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib
ROOT=Path(__file__).resolve().parents[1]
def allowed(p):
    return (p.is_file() and '__pycache__' not in p.parts
            and '.git' not in p.parts and '.venv' not in p.parts
            and not p.name.endswith(('.local.json','.pyc','.zip'))
            and p.name not in ['.env','MANIFEST.sha256'])
files=sorted(p for p in ROOT.rglob('*') if allowed(p))
manifest='\n'.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(ROOT).as_posix() for p in files)+'\n'
(ROOT/'MANIFEST.sha256').write_text(manifest)
target=ROOT.parent/'170524010_BerkayKeremOltuluoglu_VTYS_Proje_19.zip'
with ZipFile(target,'w',ZIP_DEFLATED,compresslevel=9) as z:
    for p in files+[ROOT/'MANIFEST.sha256']:z.write(p,p.relative_to(ROOT))
with ZipFile(target) as z:
    assert z.testzip() is None
    assert all('__pycache__' not in n and not n.endswith('.local.json') for n in z.namelist())
print(target)
print(f'{len(files)+1} dosya / {target.stat().st_size/1024/1024:.2f} MB / ZIP bütünlük kontrolü başarılı')
