"""Concrete Blender capabilities, in a disposable worker only; not an acting benchmark."""
import bpy
import addon_utils
import math
import json
import traceback
from pathlib import Path
from mathutils import Vector

def reset():
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    bpy.context.scene.frame_start=1; bpy.context.scene.frame_end=24
    bpy.context.scene.frame_set(1)

def activate(obj):
    bpy.ops.object.select_all(action='DESELECT'); obj.select_set(True)
    bpy.context.view_layer.objects.active=obj

def stage(target=(0,0,1), distance=6):
    scene=bpy.context.scene
    bpy.ops.object.camera_add(location=(distance*.65,-distance, distance*.5))
    camera=bpy.context.object; camera.name='TestCamera'
    camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.lens=45; scene.camera=camera
    bpy.ops.mesh.primitive_plane_add(size=30)
    floor=bpy.context.object; floor.name='TestFloor'; floor.location.z=-.06
    bpy.ops.object.light_add(type='AREA',location=(2,-3,7))
    bpy.context.object.data.energy=1000; bpy.context.object.data.shape='DISK'; bpy.context.object.data.size=6
    scene.world.color=(.2,.2,.2)
    scene.render.engine='CYCLES'; scene.cycles.device='CPU'; scene.cycles.samples=8
    scene.cycles.use_denoising=True
    scene.render.resolution_x=640;scene.render.resolution_y=360;scene.render.resolution_percentage=100
    scene.render.fps=24

def rod_mesh(rig):
    """Rigid gray segments skinned to generated DEF bones; visible deformation evidence."""
    for bone in rig.data.bones:
        if not bone.name.startswith('DEF-'): continue
        length=(bone.tail_local-bone.head_local).length
        if length<.025: continue
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8,ring_count=4,location=(0,0,0))
        obj=bpy.context.object;obj.name='Segment_'+bone.name
        midpoint=(bone.head_local+bone.tail_local)*.5
        rotation=(bone.tail_local-bone.head_local).to_track_quat('Z','Y')
        radius=min(.065,length*.23)
        for vertex in obj.data.vertices:
            co=vertex.co;co.x*=radius;co.y*=radius;co.z*=length*.5
            vertex.co=rotation@co+midpoint
        group=obj.vertex_groups.new(name=bone.name)
        group.add(list(range(len(obj.data.vertices))),1,'REPLACE')
        modifier=obj.modifiers.new('GeneratedRig','ARMATURE');modifier.object=rig

