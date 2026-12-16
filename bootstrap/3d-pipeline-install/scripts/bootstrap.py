#!/usr/bin/env python3
"""Extract the bundled framework in a temporary folder and run its preserving installer."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project',required=True);p.add_argument('--blender');p.add_argument('--apply',action='store_true');a=p.parse_args()
    assets=Path(__file__).resolve().parents[1]/'assets'
    archive=assets/'framework.zip';expected=(assets/'framework.sha256').read_text().strip()
    if hashlib.sha256(archive.read_bytes()).hexdigest()!=expected:raise ValueError('Bundled framework checksum mismatch')
    with tempfile.TemporaryDirectory(prefix='3d-pipeline-kit-bootstrap-') as temp:
        with zipfile.ZipFile(archive) as z:
            if sum(i.file_size for i in z.infolist())>20_000_000:raise ValueError('Unexpected bundle size')
            for i in z.infolist():
                path=Path(i.filename)
                if path.is_absolute() or '..' in path.parts or '\\' in i.filename or (i.external_attr>>16)&0o170000==0o120000:raise ValueError('Unsafe bundle')
            z.extractall(temp)
        command=[sys.executable,str(Path(temp)/'install.py'),'install','--project',a.project]
        if a.blender:command+=['--blender',a.blender]
        if a.apply:command+=['--apply']
        return subprocess.call(command)
if __name__=='__main__':raise SystemExit(main())
