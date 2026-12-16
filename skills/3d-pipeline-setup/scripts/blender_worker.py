"""Runs inside a separate Blender process; never touches the user's live scene."""
import bpy
import mathutils
import addon_utils
import hashlib
import json
from pathlib import Path
import sys
import traceback
import zipfile
import tomllib
sys.path.insert(0,str(Path(__file__).parent))
from archive_install import install_archive

def probe():
    return {"version":bpy.app.version_string,"version_tuple":list(bpy.app.version),"enabled_addons":list(bpy.context.preferences.addons.keys()),"available_addons":[m.__name__ for m in addon_utils.modules()],"config":bpy.utils.user_resource('CONFIG'),"scripts":bpy.utils.user_resource('SCRIPTS'),"extensions":bpy.utils.user_resource('EXTENSIONS')}

def safe_zip(archive):
    with zipfile.ZipFile(archive) as z:
        if sum(x.file_size for x in z.infolist())>500_000_000:
            raise ValueError('Expanded archive too large')
        for info in z.infolist():
            p=Path(info.filename)
            if p.is_absolute() or '..' in p.parts or '\\' in info.filename or (info.external_attr>>16)&0o170000==0o120000:
                raise ValueError('Unsafe ZIP member: '+info.filename)

def install_addons(req):
    addon_utils.enable('bl_pkg',default_set=True,persistent=True)
    results=[]
    for item in req['addons']:
        try:
            module=item['module']
            compatibility=item.get('compatibility',{})
            if compatibility.get('status')=='known_incompatible' and compatibility.get('blender')=='.'.join(map(str,bpy.app.version)):
                raise RuntimeError('Pinned release is known incompatible: '+compatibility['reason'])
            if item.get('archive'):
                if hashlib.sha256(Path(item['archive']).read_bytes()).hexdigest()!=item['sha256']:
                    raise ValueError('Archive checksum mismatch')
                safe_zip(item['archive'])
                if item['kind']=='extension':
                    repos=bpy.context.preferences.extensions.repos
                    repo=next((r for r in repos if r.module=='pipeline3d'),None)
                    if repo is None:
                        repo=repos.new(name='Luport 3D Pipeline Local',module='pipeline3d',custom_directory=str(Path(req['project'])/'3d-pipeline-kit/runtime/extensions/pipeline3d'))
                        repo.use_remote_url=False
                    # The UI package operator is intentionally absent in background mode.
                    # Install a validated, wheel-free extension in the local repository.
                    with zipfile.ZipFile(item['archive']) as z:
                        manifest=tomllib.loads(z.read('blender_manifest.toml').decode())
                        if manifest['id']!=module.rsplit('.',1)[-1]: raise ValueError('Extension ID mismatch')
                        if manifest.get('wheels'): raise ValueError('Extension wheels need the official extension CLI')
                        minimum=tuple(int(v) for v in manifest['blender_version_min'].split('.'))
                        if bpy.app.version<minimum: raise ValueError('Blender below extension minimum version')
                        target=Path(repo.directory)/manifest['id']
                        install_archive(item['archive'],target)
                    addon_utils.modules_refresh()
                else:
                    # Official legacy packages may have a GitHub repository folder name.
                    # Normalize only the outer folder; keep every source file unchanged.
                    target=Path(bpy.utils.user_resource('SCRIPTS'))/'addons'/module
                    prefix=item.get('strip_prefix','')
                    install_archive(item['archive'],target,prefix)
                    bpy.utils.refresh_script_paths()
                    addon_utils.modules_refresh()
            enabled=addon_utils.enable(module,default_set=True,persistent=True)
            if enabled is None or not addon_utils.check(module)[1]:
                raise RuntimeError('Module did not enable; see Blender log')
            if item['id']=='blenderkit':
                prefs=bpy.context.preferences.addons[module].preferences
                prefs.preferences_lock=True
                try:
                    # Client binaries, preferences and potential account tokens belong in runtime,
                    # never in the distributable Assets library.
                    prefs.global_dir=str(Path(req['project'])/'3d-pipeline-kit/runtime/blenderkit')
                    prefs.directory_behaviour='GLOBAL'
                    prefs.show_on_start=False
                finally:
                    prefs.preferences_lock=False
                import blenderkit.utils
                blenderkit.utils.save_prefs(prefs,bpy.context)
            results.append({'id':item['id'],'module':module,'version':item.get('version'),'status':'enabled','functional_test':'pending'})
        except Exception as e:
            traceback.print_exc()
            results.append({'id':item['id'],'module':item['module'],'status':'blocked','error':str(e)})
    bpy.ops.wm.save_userpref()
    return {'addons':results,'environment':probe()}

