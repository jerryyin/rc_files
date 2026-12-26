import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

if sys.version_info >= (3, 11):
    import tomllib


class CodexSetupTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='codex-setup-')
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name).resolve()
        binaries = self.home / '.local/bin'
        binaries.mkdir(parents=True)
        for name, body in {
            'npm': 'case "$1" in prefix) echo "$HOME/.local" ;; view) echo 0.0.0 ;; esac',
            'codex': 'echo "codex 0.0.0"',
        }.items():
            executable = binaries / name
            executable.write_text('#!/bin/sh\n' + body + '\n')
            executable.chmod(0o755)
        self.environment = dict(os.environ, PYTHONPATH=str(Path(__file__).resolve().parents[3] / '.setup'), HOME=str(self.home), PATH=str(binaries) + os.pathsep + os.environ['PATH'])
        self.template = self.home / '.codex.config.toml.template'
        self.template.write_text('model_reasoning_effort = "max"\n')
        self.config = self.home / '.codex/config.toml'

    def setup_codex(self):
        return subprocess.run(
            [sys.executable, '-B', str(Path(__file__).resolve().parents[1] / '__main__.py')],
            env=dict(self.environment, USERPROFILE=str(self.home)), text=True, capture_output=True, check=True,
        )

    def test_existing_local_configuration_and_agent_links_are_preserved(self):
        self.config.parent.mkdir()
        self.config.write_text('local_setting = "preserve"\n')
        os.utime(self.config, (1, 1))
        before = self.config.stat().st_mtime_ns
        instructions = self.home / 'instructions.md'
        instructions.write_text('local instructions')
        agent_link = self.config.parent / 'AGENTS.md'
        agent_link.symlink_to(instructions)
        skills = self.home / '.agents/skills'
        skills.mkdir(parents=True)
        (skills / 'local-skill').mkdir()
        self.setup_codex()
        self.assertEqual(self.config.read_text(), 'local_setting = "preserve"\n')
        self.assertEqual(self.config.stat().st_mtime_ns, before)
        self.assertEqual(agent_link.resolve(), instructions)
        self.assertTrue((skills / 'local-skill').is_dir())

    @unittest.skipUnless(sys.version_info >= (3, 11), 'TOML parser')
    def test_newline_in_psmux_preserves_plain_enter_for_submission(self):
        self.setup_codex()
        editor = tomllib.loads(self.config.read_text())['tui']['keymap']['editor']
        # psmux delivers Windows Terminal's Shift+Enter line feed as Ctrl+Enter.
        self.assertIn('ctrl-enter', editor['insert_newline'])
        self.assertNotIn('enter', editor['insert_newline'])

    def test_missing_config_is_initialized_once(self):
        self.setup_codex()
        self.assertEqual(self.config.read_text(), (Path(__file__).resolve().parents[2] / '.codex.config.toml.template').read_text().replace('/home/zhuoryin', str(self.home).replace('\\', '\\\\')))
        before = self.config.stat().st_mtime_ns
        self.setup_codex()
        self.assertEqual(self.config.stat().st_mtime_ns, before)


if __name__ == '__main__':
    unittest.main()
