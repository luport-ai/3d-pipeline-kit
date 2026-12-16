"""Anonymous free-model download through the installed Blendkit client, then reopen."""
import bpy
import hashlib
import json
from pathlib import Path
import socket
import shutil
import time
import uuid
from pipeline3d import inside, write_json


def run(req):
    from blenderkit import client_lib, global_vars, search, utils
    root=Path(req['project'])
    prefs=bpy.context.preferences.addons['blenderkit'].preferences
    expected=root/'3d-pipeline-kit/runtime/blenderkit'
    if Path(prefs.global_dir).resolve()!=expected.resolve():
        raise RuntimeError('Re-run addons --ids blenderkit to configure project storage')
    # Never share/stop another Blender instance's client. Choose an unused port.
    for port in [62485,65425,55428,49452,35452,25152,5152]:
        with socket.socket() as sock:
            if sock.connect_ex(('127.0.0.1',port))!=0:break
    else:raise RuntimeError('All supported Blendkit client ports are occupied')
    client_lib.reorder_ports(str(port))
    global_vars.PREFS=utils.get_preferences_as_dict()
    client_lib.start_blenderkit_client()
    proc=global_vars.client_process
    try:
        deadline=time.monotonic()+15
        while time.monotonic()<deadline:
            if proc.poll() is not None:raise RuntimeError('Blendkit client exited at startup')
            with socket.socket() as sock:
                if sock.connect_ex(('127.0.0.1',port))==0:break
            time.sleep(.1)
        else:raise RuntimeError('Blendkit client startup timeout')
        url=search.query_to_url({'query':'crate','asset_type':'model','is_free':'true'},addon_version='.'.join(map(str,global_vars.VERSION[:3])),blender_version='.'.join(map(str,bpy.app.version)),page_size=20)
        response=client_lib.blocking_request(url,timeout=(2,60))
        if response.status_code!=200:raise RuntimeError('Anonymous search HTTP '+str(response.status_code)+': '+response.text[:600])
        data=response.json()
        candidates=[a for a in data['results'] if a.get('assetType')=='model' and a.get('isFree') is True and any(f.get('fileType')=='blend' and 0<f.get('fileUploadSize',0)<25_000_000 for f in a.get('files',[]))]
        if not candidates:raise RuntimeError('No free model below 25 MB in search results')
        asset=min(candidates,key=lambda a:next(f['fileUploadSize'] for f in a['files'] if f['fileType']=='blend'))
        # Explicitly empty key: this proves anonymous access, even on a logged-in profile.
        can_download,url,filename=client_lib.get_download_url(asset,str(uuid.uuid4()),'')
        if not can_download:raise RuntimeError('Free asset download denied without authentication')
        asset_id='bk_'+str(uuid.UUID(asset['assetBaseId']))
        folder=inside(root,'Assets/original/'+asset_id);folder.mkdir(parents=True,exist_ok=True)
        original=inside(root,'Assets/original/'+asset_id+'/source.blend')
        staged=Path(req['output']).parent/'download.blend'
        import requests
        payload=client_lib.ensure_minimal_data({'url':url,'filepath':str(staged),'api_key':''})
        with requests.Session() as session:
            response=session.get(client_lib.get_base_url()+'/wrappers/blocking_file_download',json=payload,timeout=(2,120),proxies=client_lib.NO_PROXIES)
            response.raise_for_status()
        size=next(f['fileUploadSize'] for f in asset['files'] if f['fileType']=='blend')
        if not staged.is_file() or staged.stat().st_size!=size:raise RuntimeError('Downloaded size differs from metadata')
        if original.exists():
            if hashlib.sha256(original.read_bytes()).digest()!=hashlib.sha256(staged.read_bytes()).digest():
                raise RuntimeError('Existing asset differs; will not overwrite it')
        else:shutil.copyfile(staged,original)
        staged.unlink()
        bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
        # Append through Blender, without executing any code embedded in the asset file.
        with bpy.data.libraries.load(str(original),link=False) as (source,target):
            target.objects=list(source.objects)
        meshes=[]
        for obj in target.objects:
            if obj:
                bpy.context.scene.collection.objects.link(obj)
                if obj.type=='MESH':meshes.append(obj)
        if not meshes:raise RuntimeError('Downloaded asset contains no mesh')
        prepared=inside(root,'Assets/prepared/'+asset_id);prepared.mkdir(parents=True,exist_ok=True)
        blend=prepared/('accepted-'+uuid.uuid4().hex[:8]+'.blend')
        bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(blend))
        for image in bpy.data.images:
            if image.source=='FILE' and (not image.packed_file or image.size[0]==0):
                raise RuntimeError('Image could not be packed/decoded: '+image.name)
        names=[o.name for o in meshes]
        bpy.ops.wm.open_mainfile(filepath=str(blend))
        if not all(name in bpy.data.objects for name in names):raise RuntimeError('Objects missing after reopening')
        record={'id':asset_id,'name':asset.get('displayName',asset.get('name')), 'provider':'BlenderKit','source':'https://www.blendkit.com/asset-gallery-detail/'+asset['assetBaseId']+'/', 'license':asset.get('license','unknown'),'license_url':'https://www.blendkit.com/docs/licenses/','retrieved_at':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'files':[{'path':str(original.relative_to(root)),'sha256':hashlib.sha256(original.read_bytes()).hexdigest()}],'prepared':[{'path':str(blend.relative_to(root)),'sha256':hashlib.sha256(blend.read_bytes()).hexdigest()}],'status':'imported_reopened'}
        manifest_path=inside(root,'Assets/manifest.json');manifest=json.loads(manifest_path.read_text())
        existing=next((a for a in manifest['assets'] if a['id']==asset_id),None)
        if existing:
            if existing['files']!=record['files']:raise RuntimeError('Asset source changed; explicit version migration required')
            existing.setdefault('prepared',[]).extend(record['prepared'])
        else:manifest['assets'].append(record)
        write_json(manifest_path,manifest)
        return {'status':'passed','anonymous':True,'client_port':port,'asset':record,'mesh_count':len(meshes),'reopened':True,'visual_review':'pending'}
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:proc.wait(timeout=5)
            except Exception:proc.kill();proc.wait()
