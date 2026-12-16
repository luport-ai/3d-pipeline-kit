#!/usr/bin/env python3
"""Portable Luport 3D Pipeline project installer and production helper (Python 3.11+)."""
from __future__ import annotations
import argparse
import contextlib
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import socket
import queue
import threading
import shutil
import subprocess
import sys
import tempfile
import tomllib
import urllib.request
import urllib.parse
import uuid
import zipfile
from types import SimpleNamespace

VERSION = "0.1.0"
HERE = Path(__file__).resolve().parent
SKILLS = HERE.parent.parent
DATA = "3d-pipeline-kit"
ASSETS = "Assets"
CONTENT = "Content"

def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def digest(data):
    return hashlib.sha256(data).hexdigest()

def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def write_json(path, value):
    atomic(path, (json.dumps(value, ensure_ascii=False, indent=2)+"\n").encode())

def atomic(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        f.write(data)
    os.replace(tmp, path)

def inside(root, relative):
    p = Path(relative)
    if p.is_absolute() or ".." in p.parts:
        raise ValueError(f"Expected a relative project path: {relative}")
    result = (root/p).resolve()
    if not result.is_relative_to(root.resolve()):
        raise ValueError(f"Path escapes project: {relative}")
    return result

def ident(value):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", value):
        raise ValueError("IDs must contain only letters, digits, _ and - (1–64 characters)")
    return value

@contextlib.contextmanager
def lock(root):
    p = inside(root, DATA+"/.operation.lock")
    p.parent.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        raise RuntimeError(f"Another operation holds {p}; inspect its PID before recovering a stale lock")
    try:
        with os.fdopen(fd, "w") as f:
            json.dump({"pid": os.getpid(), "at": now()}, f)
        yield
    finally:
        p.unlink()

def config(root):
    return read_json(inside(root, DATA+"/project.json"))

def blender_path(root, explicit=None):
    cfg = config(root)
    candidate = explicit or os.environ.get("PIPELINE3D_BLENDER") or cfg.get("blender") or shutil.which("blender")
    if not candidate or not Path(candidate).is_file():
        raise RuntimeError("Blender not found. Set --blender or PIPELINE3D_BLENDER to the executable")
    return str(Path(candidate).resolve())

def project_env(root):
    env = os.environ.copy()
    for key, folder in [("BLENDER_USER_CONFIG", "config"), ("BLENDER_USER_SCRIPTS", "scripts"), ("BLENDER_USER_EXTENSIONS", "extensions")]:
        path = inside(root, DATA+"/runtime/"+folder)
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    return env

def worker(root, mode, payload, blender=None, timeout=180):
    run_id = dt.datetime.now().strftime("%Y%m%d-%H%M%S")+"-"+uuid.uuid4().hex[:8]
    folder = inside(root, DATA+"/reports/runs/"+run_id)
    folder.mkdir(parents=True)
    request = folder/"request.json"
    response = folder/"result.json"
    write_json(request, {"mode":mode, "project":str(root), "output":str(response), **payload})
    command = [blender_path(root, blender), "--background", "-noaudio", "--disable-autoexec", "--python-exit-code", "1", "--python", str(HERE/"blender_worker.py"), "--", str(request)]
    with (folder/"blender.log").open("w") as log:
        try:
            proc = subprocess.run(command, env=project_env(root), stdout=log, stderr=subprocess.STDOUT, timeout=timeout)
        except subprocess.TimeoutExpired:
            write_json(response, {"ok":False,"error":"timeout", "timeout_seconds":timeout})
            raise RuntimeError(f"Blender timed out; log: {folder/'blender.log'}")
    result = read_json(response) if response.exists() else {"ok":False,"error":"No worker response"}
    result["log"] = str((folder/"blender.log").relative_to(root))
    result["process_returncode"] = proc.returncode
    if proc.returncode or not result.get("ok"):
        raise RuntimeError(json.dumps(result, ensure_ascii=False))
    return result

def install(args):
    root = Path(args.project).expanduser().resolve()
    if not root.is_dir():
        raise ValueError("Target project directory must already exist")
    old_path = inside(root, DATA+"/installation.json")
    old = read_json(old_path) if old_path.exists() else {"files":{}}
    payload = {}
    for skill in sorted(SKILLS.glob("*/SKILL.md")):
        for p in skill.parent.rglob("*"):
            if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc":
                payload[".agents/skills/"+str(p.relative_to(SKILLS))] = p.read_bytes()
    if not payload:
        raise RuntimeError("No bundled skills found")
    changes, conflicts = [], []
    for rel, data in payload.items():
        dst = inside(root, rel)
        if dst.exists() and dst.read_bytes() != data:
            if digest(dst.read_bytes()) != old["files"].get(rel):
                conflicts.append(rel)
            else:
                changes.append(rel)
        elif not dst.exists():
            changes.append(rel)
    agents = inside(root, "AGENTS.md")
    previous = agents.read_text() if agents.exists() else ""
    start, end = "<!-- 3d-pipeline-kit:start -->", "<!-- 3d-pipeline-kit:end -->"
    block = start+"\nFor Blender work, read `.agents/skills/3d-pipeline-setup/SKILL.md` and `3d-pipeline-kit/project.json`. Coordinate shots with blender-shot-coordinator; keep reusable assets in `Assets/` and production jobs in `Content/<job>/`. Preserve other project workflows.\n"+end
    if (start in previous) != (end in previous):
        conflicts.append("AGENTS.md (incomplete managed markers)")
    agents_new = re.sub(re.escape(start)+r".*?"+re.escape(end), lambda _:block, previous, flags=re.S) if start in previous and end in previous else previous.rstrip()+"\n\n"+block+"\n"
    print(json.dumps({"apply":args.apply,"project":str(root),"files_to_change":changes,"agents_changed":previous!=agents_new,"conflicts":conflicts},ensure_ascii=False,indent=2))
    if conflicts:
        raise RuntimeError("Install stopped before edits; preserve or reconcile locally changed files")
    if not args.apply:
        return
    with lock(root):
        for rel in changes:
            dst = inside(root, rel)
            if dst.exists():
                backup = inside(root, DATA+"/backups/"+uuid.uuid4().hex+"/"+rel)
                atomic(backup, dst.read_bytes())
            atomic(dst, payload[rel])
        if previous != agents_new:
            if previous:
                atomic(inside(root, DATA+"/backups/AGENTS-"+uuid.uuid4().hex+".md"), previous.encode())
            atomic(agents, agents_new.encode())
        manifest = inside(root, DATA+"/project.json")
        if not manifest.exists():
            write_json(manifest,{"schema_version":2,"package_version":VERSION,"paths":{"assets":ASSETS,"content":CONTENT},"created_at":now(),"blender":args.blender or shutil.which("blender"),"cost_policy":"free-only","defaults":{"fps":24,"resolution":[1920,1080]},"mcp":{"status":"unverified","backend":"Blender Lab"},"shots":[]})
        for folder in ["reports","runtime/downloads"]:
            inside(root, DATA+"/"+folder).mkdir(parents=True,exist_ok=True)
        for relative in [ASSETS+"/original",ASSETS+"/prepared",CONTENT]:
            inside(root,relative).mkdir(parents=True,exist_ok=True)
        content_ignore=inside(root,CONTENT+'/.gitignore')
        if not content_ignore.exists():atomic(content_ignore,b'**/cache/\n**/*.blend1\n')
        assets = inside(root, ASSETS+"/manifest.json")
        if not assets.exists():
            write_json(assets,{"schema_version":1,"path_base":"project-root","assets":[]})
        gitignore = inside(root, DATA+"/.gitignore")
        if not gitignore.exists():
            atomic(gitignore,b"runtime/\nreports/runs/\nreports/mcp-bridge.log\nreports/mcp-process.json\nbackups/\n.operation.lock\n**/cache/\n**/*.blend1\n")
        write_json(old_path,{"package_version":VERSION,"installed_at":now(),"files":{rel:digest(data) for rel,data in payload.items()}})

def doctor(args):
    root = Path(args.project).resolve()
    result = {"at":now(),"package_version":VERSION,"python":sys.version.split()[0],"ffmpeg":shutil.which("ffmpeg"),"ffprobe":shutil.which("ffprobe"),"mcp_live":"not_tested_by_cli"}
    try:
        result["blender"] = worker(root,"probe",{},args.blender)
        result["status"] = "headless_ready"
    except Exception as e:
        result.update(status="blocked",error=str(e))
    result["note"] = "Headless readiness is not a live MCP test or an animation quality test."
    write_json(inside(root,DATA+"/reports/doctor.json"),result)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if result["status"]=="blocked":
        raise RuntimeError("Doctor found a blocker")

def fetch(url, target, expected):
    if target.exists():
        if digest(target.read_bytes()) != expected:
            raise ValueError("Cached archive hash mismatch: "+str(target))
        return
    if not url.startswith("https://"):
        raise ValueError("Only HTTPS release downloads are accepted")
    request = urllib.request.Request(url,headers={"User-Agent":"Luport3DPipeline/"+VERSION})
    with urllib.request.urlopen(request,timeout=60) as response:
        data = response.read(150_000_001)
    if len(data)>150_000_000 or digest(data)!=expected:
        raise ValueError("Download exceeds limit or hash differs from pinned release")
    atomic(target,data)

def polyhaven_asset(args):
    """Download a small glTF model and its exact dependencies; never guess filenames."""
    root=Path(args.project).resolve();asset_id=ident(args.asset)
    headers={'User-Agent':'Luport3DPipeline/'+VERSION+' (local production asset client)'}
    def get(url):
        with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=60) as response:
            data=response.read(150_000_001)
        if len(data)>150_000_000:raise ValueError('Asset response too large')
        return data
    with lock(root):
        manifest_path=inside(root,ASSETS+'/manifest.json');manifest=read_json(manifest_path)
        if any(a['id']=='ph_'+asset_id for a in manifest['assets']):raise ValueError('Asset already catalogued; reuse it')
        metadata=json.loads(get('https://api.polyhaven.com/files/'+asset_id))
        entry=metadata.get('gltf',{}).get(args.resolution,{}).get('gltf')
        if not entry:raise ValueError('This asset has no glTF at the requested resolution')
        folder=inside(root,ASSETS+'/original/ph_'+asset_id)
        entries=dict(entry.get('include',{}))
        entries[Path(urllib.parse.urlparse(entry['url']).path).name]={k:v for k,v in entry.items() if k!='include'}
        if sum(e['size'] for e in entries.values())>150_000_000:raise ValueError('Asset exceeds 150 MB budget')
        files=[]
        for rel,item in entries.items():
            url=urllib.parse.urlparse(item['url'])
            if url.scheme!='https' or url.hostname!='dl.polyhaven.org':raise ValueError('Unexpected asset download host')
            target=inside(folder,rel)
            content=target.read_bytes() if target.exists() else get(item['url'])
            if len(content)!=item['size'] or hashlib.md5(content).hexdigest()!=item['md5']:raise ValueError('Asset integrity mismatch')
            if not target.exists():atomic(target,content)
            files.append({'path':str(target.relative_to(root)),'sha256':digest(content),'bytes':len(content)})
        write_json(folder/'source-api.json',metadata)
        record={'id':'ph_'+asset_id,'source':'https://polyhaven.com/a/'+asset_id,'provider':'Poly Haven','license':'CC0-1.0','license_url':'https://polyhaven.com/license','retrieved_at':now(),'resolution':args.resolution,'files':files,'prepared':[],'status':'downloaded_not_imported'}
        manifest['assets'].append(record);write_json(manifest_path,manifest)
    print(json.dumps(record,indent=2))