def render(req):
    bpy.ops.wm.open_mainfile(filepath=req['blend'])
    scene=bpy.context.scene
    if not scene.camera:
        raise ValueError('Scene has no active camera')
    missing=[]
    for image in bpy.data.images:
        if image.source=='FILE' and image.filepath and not image.packed_file and not Path(bpy.path.abspath(image.filepath,library=image.library)).exists():
            missing.append(image.filepath)
    for lib in bpy.data.libraries:
        if not Path(bpy.path.abspath(lib.filepath)).exists(): missing.append(lib.filepath)
    if missing: raise ValueError('Missing dependencies: '+str(missing))
    shot=req['shot']
    scene.render.fps=shot['fps'];scene.render.fps_base=1.0
    scene.frame_start=shot['frame_start'];scene.frame_end=shot['frame_end']
    width,height=shot['resolution']
    if req['preview']: width,height=(max(2,int(v*.5)//2*2) for v in [width,height])
    if width%2 or height%2: raise ValueError('H.264 output requires even resolution')
    scene.render.resolution_x=width;scene.render.resolution_y=height;scene.render.resolution_percentage=100
    scene.render.pixel_aspect_x=scene.render.pixel_aspect_y=1
    frames=Path(req['folder'])/'frames';frames.mkdir(parents=True)
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
    scene.render.filepath=str(frames/'######');scene.render.use_file_extension=True
    # Always capture the effective settings; do not silently replace the chosen renderer.
    settings={'engine':scene.render.engine,'resolution':[width,height],'fps':scene.render.fps,'frame_start':scene.frame_start,'frame_end':scene.frame_end,'camera':scene.camera.name}
    (Path(req['folder'])/'render-settings.json').write_text(json.dumps(settings,indent=2))
    bpy.ops.render.render(animation=True)
    expected=[frames/(f'{f:06d}.png') for f in range(scene.frame_start,scene.frame_end+1)]
    if not all(p.exists() and p.stat().st_size>0 for p in expected): raise RuntimeError('Incomplete frame sequence')
    return {'settings':settings,'frame_count':len(expected)}

def prepare_asset(req):
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    bpy.ops.import_scene.gltf(filepath=req['source'])
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    if not meshes:raise ValueError('No meshes imported')
    # Images are loaded lazily in background mode; has_data alone is not an existence check.
    missing=[i.filepath for i in bpy.data.images if i.source=='FILE' and not i.packed_file and not Path(bpy.path.abspath(i.filepath)).is_file()]
    if missing:raise ValueError('Missing image data: '+str(missing))
    details={'objects':[{'name':o.name,'vertices':len(o.data.vertices),'dimensions':list(o.dimensions)} for o in meshes], 'images':[i.name for i in bpy.data.images if i.source=='FILE']}
    bpy.ops.file.pack_all()
    for image in bpy.data.images:
        if image.source=='FILE' and (not image.packed_file or image.size[0]==0):
            raise ValueError('Image could not be packed/decoded: '+image.name)
    bpy.ops.wm.save_as_mainfile(filepath=req['prepared'])
    bpy.ops.wm.open_mainfile(filepath=req['prepared'])
    details['reopened']=True
    details['packed_images']=len([i for i in bpy.data.images if i.packed_file])
    return details

def import_character(req):
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    bpy.context.scene.render.fps=req['fps']
    bpy.context.scene.render.fps_base=1
    suffix=Path(req['source']).suffix.lower()
    if suffix=='.fbx':bpy.ops.import_scene.fbx(filepath=req['source'],use_anim=True,automatic_bone_orientation=False)
    elif suffix=='.glb':bpy.ops.import_scene.gltf(filepath=req['source'])
    else:raise ValueError('Only FBX and GLB are supported')
    bpy.context.view_layer.update()
    rigs=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    if len(rigs)!=1:raise ValueError('Expected exactly one armature for this import adapter')
    rig=rigs[0];action=rig.animation_data.action if rig.animation_data else None
    root_bone=next((b for b in rig.pose.bones if b.parent is None),None)
    hip=next((b for b in rig.pose.bones if b.name.lower().endswith('hips') or b.name.lower() in ('hips','pelvis')),root_bone)
    corners=[o.matrix_world@mathutils.Vector(c) for o in meshes for c in o.bound_box]
    dims=[max(c[i] for c in corners)-min(c[i] for c in corners) for i in range(3)] if corners else [0,0,0]
    detail={'fps':req['fps'],'bones':len(rig.pose.bones),'meshes':len(meshes),'root_bone':root_bone.name if root_bone else None,'hip_bone':hip.name if hip else None,'dimensions_m':dims,'scale_plausible':bool(corners) and 0.05<=max(dims)<=30,'up_axis_is_z':bool(corners) and dims[2]>=max(dims[0],dims[1])*0.5,'has_action':bool(action),'rig_addon_required':False}
    if action:
        start,end=[int(round(v)) for v in action.frame_range]
        samples=[]
        for frame in [start,(start+end)//2,end]:
            bpy.context.scene.frame_set(frame);bpy.context.view_layer.update()
            samples.append({'frame':frame,'hips_world':list(rig.matrix_world@hip.head) if hip else None})
        detail.update({'frame_start':start,'frame_end':end,'samples':samples})
        bpy.context.scene.frame_start=start;bpy.context.scene.frame_end=end;bpy.context.scene.frame_set(start)
    bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=req['prepared'])
    rig_name=rig.name;bpy.ops.wm.open_mainfile(filepath=req['prepared'])
    if action and not bpy.data.objects[rig_name].animation_data.action:raise ValueError('Animation missing after reload')
    detail['reopened']=True
    return detail

request=json.loads(Path(sys.argv[sys.argv.index('--')+1]).read_text())
try:
    mode=request['mode']
    if mode=='probe': result=probe()
    elif mode=='addons': result=install_addons(request)
    elif mode=='render': result=render(request)
    elif mode=='prepare_asset': result=prepare_asset(request)
    elif mode=='import_character': result=import_character(request)
    elif mode=='blenderkit_test':
        import blenderkit_acceptance
        result=blenderkit_acceptance.run(request)
    elif mode=='smoke':
        sys.path.insert(0,str(Path(__file__).parent))
        import smoke_scene
        result=smoke_scene.run(request)
    else: raise ValueError('Unknown worker mode: '+mode)
    result={'ok':True,**result}
except Exception as e:
    result={'ok':False,'error':str(e),'traceback':traceback.format_exc()}
Path(request['output']).write_text(json.dumps(result,indent=2))
if not result['ok']: raise RuntimeError(result['error'])
