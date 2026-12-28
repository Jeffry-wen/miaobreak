"""Exercise the macOS shell scripts without touching a user home or real launchd."""
import os
from pathlib import Path
import plistlib
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
APP_ID = 'io.github.JeffryWen.MiaoBreak'
MOCK = '''#!/usr/bin/env python3
import json, os, pathlib, plistlib, shutil, sys

home = pathlib.Path(os.environ['HOME'])
assert (home / '.test-home').exists()
tool = pathlib.Path(sys.argv[0]).name
args = sys.argv[1:]
running, loaded = home / 'running', home / 'loaded'
if tool == 'uname':
    print('Darwin')
elif tool == 'ditto':
    shutil.copytree(*args)
elif tool == 'plutil':
    file = pathlib.Path(args[-1])
    d = {} if args[0]=='-create' else plistlib.loads(file.read_bytes())
    if args[0]=='-extract':
        v = d
        try:
            for part in args[1].split('.'):
                v = v[int(part)] if part.isdigit() else v[part]
        except (KeyError, IndexError):
            sys.exit(1)
        print(v)
        sys.exit()
    if args[0]=='-insert':
        key, kind, value = args[1:4]
        d[key] = json.loads(value) if kind=='-json' else (True if kind=='-bool' else value)
    if args[0]=='-replace':
        assert args[1]=='ProgramArguments.0'
        d['ProgramArguments'][0]=args[3]
    file.write_bytes(plistlib.dumps(d))
elif tool == 'launchctl':
    assert args[1].startswith('gui/' + str(os.getuid()))
    if args[0]=='print':
        if args[1].count('/')==2:
            if not loaded.exists(): sys.exit(1)
            print('    path = ' + loaded.read_text())
    elif args[0]=='bootout':
        assert loaded.read_text()==args[2]
        loaded.unlink()
        running.unlink(missing_ok=True)
    elif args[0]=='bootstrap':
        assert not loaded.exists() and not running.exists()
        if (home/'fail-bootstrap').exists():
            (home/'fail-bootstrap').unlink()
            sys.exit(1)
        d = plistlib.loads(pathlib.Path(args[2]).read_bytes())
        assert d['RunAtLoad'] and d['ProgramArguments'][1:] == ['--background']
        assert pathlib.Path(d['ProgramArguments'][0]).is_file()
        loaded.write_text(args[2])
        running.touch()
    else:
        sys.exit(1)
elif tool == 'open':
    running.touch()
elif tool != 'sleep':
    sys.exit(1)
'''
APP = '''#!/bin/bash
test -f "$HOME/.test-home" || exit 10
case "$1" in
  --status) test -f "$HOME/running" ;;
  --check) test -f "$HOME/running" && test ! -f "$HOME/fail-check" ;;
  --quit) unlink "$HOME/running" ;;
  --version) echo "MiaoBreak v1.5" ;;
  *) exit 2 ;;
esac
'''


@unittest.skipIf(os.getuid() == 0, "macOS installer refuses to run as root")
class MacInstallTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name).resolve()
        home = self.home = base / '用户 Home & test'
        home.mkdir()
        (home / '.test-home').touch()
        self.settings = home / 'Library/Application Support/MiaoBreak/cats.txt'
        self.settings.parent.mkdir(parents=True)
        self.settings.write_bytes(b'existing collection')
        self.app = home / 'Applications/MiaoBreak.app'
        self.agent = home / 'Library/LaunchAgents' / (APP_ID+'.plist')
        package = self.package = base / '望远喵 安装包'
        self.source = package / 'MiaoBreak.app'
        contents = self.source / 'Contents'
        exe = contents / 'MacOS/MiaoBreak'
        exe.parent.mkdir(parents=True)
        exe.write_text(APP)
        exe.chmod(0o755)
        (contents/'Info.plist').write_bytes((ROOT/'macos/Info.plist').read_bytes())
        tools = base / 'mock'
        tools.mkdir()
        for name in ('uname', 'ditto', 'launchctl', 'plutil', 'open', 'sleep'):
            tool = tools / name
            tool.write_text(MOCK)
            tool.chmod(0o755)
        for name in ('install.sh', 'uninstall.sh'):
            src = (ROOT / 'macos' / name).read_text()
            self.assertIn('export PATH=/usr/bin:', src)
            (package / name).write_text(src.replace('export PATH=/usr/bin:', f'export PATH="{tools}":/usr/bin:'))

    def run_script(self, name='install.sh', ok=True):
        result = subprocess.run(['/bin/bash', self.package / name], cwd=self.home,
                                env={'HOME': str(self.home), 'PATH': '/usr/bin:/bin'},
                                capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode == 0, ok, result.stdout + result.stderr)
        self.assertEqual(self.settings.read_bytes(), b'existing collection')
        self.assertFalse(list(self.home.glob('.MiaoBreak*')))

    def test_new_install_upgrade_and_remove_preserve_user_files(self):
        self.run_script()
        self.assertTrue((self.home/'running').exists())
        expected = [str(self.app/'Contents/MacOS/MiaoBreak'), '--background']
        self.assertEqual(plistlib.loads(self.agent.read_bytes())['ProgramArguments'], expected)
        # An existing v1.4 bundle must not be rejected by the v1.5 source-version guard.
        installed = self.app/'Contents/Info.plist'
        previous = plistlib.loads(installed.read_bytes())
        previous.update(CFBundleShortVersionString='1.4', CFBundleVersion='10400')
        installed.write_bytes(plistlib.dumps(previous))
        (self.source/'new').touch()
        self.run_script()
        self.assertTrue((self.app/'new').exists())
        self.assertEqual(plistlib.loads(installed.read_bytes())['CFBundleShortVersionString'], '1.5')
        self.run_script('uninstall.sh')
        self.assertFalse(self.app.exists() or self.agent.exists() or (self.home/'running').exists())
        self.run_script('uninstall.sh')

    def test_failed_update_restores_original_and_agent(self):
        self.run_script()
        (self.app/'old').touch()
        for signal in ('fail-bootstrap', 'fail-check'):
            (self.home/signal).touch()
            self.run_script(ok=False)
            self.assertTrue((self.app/'old').exists())
            self.assertTrue(self.agent.exists() and (self.home/'running').exists())
            self.assertEqual((self.home/'loaded').read_text(), str(self.agent))

    def test_manual_instance_and_foreign_registered_job(self):
        self.run_script()
        (self.home/'loaded').unlink()
        self.agent.unlink()
        self.run_script()
        self.assertTrue((self.home/'running').exists())
        (self.home/'loaded').write_text(str(self.agent) + '.foreign')
        self.run_script('uninstall.sh', ok=False)
        self.assertTrue(self.app.exists() and self.agent.exists() and (self.home/'running').exists())

    def test_unrelated_targets_and_symlinked_parent_are_untouched(self):
        other = self.home/'other'
        other.mkdir()
        self.app.parent.symlink_to(other)
        self.run_script(ok=False)
        self.assertEqual(list(other.iterdir()), [])
        self.app.parent.unlink()
        self.app.mkdir(parents=True)
        self.run_script(ok=False)
        self.run_script('uninstall.sh', ok=False)
        self.assertTrue(self.app.is_dir())
        self.app.rmdir()
        self.agent.parent.mkdir(exist_ok=True)
        self.agent.write_bytes(plistlib.dumps({'Label':'different'}))
        self.run_script(ok=False)
        self.run_script('uninstall.sh', ok=False)
        self.assertEqual(plistlib.loads(self.agent.read_bytes())['Label'], 'different')