def addons(args):
    root = Path(args.project).resolve()
    catalog = read_json(HERE.parent/"assets/addons.lock.json")
    selected = args.ids.split(",")
    unknown = set(selected)-set(catalog["addons"])
    if unknown:
        raise ValueError("Unknown add-ons: "+str(unknown))
    items=[]
    with lock(root):
        for key in selected:
            item = dict(catalog["addons"][key],id=key)
            if item.get("url"):
                archive = inside(root,DATA+"/runtime/downloads/"+key+"-"+item["version"]+".zip")
                fetch(item["url"],archive,item["sha256"])
                item["archive"]=str(archive)
            items.append(item)
        result=worker(root,"addons",{"addons":items},args.blender,timeout=300)
        report_path=inside(root,DATA+"/reports/addons.json")
        selected_failed=any(i['status']!='enabled' for i in result['addons'])
        previous=read_json(report_path).get('addons',[]) if report_path.exists() else []
        merged={entry['id']:entry for entry in previous}
        merged.update({entry['id']:entry for entry in result['addons']})
        result['addons']=list(merged.values())
        write_json(inside(root,DATA+"/reports/addons.json"),result)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if selected_failed:
        raise RuntimeError("Some add-ons are blocked; see reports/addons.json. No compatibility guarantee.")

