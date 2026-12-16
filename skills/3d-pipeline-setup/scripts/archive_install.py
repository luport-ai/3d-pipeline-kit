"""Install immutable pinned add-on sources without overwriting local modifications."""
import hashlib
import json
from pathlib import Path
import zipfile

def install_archive(archive,target,prefix=''):
    target=Path(target)
    receipt=target/'.3d-pipeline-kit-source.json'
    archive_hash=hashlib.sha256(Path(archive).read_bytes()).hexdigest()
    if receipt.exists() and json.loads(receipt.read_text())['archive_sha256']!=archive_hash:
        raise ValueError('Add-on version change requires an explicit migration and backup: '+str(target))
    payload={}
    with zipfile.ZipFile(archive) as z:
        if sum(i.file_size for i in z.infolist())>500_000_000:raise ValueError('Expanded archive too large')
        for info in z.infolist():
            p=Path(info.filename)
            if p.is_absolute() or '..' in p.parts or '\\' in info.filename or (info.external_attr>>16)&0o170000==0o120000:
                raise ValueError('Unsafe ZIP path')
            if info.is_dir() or not info.filename.startswith(prefix):continue
            rel=info.filename[len(prefix):]
            if not rel:continue
            destination=target/rel
            if not destination.resolve().is_relative_to(target.resolve()):raise ValueError('Symlink escapes add-on directory')
            content=z.read(info)
            if destination.exists() and destination.read_bytes()!=content:
                raise ValueError('Local add-on source differs; not overwriting: '+str(destination))
            payload[rel]=content
    if not payload:raise ValueError('Archive contains no matching add-on files')
    for rel,content in payload.items():
        destination=target/rel;destination.parent.mkdir(parents=True,exist_ok=True)
        if not destination.exists():destination.write_bytes(content)
    receipt.write_text(json.dumps({'archive_sha256':archive_hash,'files':{p:hashlib.sha256(v).hexdigest() for p,v in payload.items()}},indent=2))
