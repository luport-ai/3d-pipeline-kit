"""Runs in a disposable Blender GUI process, never the user's connected scene."""
import bpy
import addon_utils
bpy.context.preferences.view.show_splash=False
# This test needs only Node Wrangler; avoid unrelated network/update dialogs.
if "blenderkit" in bpy.context.preferences.addons:
    addon_utils.disable("blenderkit",default_set=False)
import json
from pathlib import Path
import sys
import traceback

request=json.loads(Path(sys.argv[sys.argv.index('--')+1]).read_text())
folder=Path(request['folder'])
folder.mkdir(parents=True,exist_ok=True)

def test():
    report={'test':'node_wrangler_texture_setup','background':bpy.app.background}
    try:
        if bpy.app.background:raise RuntimeError('A real GUI is required')
        if 'node_wrangler' not in bpy.context.preferences.addons:raise RuntimeError('Node Wrangler not enabled')
        bpy.ops.mesh.primitive_cube_add()
        obj=bpy.context.object
        mat=bpy.data.materials.new('NW_Acceptance');mat.use_nodes=True
        obj.data.materials.clear();obj.data.materials.append(mat)
        nodes=mat.node_tree.nodes
        for node in nodes:node.select=False
        shader=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
        shader.select=True;nodes.active=shader
        window=bpy.context.window_manager.windows[0]
        area=next(a for a in window.screen.areas if a.type=='VIEW_3D')
        area.type='NODE_EDITOR';area.ui_type='ShaderNodeTree'
        area.spaces.active.shader_type='OBJECT'
        region=next(r for r in area.regions if r.type=='WINDOW')
        with bpy.context.temp_override(window=window,area=area,region=region):
            outcome=bpy.ops.node.nw_add_texture(add_mapping=True)
            bpy.ops.node.view_all()
        types={n.bl_idname for n in nodes}
        required={'ShaderNodeTexImage','ShaderNodeMapping','ShaderNodeTexCoord'}
        links={(l.from_node.bl_idname,l.to_node.bl_idname) for l in mat.node_tree.links}
        expected={('ShaderNodeTexCoord','ShaderNodeMapping'),('ShaderNodeMapping','ShaderNodeTexImage'),('ShaderNodeTexImage','ShaderNodeBsdfPrincipled')}
        if outcome!={'FINISHED'} or not required<=types or not expected<=links:raise RuntimeError('Texture setup nodes/links incorrect')
        bpy.ops.wm.save_as_mainfile(filepath=str(folder/'node-wrangler.blend'))
        report.update(status='passed',operator='node.nw_add_texture',nodes=sorted(types),links=sorted(links))
    except Exception as exc:
        report.update(status='failed',error=str(exc),traceback=traceback.format_exc())
    (folder/'result.json').write_text(json.dumps(report,indent=2))
    # A second timer allows the real editor to draw before capturing evidence.
    def finish():
        try:bpy.ops.screen.screenshot(filepath=str(folder/'node-wrangler.png'))
        except Exception:pass
        bpy.ops.wm.quit_blender()
    def frame_nodes():
        if report.get('status')=='passed':
            with bpy.context.temp_override(window=window,area=area,region=region):
                bpy.ops.node.view_all()
        bpy.app.timers.register(finish,first_interval=1)
    bpy.app.timers.register(frame_nodes,first_interval=1)

bpy.app.timers.register(test,first_interval=2)
