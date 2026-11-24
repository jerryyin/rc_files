import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

if os.name == 'nt':
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / '.windows/.tmux'))
    import monitor_size


@unittest.skipUnless(os.name == 'nt', 'requires Windows')
class MonitorSizeTests(unittest.TestCase):
    def test_fit_only_after_monitor_and_client_size_settle(self) -> None:
        panes = '@1 11\n@2 22\n@3 33'
        modes = {'@1': 'latest', '@2': 'latest', '@3': 'manual'}
        changes = []

        def command(action: str, *args: str) -> str:
            if action == 'show-options':
                return modes[args[args.index('-t') + 1]]
            changes.append((action, *args))
            return ''

        with patch.object(monitor_size, 'command', command), patch.object(monitor_size, 'codex_ancestors', return_value={11, 33}):
            sizes = monitor_size.WindowSizes()
            for display, size in [('desk', (120, 30)), ('desk', (120, 30)),
                                  ('desk', (110, 26)), ('desk', (110, 26)),
                                  ('laptop', (110, 26)), ('laptop', (90, 24))]:
                sizes.update(display, size, panes)
            self.assertEqual(changes, [('resize-window', '-t', '@1', '-x', '120', '-y', '30')])
            sizes.update('laptop', (90, 24), panes)
            sizes.update('laptop', (90, 24), panes)
            sizes.update(None, (90, 24), panes)
            self.assertEqual(changes[1:], [
                ('resize-window', '-t', '@1', '-x', '90', '-y', '24'),
                ('set-window-option', '-t', '@1', 'window-size', 'latest'),
            ])