def new_shot(args):
    root=Path(args.project).resolve()
    job=ident(getattr(args,"job","MAIN"))
    scene,shot=ident(args.scene),ident(args.shot)
    fps=args.fps
    count=args.seconds*fps
    if fps<=0 or args.seconds<=0 or abs(count-round(count))>1e-6:
        raise ValueError("Duration × fps must be a positive whole number of frames")
    rel=f"{CONTENT}/{job}/scenes/{scene}/shots/{shot}"
    path=inside(root,rel+"/shot.json")
    with lock(root):
        if path.exists():
            raise ValueError("Shot already exists; edit its specification or create a new version")
        job_folder=inside(root,CONTENT+'/'+job)
        job_file=job_folder/'job.json'
        if not job_file.exists():
            write_json(job_file,{'schema_version':1,'job_id':job,'created_at':now(),'title':job,'status':'in_progress','shots':[]})
            atomic(job_folder/'brief.md',(f'# Auftrag {job}\n\nZiel, Referenzen, Anforderungen und Entscheidungen hier festhalten.\n').encode())
        for folder in ["workfiles","renders","reviews","cache","scripts"]:
            inside(root,rel+"/"+folder).mkdir(parents=True)
        write_json(path,{"schema_version":2,"job_id":job,"scene_id":scene,"shot_id":shot,"title":args.title or shot,"created_at":now(),"status":"draft","fps":fps,"frame_start":1,"frame_end":round(count),"resolution":config(root)["defaults"]["resolution"],"brief":args.brief or "","assets":[],"blend_file":None,"renders":[],"quality":{"technical":"pending","visual":"pending","issues":[]}})
        atomic(inside(root,rel+"/shot.md"),(f"# {scene} / {shot}\n\n{args.brief or 'Briefing noch ausarbeiten.'}\n\nFührende technische Daten: `shot.json`.\n\n## Ablauf und Kontakte\n\n## Kamera\n\n## Prüfungen und offene Punkte\n").encode())
        job_data=read_json(job_file);job_data["shots"].append(str(path.relative_to(root)));write_json(job_file,job_data)
        cfg=config(root);cfg["shots"].append(str(path.relative_to(root)));write_json(inside(root,DATA+"/project.json"),cfg)
    print(path)

