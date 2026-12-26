"""Install Claude and seed public preferences without accessing credentials."""

import os
from pathlib import Path
import shutil

from npm import install
from private import run
from settings import setup
from system import notify_environment_change

if os.name == 'nt':
    import winreg


def clear_obsolete_git_bash() -> None:
    if os.name != 'nt' or os.environ.get('RC_SETUP_REDIRECTED') == '1':
        return
    old = Path(os.environ['LOCALAPPDATA']) / 'Programs/Git/bin/bash.exe'
    git = shutil.which('git.exe')
    if old.exists() or not git or not (Path(git).parent.parent / 'bin/bash.exe').is_file():
        return
    name = 'CLAUDE_CODE_GIT_BASH_PATH'
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment', 0, winreg.KEY_QUERY_VALUE | winreg.KEY_SET_VALUE) as key:
        try:
            value, kind = winreg.QueryValueEx(key, name)
        except FileNotFoundError:
            return
        if kind == winreg.REG_SZ and Path(value) == old:
            winreg.DeleteValue(key, name)
            notify_environment_change()


def main() -> None:
    install('@anthropic-ai/claude-code', 'claude')
    clear_obsolete_git_bash()
    setup(Path.home())


if __name__ == '__main__':
    run(main)
