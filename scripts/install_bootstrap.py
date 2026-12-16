#!/usr/bin/env python3
"""Install/update the self-contained user skill, preserving local edits."""
import argparse,hashlib,json,os,shutil
from pathlib import Path
root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--user-dir',default=str(Path.home()/'.agents/skills'));p.add_argument('--apply',action='store_true');a=p.parse_args()
src=root/'bootstrap/3d-pipeline-install'
if not all((src/'assets'/name).is_file() for name in ['framework.zip','framework.sha256']):
 raise SystemExit('Build required: run python3 scripts/package_framework.py first')
target=Path(a.user_dir).expanduser().resolve()/'3d-pipeline-install'
receipt=target/'.installation.json';old=json.loads(receipt.read_text()) if receipt.exists() else {}
files={str(f.relative_to(src)):f for f in src.rglob('*') if f.is_file() and '__pycache__' not in f.parts}
checksums={rel:hashlib.sha256(f.read_bytes()).hexdigest() for rel,f in files.items()}
for rel,f in files.items():
 dest=target/rel
 if dest.is_symlink():raise RuntimeError('Refusing to overwrite a symlink: '+str(dest))
 if dest.exists():
  actual=hashlib.sha256(dest.read_bytes()).hexdigest()
  if actual not in [checksums[rel],old.get(rel)]:raise RuntimeError('Local modifications: '+str(dest))
print(json.dumps({'target':str(target),'apply':a.apply,'files':list(files)},indent=2))
if a.apply:
 for rel,f in files.items():
  dest=target/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,dest)
 receipt.write_text(json.dumps(checksums,indent=2)+'\n')