def prepare_asset(args):
    root=Path(args.project).resolve()
    with lock(root):
        path=inside(root,ASSETS+'/manifest.json');manifest=read_json(path)
        asset=next(a for a in manifest['assets'] if a['id']==args.asset)
        source=next(f['path'] for f in asset['files'] if Path(f['path']).suffix in ['.gltf','.glb'])
        folder=inside(root,ASSETS+'/prepared/'+ident(args.asset));folder.mkdir(parents=True,exist_ok=True)
        prepared=folder/(args.asset+'-'+uuid.uuid4().hex[:6]+'.blend')
        result=worker(root,'prepare_asset',{'source':str(inside(root,source)),'prepared':str(prepared)},args.blender)
        asset['prepared'].append({'path':str(prepared.relative_to(root)),'sha256':digest(prepared.read_bytes()),'validation':result})
        asset['status']='imported_reopened';write_json(path,manifest)
    print(json.dumps(result,indent=2))

def import_character(args):
    """Import a character file (FBX/GLB) the user downloaded themselves; no downloading happens here."""
    root=Path(args.project).resolve();asset_id=ident(args.asset)
    source=Path(args.file).expanduser().resolve()
    if source.suffix.lower() not in ('.fbx','.glb') or not source.is_file():raise ValueError('An existing FBX or GLB file is required')
    if args.fps<=0:raise ValueError('Positive fps required')
    if not args.license.strip() or not args.provider.strip():raise ValueError('--provider and --license are required to document origin')
    with lock(root):
        manifest_path=inside(root,ASSETS+'/manifest.json');manifest=read_json(manifest_path)
        if any(a['id']==asset_id for a in manifest['assets']):raise ValueError('Asset ID already exists; preserve/reuse the original')
        original=inside(root,ASSETS+'/original/'+asset_id+'/'+source.name)
        if original.exists() and digest(original.read_bytes())!=digest(source.read_bytes()):raise ValueError('Different original already exists')
        if not original.exists():atomic(original,source.read_bytes())
        prepared=inside(root,ASSETS+'/prepared/'+asset_id+'/'+asset_id+'_v001.blend');prepared.parent.mkdir(parents=True,exist_ok=True)
        if prepared.exists():raise ValueError('Prepared file already exists; inspect previous partial import')
        result=worker(root,'import_character',{'source':str(original),'prepared':str(prepared),'fps':args.fps},args.blender)
        manifest['assets'].append({'id':asset_id,'type':'character','source':args.source_url or 'user-supplied file','provider':args.provider,'license':args.license,'license_url':args.license_url or '','retrieved_at':now(),'acquired_by':'user','files':[{'path':str(original.relative_to(root)),'sha256':digest(original.read_bytes())}],'prepared':[{'path':str(prepared.relative_to(root)),'sha256':digest(prepared.read_bytes()),'validation':result}],'character':args.character or '','clip':args.clip or '','export_settings':{'fps':args.fps,'format':source.suffix.lstrip('.').upper()},'status':'imported_reopened'})
        write_json(manifest_path,manifest)
    print(json.dumps(result,indent=2))

def shot_path(root,args):
    return inside(root,f"{CONTENT}/{ident(getattr(args,'job','MAIN'))}/scenes/{ident(args.scene)}/shots/{ident(args.shot)}/shot.json")