def run(req):
    folder=Path(req['folder']);folder.mkdir(parents=True,exist_ok=True)
    tests=[]
    def test(name,fn):
        try:
            detail=fn();tests.append({'test':name,'status':'passed','details':detail})
        except Exception as exc:
            tests.append({'test':name,'status':'failed','error':str(exc),'traceback':traceback.format_exc()})
        (folder/'functional-tests.json').write_text(json.dumps(tests,indent=2))

    def rig(kind):
        reset();getattr(bpy.ops.object,'armature_'+kind+'_metarig_add')()
        meta=bpy.context.object
        bpy.ops.pose.rigify_generate()
        generated=bpy.context.object
        assert generated!=meta and len(generated.pose.bones)>50
        meta.hide_render=True;meta.hide_set(True)
        rod_mesh(generated)
        activate(generated)
        controls=list(generated.pose.bones.keys())
        (folder/(kind+'-controls.json')).write_text(json.dumps(controls))
        if kind=='basic_human':
            torso=generated.pose.bones['torso']
            feet=[generated.pose.bones['foot_ik.L'],generated.pose.bones['foot_ik.R']]
            baseline=[b.matrix.translation.copy() for b in feet]
            for frame,amount in [(1,0),(12,-.22),(24,0)]:
                torso.location.z=amount;torso.keyframe_insert('location',frame=frame)
            drift=0
            for frame in range(1,25):
                bpy.context.scene.frame_set(frame);bpy.context.view_layer.update()
                drift=max(drift,max((b.matrix.translation-p).length for b,p in zip(feet,baseline)))
            assert drift<1e-5,drift
            detail={'bones':len(controls),'stationary_foot_control_drift_m':drift,'scope':'IK control positions during torso dip; not a gait or skin-contact validation'}
        else: detail={'bones':len(controls),'scope':'quadruped generation and skinned segments; no locomotion claim'}
        bpy.context.scene.frame_set(1);stage(distance=5)
        path=folder/(kind+'.blend');bpy.ops.wm.save_as_mainfile(filepath=str(path))
        bpy.ops.wm.open_mainfile(filepath=str(path))
        assert any(o.type=='ARMATURE' and len(o.pose.bones)>50 for o in bpy.context.scene.objects)
        detail['blend']=str(path);return detail
    test('rigify_human',lambda:rig('basic_human'))
    test('rigify_quadruped',lambda:rig('basic_quadruped'))

    def environment():
        reset();bpy.ops.mesh.landscape_add(refresh=True,subdivision_x=32,subdivision_y=32,mesh_size_x=12,mesh_size_y=12)
        terrain=bpy.context.object; assert len(terrain.data.vertices)>100
        terrain.name='ANT_Terrain'; terrain.location=(6,6,-.1)
        bpy.context.scene.cursor.location=(-2,0,0)
        bpy.ops.mesh.archimesh_room();room=bpy.context.object
        assert any(o.type=='MESH' and len(o.data.vertices)>0 for o in bpy.context.scene.objects if o!=terrain)
        before=set(bpy.data.objects.keys());bpy.context.scene.cursor.location=(2,1,0)
        bpy.ops.curve.tree_add(do_update=True,levels=2,bevel=True,scale=3,showLeaves=True)
        added=set(bpy.data.objects.keys())-before;assert added
        bpy.context.view_layer.update()
        points=[o.matrix_world@Vector(c) for o in bpy.context.scene.objects if o.type in {'MESH','CURVE'} for c in o.bound_box]
        low=Vector(tuple(min(p[i] for p in points) for i in range(3)))
        high=Vector(tuple(max(p[i] for p in points) for i in range(3)))
        stage(target=(low+high)*.5,distance=max(high-low)*2.3)
        path=folder/'environment.blend';bpy.ops.wm.save_as_mainfile(filepath=str(path))
        return {'terrain_vertices':len(terrain.data.vertices),'tree_objects':sorted(added),'room_object':room.name,'blend':str(path)}
    test('terrain_architecture_tree',environment)

    def wiggle():
        reset();bpy.ops.object.armature_add();arm=bpy.context.object
        arm.name='SecondaryMotionTest'
        bpy.ops.object.mode_set(mode='EDIT')
        bone=arm.data.edit_bones[0];bone.name='Flexible';bone.head=(0,0,1);bone.tail=(1,0,1)
        bpy.ops.object.mode_set(mode='POSE')
        pb=arm.pose.bones[0];pb.wiggle.tail=True;pb.wiggle.stiff=.2
        bpy.context.scene.wiggle.enable=True;bpy.context.scene.wiggle.preroll=0
        bpy.ops.wiggle.rebuild();bpy.ops.wiggle.reset();start=pb.tail.copy()
        positions=[]
        for frame in range(1,25):
            bpy.context.scene.frame_set(frame);positions.append(list(pb.tail))
        displacement=max((Vector(p)-start).length for p in positions)
        assert displacement>.001, 'Physics produced no motion'
        result=bpy.ops.wiggle.bake();assert result=={'FINISHED'}
        assert arm.animation_data and arm.animation_data.action
        bpy.ops.object.mode_set(mode='OBJECT')
        path=folder/'wiggle.blend';bpy.ops.wm.save_as_mainfile(filepath=str(path))
        return {'displacement_m':displacement,'baked_action':arm.animation_data.action.name,'samples':positions,'blend':str(path)}
    test('wiggle_simulation_bake',wiggle)

    def interchange():
        reset();bpy.ops.mesh.primitive_cube_add(size=1);obj=bpy.context.object
        obj.name='RoundtripProp'
        obj.location.x=-1;obj.keyframe_insert('location',frame=1)
        obj.location.x=1;obj.keyframe_insert('location',frame=24)
        path=folder/'animated-prop.glb'
        bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_animations=True)
        reset();bpy.ops.import_scene.gltf(filepath=str(path))
        imported=bpy.data.objects['RoundtripProp']
        bpy.context.scene.frame_set(1);a=imported.matrix_world.translation.copy()
        bpy.context.scene.frame_set(24);b=imported.matrix_world.translation.copy()
        assert (b-a).length>1.9
        stage();bpy.ops.wm.save_as_mainfile(filepath=str(folder/'animated-prop.blend'))
        return {'translation_m':(b-a).length,'format':'glTF binary','scope':'animated object transform, not skeletal FBX'}
    test('animated_gltf_roundtrip',interchange)
    return {'tests':tests,'passed':all(t['status']=='passed' for t in tests),'folder':str(folder)}
