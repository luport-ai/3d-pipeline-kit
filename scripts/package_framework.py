#!/usr/bin/env python3
"""Build only our framework source, never runtime profiles or third-party project assets."""
from pathlib import Path
import zipfile,hashlib
root=Path(__file__).resolve().parents[1]
files=[root/n for n in ['install.py','README.md','SETUP.md','LICENSE','.codex-plugin/plugin.json']]
for name in ['skills','docs','tests','scripts']:
 files += [p for p in (root/name).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc']
assets=root/'bootstrap/3d-pipeline-install/assets';assets.mkdir(parents=True,exist_ok=True)
archive=assets/'framework.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
 for p in sorted(files):z.write(p,str(p.relative_to(root)))
(assets/'framework.sha256').write_text(hashlib.sha256(archive.read_bytes()).hexdigest()+'\n')
output=root/'outputs/3d-pipeline-kit-0.1.0.zip';output.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(output,'w',compression=zipfile.ZIP_DEFLATED) as z:
 for p in sorted(files):z.write(p,str(p.relative_to(root)))
 for p in (root/'bootstrap').rglob('*'):
  if p.is_file() and '__pycache__' not in p.parts:z.write(p,str(p.relative_to(root)))
print(output)