def package_job(args):
    root=Path(args.project).resolve();job_folder=inside(root,CONTENT+'/'+ident(args.job))
    job=read_json(job_folder/'job.json')
    with lock(root):
        assets={a['id']:a for a in read_json(inside(root,ASSETS+'/manifest.json'))['assets']}
        asset_ids=set();files={}
        for shot_rel in job['shots']:
            shot=read_json(inside(root,shot_rel));asset_ids.update(shot['assets'])
        for p in job_folder.rglob('*'):
            if p.is_file() and not any(part in ['cache','delivery'] for part in p.relative_to(job_folder).parts) and p.suffix!='.blend1':
                rel=str(p.relative_to(root));files[rel]=inside(root,rel)
        for asset_id in asset_ids:
            if asset_id not in assets:raise ValueError('Missing asset in manifest: '+asset_id)
            for kind in ['files','prepared']:
                for entry in assets[asset_id].get(kind,[]):
                    path=inside(root,entry['path'])
                    if not path.is_file():raise ValueError('Missing dependency: '+entry['path'])
                    files[entry['path']]=path
        delivery=job_folder/'delivery';delivery.mkdir(exist_ok=True)
        target=delivery/(args.job+'-'+uuid.uuid4().hex[:8]+'.zip')
        manifest={'job_id':args.job,'created_at':now(),'assets':[assets[k] for k in sorted(asset_ids)],'files':{rel:digest(p.read_bytes()) for rel,p in files.items()},'scope':'Job files and explicitly listed asset records; inspect unregistered Blender dependencies separately. Asset licenses remain applicable.'}
        with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED) as z:
            for rel,p in sorted(files.items()):z.write(p,rel)
            z.writestr('delivery-manifest.json',json.dumps(manifest,ensure_ascii=False,indent=2))
        print(target)

def render(args):
    root=Path(args.project).resolve()
    path=shot_path(root,args)
    with lock(root):
        shot=read_json(path)
        blend=inside(root,args.blend or shot.get("blend_file") or "MISSING.blend")
        if not blend.is_file() or blend.suffix!=".blend":
            raise ValueError("A saved project-local .blend is required")
        rid="v"+str(len(shot["renders"])+1).zfill(3)+"-"+uuid.uuid4().hex[:6]
        folder=path.parent/"renders"/rid
        folder.mkdir(parents=True)
        frozen={"at":now(),"shot":shot,"blend_file":str(blend.relative_to(root)),"blend_sha256":digest(blend.read_bytes()),"mode":args.mode}
        write_json(folder/"inputs.json",frozen)
        entry={"id":rid,"folder":str(folder.relative_to(root)),"status":"rendering","mode":args.mode}
        shot["renders"].append(entry);write_json(path,shot)
        try:
            result=worker(root,"render",{"blend":str(blend),"shot":shot,"folder":str(folder),"preview":args.mode=="preview"},args.blender,timeout=args.timeout)
            entry.update(status="frames_ready",report=result)
            write_json(path,shot)
            ffmpeg=shutil.which("ffmpeg")
            if not ffmpeg:
                raise RuntimeError("PNG sequence ready, but ffmpeg missing; install it and encode separately")
            output=folder/(shot["shot_id"]+".mp4")
            command=[ffmpeg,"-v","error","-nostdin","-n","-framerate",str(shot["fps"]),"-start_number",str(shot["frame_start"]),"-i",str(folder/"frames/%06d.png"),"-frames:v",str(shot["frame_end"]-shot["frame_start"]+1),"-c:v","libx264","-crf","18","-pix_fmt","yuv420p","-movflags","+faststart",str(output)]
            subprocess.run(command,check=True,timeout=args.timeout)
            entry.update(status="rendered",video=str(output.relative_to(root)),video_sha256=digest(output.read_bytes()))
            shot["blend_file"]=str(blend.relative_to(root))
            shot["quality"]["visual"]="pending"
            write_json(path,shot)
            print(output)
        except Exception as e:
            entry.update(status="failed",error=str(e));write_json(path,shot);raise

