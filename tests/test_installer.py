import importlib.util
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import zipfile
import sys

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('p3d',ROOT/'skills/3d-pipeline-setup/scripts/pipeline3d.py')
p3d=importlib.util.module_from_spec(spec);spec.loader.exec_module(p3d)

class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=Path(self.temp.name)
        (self.root/'AGENTS.md').write_text('# Existing project\nKeep this instruction.\n')
        self.args=SimpleNamespace(project=str(self.root),apply=True,blender=None)
    def tearDown(self): self.temp.cleanup()
    def test_install_reinstall_preserves_content_and_shots(self):
        p3d.install(self.args)
        p3d.new_shot(SimpleNamespace(project=str(self.root),scene='SC01',shot='SH01',fps=24,seconds=8,title=None,brief='Test'))
        shot=self.root/'Content/MAIN/scenes/SC01/shots/SH01/shot.json'
        before=shot.read_bytes()
        p3d.install(self.args)
        self.assertEqual(before,shot.read_bytes())
        self.assertEqual((self.root/'AGENTS.md').read_text().count('<!-- 3d-pipeline-kit:start -->'),1)
        self.assertIn('Keep this instruction.',(self.root/'AGENTS.md').read_text())
        self.assertEqual(json.loads(before)['frame_end'],192)
    def test_local_skill_edit_blocks_without_overwrite(self):
        p3d.install(self.args)
        path=self.root/'.agents/skills/3d-pipeline-setup/SKILL.md'
        path.write_text('user modification')
        with self.assertRaises(RuntimeError): p3d.install(self.args)
        self.assertEqual(path.read_text(),'user modification')
    def test_dry_run_does_not_write(self):
        self.args.apply=False;p3d.install(self.args)
        self.assertFalse((self.root/'3d-pipeline-kit').exists())
        self.assertFalse((self.root/'.agents').exists())
    def test_path_escape_and_symlink_rejected(self):
        with self.assertRaises(ValueError): p3d.inside(self.root,'../outside')
        with tempfile.TemporaryDirectory() as other:
            (self.root/'outside').symlink_to(other,target_is_directory=True)
            with self.assertRaises(ValueError): p3d.inside(self.root,'outside/file')
    def test_duplicate_shot_and_invalid_duration(self):
        p3d.install(self.args)
        args=SimpleNamespace(project=str(self.root),scene='SC01',shot='SH01',fps=24,seconds=8,title=None,brief='')
        p3d.new_shot(args)
        with self.assertRaises(ValueError):p3d.new_shot(args)
        args.shot='SH02';args.seconds=.01
        with self.assertRaises(ValueError):p3d.new_shot(args)
        self.assertEqual(len(p3d.config(self.root)['shots']),1)
    def test_previous_optional_failure_does_not_fail_selected_addon(self):
        p3d.install(self.args)
        report=self.root/'3d-pipeline-kit/reports/addons.json'
        p3d.write_json(report,{'addons':[{'id':'rokoko','status':'blocked'}]})
        args=SimpleNamespace(project=str(self.root),ids='rigify',blender=None)
        with patch.object(p3d,'worker',return_value={'addons':[{'id':'rigify','status':'enabled'}]}):
            p3d.addons(args)
        entries={a['id']:a['status'] for a in p3d.read_json(report)['addons']}
        self.assertEqual(entries,{'rokoko':'blocked','rigify':'enabled'})
        with patch.object(p3d,'worker',return_value={'addons':[{'id':'rigify','status':'blocked'}]}):
            with self.assertRaises(RuntimeError):p3d.addons(args)

    def test_blenderkit_failed_retest_replaces_stale_pass(self):
        p3d.install(self.args)
        report=self.root/'3d-pipeline-kit/reports/blenderkit-latest.json'
        p3d.write_json(report,{'status':'passed'})
        with patch.object(p3d,'worker',side_effect=RuntimeError('offline')):
            with self.assertRaises(RuntimeError):p3d.blenderkit_test(self.args)
        self.assertEqual(p3d.read_json(report)['status'],'failed')

    def test_lock_excludes_concurrent_operations(self):
        with p3d.lock(self.root):
            with self.assertRaises(RuntimeError):
                with p3d.lock(self.root): pass

    def test_addon_source_is_preserved_and_unsafe_archive_rejected(self):
        spec=importlib.util.spec_from_file_location('archives',ROOT/'skills/3d-pipeline-setup/scripts/archive_install.py')
        archives=importlib.util.module_from_spec(spec);spec.loader.exec_module(archives)
        archive=self.root/'addon.zip';target=self.root/'installed'
        with zipfile.ZipFile(archive,'w') as z:z.writestr('addon/__init__.py','original')
        archives.install_archive(archive,target,'addon/')
        (target/'__init__.py').write_text('local changes')
        with self.assertRaises(ValueError):archives.install_archive(archive,target,'addon/')
        self.assertEqual((target/'__init__.py').read_text(),'local changes')
        unsafe=self.root/'unsafe.zip'
        with zipfile.ZipFile(unsafe,'w') as z:z.writestr('../escaped.py','bad')
        with self.assertRaises(ValueError):archives.install_archive(unsafe,self.root/'other')
        self.assertFalse((self.root/'escaped.py').exists())

    def test_mcp_config_preserves_other_server_and_detects_conflict(self):
        p3d.install(self.args)
        cfg=p3d.config(self.root);cfg['blender']=sys.executable;p3d.write_json(self.root/'3d-pipeline-kit/project.json',cfg)
        path=self.root/'.codex/config.toml';path.parent.mkdir()
        original='[mcp_servers.other]\ncommand = "keep-this"\n'
        path.write_text(original)
        args=SimpleNamespace(project=str(self.root),server=sys.executable,port=19988)
        p3d.configure_mcp(args)
        self.assertTrue(path.read_text().startswith(original))
        first=path.read_bytes();p3d.configure_mcp(args);self.assertEqual(first,path.read_bytes())
        args.port=19989
        with self.assertRaises(RuntimeError):p3d.configure_mcp(args)
        self.assertEqual(first,path.read_bytes())

    def test_jobs_are_isolated_and_delivery_includes_registered_assets(self):
        p3d.install(self.args)
        for job in ['JOB_A','JOB_B']:
            args=SimpleNamespace(project=str(self.root),job=job,scene='SC01',shot='SH01',fps=24,seconds=1,title=None,brief='')
            p3d.new_shot(args)
        a=self.root/'Content/JOB_A/scenes/SC01/shots/SH01/shot.json'
        b=self.root/'Content/JOB_B/scenes/SC01/shots/SH01/shot.json'
        self.assertTrue(a.exists() and b.exists())
        original=self.root/'Assets/original/prop/model.txt';original.parent.mkdir(parents=True);original.write_text('test asset')
        p3d.write_json(self.root/'Assets/manifest.json',{'assets':[{'id':'prop','files':[{'path':str(original.relative_to(self.root))}],'prepared':[]}]})
        shot=p3d.read_json(a);shot['assets']=['prop'];p3d.write_json(a,shot)
        p3d.package_job(SimpleNamespace(project=str(self.root),job='JOB_A'))
        archive=next((self.root/'Content/JOB_A/delivery').glob('*.zip'))
        with zipfile.ZipFile(archive) as z:
            self.assertIn('Assets/original/prop/model.txt',z.namelist())
            self.assertIn('Content/JOB_A/scenes/SC01/shots/SH01/shot.json',z.namelist())
            self.assertFalse(any(name.startswith('Content/JOB_B/') for name in z.namelist()))

if __name__=='__main__':unittest.main()
