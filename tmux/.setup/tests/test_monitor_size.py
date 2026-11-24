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
                sizes.update(display, size, panes, maximized=True)
            manual = ('set-window-option', '-t', '@1', 'window-size', 'manual')
            self.assertEqual(changes, [('resize-window', '-t', '@1', '-x', '120', '-y', '30'), manual])
            sizes.update('laptop', (90, 24), panes, maximized=True)
            sizes.update('laptop', (90, 24), panes, maximized=True)
            sizes.update(None, (90, 24), panes, maximized=False)
            self.assertEqual(changes[2:], [
                ('resize-window', '-t', '@1', '-x', '90', '-y', '24'),
                manual,
                ('set-window-option', '-t', '@1', 'window-size', 'latest'),
            ])

    def test_drag_restored_then_maximize_on_the_new_monitor(self) -> None:
        panes = '@1 11'
        with patch.object(monitor_size, 'command', return_value='latest') as mux, patch.object(monitor_size, 'codex_ancestors', return_value={11}):
            sizes = monitor_size.WindowSizes(pinned={'@1': 'desk'})
            for display in ('desk', 'laptop', 'laptop'):
                sizes.update(display, (80, 24), panes, maximized=False)
            self.assertEqual([c.args for c in mux.call_args_list], [
                ('resize-window', '-t', '@1', '-x', '80', '-y', '24'),
                ('set-window-option', '-t', '@1', 'window-size', 'latest'),
            ])
            sizes.update('laptop', (80, 24), panes, maximized=True)
            sizes.update('laptop', (140, 40), panes, maximized=True)
            self.assertEqual(mux.call_count, 2)
            sizes.update('laptop', (140, 40), panes, maximized=True)
            mux.assert_any_call('resize-window', '-t', '@1', '-x', '140', '-y', '40')
            mux.assert_called_with('set-window-option', '-t', '@1', 'window-size', 'manual')