def verify(args):
    root=Path(args.project).resolve()
    path=shot_path(root,args)
    with lock(root):
        shot=read_json(path)
        if not shot["renders"]:
            raise ValueError("No render to verify")
        entry=shot["renders"][-1]
        if not entry.get("video"):
            raise ValueError("Latest render has no video")
        ffprobe=shutil.which("ffprobe")
        if not ffprobe:
            raise RuntimeError("ffprobe required for independent output validation")
        raw=subprocess.check_output([ffprobe,"-v","error","-count_frames","-show_streams","-show_format","-of","json",str(inside(root,entry["video"]))],timeout=60)
        info=json.loads(raw)
        video=next(s for s in info["streams"] if s["codec_type"]=="video")
        num,den=map(int,video["avg_frame_rate"].split("/"))
        target=read_json(inside(root,entry["folder"]+"/inputs.json"))["shot"]
        expected=target["frame_end"]-target["frame_start"]+1
        width,height=target["resolution"]
        if entry["mode"]=="preview":
            width,height=(max(2,int(v*.5)//2*2) for v in [width,height])
        checks={"fps":abs(num/den-target["fps"])<1e-6,"frames":int(video["nb_read_frames"])==expected,"resolution":[video["width"],video["height"]]==[width,height],"duration":abs(float(info["format"]["duration"])-expected/target["fps"])<=1/target["fps"],"sha256":digest(inside(root,entry["video"]).read_bytes())==entry["video_sha256"]}
        report={"at":now(),"render_id":entry["id"],"checks":checks,"technical_pass":all(checks.values()),"visual_review":"pending"}
        write_json(inside(root,entry["folder"]+"/verification.json"),report)
        entry["technical_pass"]=report["technical_pass"]
        shot["quality"]["technical"]="passed" if report["technical_pass"] else "failed"
        write_json(path,shot)
    print(json.dumps(report,indent=2))
    if not report["technical_pass"]:
        raise RuntimeError("Output did not match frozen shot requirements")

def launch(args):
    root=Path(args.project).resolve()
    command=[blender_path(root,args.blender),"--disable-autoexec"]
    if args.blend:
        command.append(str(inside(root,args.blend)))
    log=inside(root,DATA+"/reports/gui.log")
    with log.open("a") as f:
        process=subprocess.Popen(command,env=project_env(root),stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
    print(json.dumps({"pid":process.pid,"status":"launch_requested","note":"Project-isolated preferences and add-ons; verify live MCP separately"}))

def smoke_test(args):
    root=Path(args.project).resolve()
    with lock(root):
        folder=inside(root,DATA+'/reports/smoke-'+dt.datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:4])
        result=worker(root,'smoke',{'folder':str(folder)},args.blender,timeout=600)
        write_json(inside(root,DATA+'/reports/smoke-latest.json'),result)
    print(json.dumps(result,indent=2))
    if not result['passed']:raise RuntimeError('Functional tests contain failures; see smoke-latest.json')
    if args.render:
        scene_id='TEST_'+dt.datetime.now().strftime('%Y%m%d_%H%M%S')
        for number,base in enumerate(['basic_human','environment','animated-prop'],1):
            shot_args=SimpleNamespace(project=str(root),job="TESTS",scene=scene_id,shot=f'SH{number:02}',fps=24,seconds=1,title='Technical test: '+base,brief='Technischer Integrationstest; keine fertige Figurenanimation.',blender=args.blender)
            new_shot(shot_args);path=shot_path(root,shot_args)
            shot=read_json(path);shot['resolution']=[640,360];write_json(path,shot)
            blend=path.parent/'workfiles'/(shot_args.shot+'_v001.blend')
            shutil.copyfile(folder/(base+'.blend'),blend)
            shot_args.blend=str(blend.relative_to(root));shot_args.mode='preview';shot_args.timeout=600
            render(shot_args);verify(shot_args)

def blenderkit_test(args):
    root=Path(args.project).resolve()
    with lock(root):
        try:
            result=worker(root,'blenderkit_test',{},args.blender,timeout=240)
        except Exception as exc:
            write_json(inside(root,DATA+'/reports/blenderkit-latest.json'),{'status':'failed','at':now(),'error':str(exc)})
            raise
        write_json(inside(root,DATA+'/reports/blenderkit-latest.json'),result)
    print(json.dumps(result,indent=2))
    if result['status']!='passed':raise RuntimeError('BlenderKit acceptance failed; see report')


def gui_test(args):
    """Exercise a real editor operator in a separate GUI, with bounded lifetime."""
    root=Path(args.project).resolve()
    with lock(root):
        folder=inside(root,DATA+'/reports/gui-'+uuid.uuid4().hex[:12]);folder.mkdir(parents=True)
        request=folder/'request.json';write_json(request,{'folder':str(folder)})
        command=[blender_path(root,args.blender),'--disable-autoexec','--python',str(HERE/'gui_acceptance.py'),'--',str(request)]
        with (folder/'blender.log').open('w') as log:
            try:
                proc=subprocess.run(command,env=project_env(root),stdout=log,stderr=subprocess.STDOUT,timeout=90)
                report=read_json(folder/'result.json') if (folder/'result.json').exists() else {'status':'failed','error':'GUI produced no result'}
                report['process_returncode']=proc.returncode
                if proc.returncode:report['status']='failed'
            except subprocess.TimeoutExpired:
                report={'status':'failed','error':'Own GUI test exceeded 90 seconds and was stopped'}
        report['folder']=str(folder.relative_to(root));report['at']=now()
        write_json(inside(root,DATA+'/reports/gui-latest.json'),report)
    print(json.dumps(report,indent=2))
    if report['status']!='passed':raise RuntimeError('GUI acceptance failed; see gui-latest.json and Blender log')

def configure_mcp(args):
    root=Path(args.project).resolve()
    command=args.server
    if not command:
        global_config=Path(os.environ.get('CODEX_HOME',str(Path.home()/'.codex')))/'config.toml'
        data=tomllib.loads(global_config.read_text()) if global_config.exists() else {}
        for name,server in data.get('mcp_servers',{}).items():
            if name=='blender' and server.get('command'):
                command=server['command'];break
    if not command or not Path(command).is_file():
        raise RuntimeError('Blender Lab MCP executable missing; follow references/host-setup.md, then pass --server')
    port=args.port or config(root).get('mcp',{}).get('port')
    if not port:
        with socket.socket() as sock:
            sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
    if not 1024<=port<=65535: raise ValueError('Use a port between 1024 and 65535')
    with lock(root):
        path=inside(root,'.codex/config.toml')
        codex_ignore=inside(root,'.codex/.gitignore')
        codex_ignore.parent.mkdir(parents=True,exist_ok=True)
        if not codex_ignore.exists(): atomic(codex_ignore,b'# Enthaelt absolute lokale Pfade; nicht versionieren.\n*\n')
        previous=path.read_text() if path.exists() else ''
        existing=tomllib.loads(previous).get('mcp_servers',{}).get('pipeline3d')
        desired={'command':str(Path(command).resolve()),'env':{'BLENDER_MCP_HOST':'127.0.0.1','BLENDER_MCP_PORT':str(port),'BLENDER_PATH':blender_path(root)},'tool_timeout_sec':180}
        desired['env'].update({k:v for k,v in project_env(root).items() if k in ['BLENDER_USER_CONFIG','BLENDER_USER_SCRIPTS','BLENDER_USER_EXTENSIONS']})
        if existing and existing!=desired:
            raise RuntimeError('Existing pipeline3d MCP configuration differs; reconcile it explicitly')
        if not existing:
            fragment='\n[mcp_servers.pipeline3d]\ncommand = '+json.dumps(desired['command'])+'\ntool_timeout_sec = 180\n[mcp_servers.pipeline3d.env]\n'
            fragment+='\n'.join(k+' = '+json.dumps(v) for k,v in desired['env'].items())+'\n'
            tomllib.loads(previous+fragment)
            if previous: atomic(inside(root,DATA+'/backups/codex-'+uuid.uuid4().hex+'.toml'),previous.encode())
            atomic(path,(previous+fragment).encode())
        cfg=config(root)
        status=cfg.get('mcp',{}).get('status','configured_not_probed') if existing else 'configured_not_probed'
        cfg['mcp']={'status':status,'backend':'Blender Lab','server':desired['command'],'host':'127.0.0.1','port':port};write_json(inside(root,DATA+'/project.json'),cfg)
    print(json.dumps({'status':status,'config':str(path),'port':port}))

def mcp_start(args):
    root=Path(args.project).resolve();cfg=config(root)['mcp']
    if not cfg.get('port'):raise RuntimeError('Run configure-mcp first')
    host,port=cfg['host'],cfg['port']
    with socket.socket() as sock:
        if sock.connect_ex((host,port))==0:raise RuntimeError('Port in use; inspect the existing project bridge rather than starting another')
    command=[blender_path(root,args.blender),'--background','-noaudio','--online-mode','--disable-autoexec']
    if args.blend:command.append(str(inside(root,args.blend)))
    command+=['--command','blender_mcp','--host',host,'--port',str(port)]
    with inside(root,DATA+'/reports/mcp-bridge.log').open('a') as log:
        proc=subprocess.Popen(command,env=project_env(root),stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
    write_json(inside(root,DATA+'/reports/mcp-process.json'),{'pid':proc.pid,'command':command,'started_at':now(),'status':'start_requested'})
    import time
    deadline=time.monotonic()+25
    while time.monotonic()<deadline:
        if proc.poll() is not None:raise RuntimeError('Blender bridge exited; inspect reports/mcp-bridge.log')
        with socket.socket() as sock:
            sock.settimeout(.25)
            if sock.connect_ex((host,port))==0:
                print(json.dumps({'pid':proc.pid,'status':'bridge_listening','port':port}));return
        time.sleep(.1)
    proc.terminate()
    raise RuntimeError('Bridge did not become ready within 25 seconds; own process terminated')

def mcp_stop(args):
    root=Path(args.project).resolve()
    path=inside(root,DATA+'/reports/mcp-process.json');record=read_json(path)
    # Verify the recorded command against the live process, avoiding PID-reuse accidents.
    proc_path=Path('/proc')/str(record['pid'])/'cmdline'
    if not proc_path.exists():
        if sys.platform!='linux':raise RuntimeError('Automatic stop currently requires Linux process identity checks')
    else:
        actual=proc_path.read_bytes().rstrip(b'\0').decode().split('\0')
        if actual!=record['command']:raise RuntimeError('PID belongs to a different process; will not stop it')
        import signal
        os.kill(record['pid'],signal.SIGTERM)
    record['status']='stop_requested';write_json(path,record)
    cfg=config(root);cfg['mcp']['status']='stopped';write_json(inside(root,DATA+'/project.json'),cfg)
    print(json.dumps({'status':'stop_requested','pid':record['pid']}))

def mcp_probe(args):
    root=Path(args.project).resolve();cfg=config(root)['mcp']
    env=project_env(root);env.update(BLENDER_MCP_HOST=cfg['host'],BLENDER_MCP_PORT=str(cfg['port']),BLENDER_PATH=blender_path(root))
    answers=queue.Queue()
    with inside(root,DATA+'/reports/mcp-client.log').open('a') as log:
        proc=subprocess.Popen([cfg['server']],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=log,text=True,bufsize=1,env=env)
        def read():
            for line in proc.stdout:
                try:answers.put(json.loads(line))
                except json.JSONDecodeError:pass
        threading.Thread(target=read,daemon=True).start()
        def send(value):proc.stdin.write(json.dumps(value)+'\n');proc.stdin.flush()
        def call(number,method,params):
            send({'jsonrpc':'2.0','id':number,'method':method,'params':params})
            import time
            deadline=time.monotonic()+40
            while time.monotonic()<deadline:
                try:response=answers.get(timeout=max(.1,deadline-time.monotonic()))
                except queue.Empty:break
                if response.get('id')==number:
                    if 'error' in response:raise RuntimeError(str(response['error']))
                    return response['result']
            raise RuntimeError('MCP request timed out')
        try:
            init=call(1,'initialize',{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'3d-pipeline-kit-doctor','version':VERSION}})
            send({'jsonrpc':'2.0','method':'notifications/initialized'})
            listing=call(2,'tools/list',{})
            tool=next(t['name'] for t in listing['tools'] if t['name']=='execute_blender_code')
            response=call(3,'tools/call',{'name':tool,'arguments':{'code':"import bpy\nresult={'version':bpy.app.version_string,'file':bpy.data.filepath,'config':bpy.utils.user_resource('CONFIG'),'addons':list(bpy.context.preferences.addons.keys())}"}})
            if response.get('isError'):raise RuntimeError(str(response.get('content',response)))
            data=response.get('structuredContent')
            if data is None:
                data=json.loads(next(c['text'] for c in response.get('content',[]) if c.get('type')=='text'))
            if response.get('isError') or data.get('status')!='ok':raise RuntimeError(str(data))
            expected=inside(root,DATA+'/runtime/config')
            if Path(data['result']['config']).resolve()!=expected:raise RuntimeError('MCP points to the wrong Blender project profile')
            report={'at':now(),'status':'passed','codex_tool_discovery':'not_verified_by_standalone_probe','server':init.get('serverInfo'),'tool':tool,'result':data['result']}
            write_json(inside(root,DATA+'/reports/mcp-live.json'),report)
            cfg['status']='live_verified';project=config(root);project['mcp']=cfg;write_json(inside(root,DATA+'/project.json'),project)
            print(json.dumps(report,ensure_ascii=False,indent=2))
        except Exception as exc:
            write_json(inside(root,DATA+'/reports/mcp-live.json'),{'at':now(),'status':'failed','error':str(exc)})
            project=config(root);project['mcp']['status']='probe_failed';write_json(inside(root,DATA+'/project.json'),project)
            raise
        finally:
            proc.terminate()
            try:proc.wait(timeout=5)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    for name in ["install","doctor","addons","new-shot","render","verify","launch","configure-mcp","mcp-start","mcp-stop","mcp-probe","smoke-test","polyhaven-asset","prepare-asset","import-character","package-job","gui-test","blenderkit-test"]:
        p=sub.add_parser(name);p.add_argument("--project",required=True);p.add_argument("--blender")
        if name=="install": p.add_argument("--apply",action="store_true")
        if name=="addons": p.add_argument("--ids",default="rigify,node_wrangler,wiggle,mcp,antlandscape,archimesh,sapling_tree_gen,blenderkit")
        if name=="configure-mcp":p.add_argument('--server');p.add_argument('--port',type=int)
        if name=="polyhaven-asset":p.add_argument('--asset',required=True);p.add_argument('--resolution',choices=['1k','2k'],default='1k')
        if name=="prepare-asset":p.add_argument('--asset',required=True)
        if name=="import-character":
            p.add_argument('--file',required=True);p.add_argument('--asset',required=True);p.add_argument('--fps',required=True,type=int);p.add_argument('--provider',required=True);p.add_argument('--license',required=True);p.add_argument('--license-url');p.add_argument('--source-url');p.add_argument('--character');p.add_argument('--clip')
        if name=="smoke-test":p.add_argument('--render',action='store_true')
        if name=="package-job":p.add_argument('--job',required=True)
        if name in ["new-shot","render","verify"]:
            p.add_argument("--job",default="MAIN");p.add_argument("--scene",required=True);p.add_argument("--shot",required=True)
        if name=="new-shot":
            p.add_argument("--seconds",type=float,default=8);p.add_argument("--fps",type=int,default=24);p.add_argument("--title");p.add_argument("--brief")
        if name in ["render","launch","mcp-start"]: p.add_argument("--blend")
        if name=="render":
            p.add_argument("--mode",choices=["preview","final"],default="preview");p.add_argument("--timeout",type=int,default=1800)
    args=parser.parse_args()
    try:
        globals()[args.command.replace("-","_")](args)
    except Exception as e:
        print(f"ERROR: {e}",file=sys.stderr);return 1
    return 0

if __name__=="__main__":
    raise SystemExit(main())
