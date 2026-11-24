"""Pin local Codex windows at each monitor's maximized terminal size."""

import ctypes as ct
from ctypes import wintypes as wt
from dataclasses import dataclass, field

from psmux_client import command


class MonitorInfo(ct.Structure):
    _fields_ = [('size', wt.DWORD), ('monitor', wt.RECT), ('work', wt.RECT),
                ('flags', wt.DWORD), ('device', wt.WCHAR * 32)]


class DisplayDevice(ct.Structure):
    _fields_ = [('size', wt.DWORD), ('name', wt.WCHAR * 32), ('label', wt.WCHAR * 128),
                ('flags', wt.DWORD), ('device_id', wt.WCHAR * 128), ('key', wt.WCHAR * 128)]


class ProcessEntry(ct.Structure):
    _fields_ = [('size', wt.DWORD), ('usage', wt.DWORD), ('pid', wt.DWORD),
                ('heap', ct.c_size_t), ('module', wt.DWORD), ('threads', wt.DWORD),
                ('parent', wt.DWORD), ('priority', wt.LONG), ('flags', wt.DWORD),
                ('name', wt.WCHAR * 260)]


user = ct.WinDLL('user32', use_last_error=True)
kernel = ct.WinDLL('kernel32', use_last_error=True)
kernel.GetConsoleWindow.restype = wt.HWND
kernel.CreateMutexW.restype = wt.HANDLE
kernel.CreateMutexW.argtypes = [ct.c_void_p, wt.BOOL, wt.LPCWSTR]
kernel.OpenProcess.restype = wt.HANDLE
kernel.WaitForSingleObject.argtypes = [wt.HANDLE, wt.DWORD]
kernel.CloseHandle.argtypes = [wt.HANDLE]
kernel.CreateToolhelp32Snapshot.restype = wt.HANDLE
kernel.Process32FirstW.argtypes = kernel.Process32NextW.argtypes = [wt.HANDLE, ct.POINTER(ProcessEntry)]
user.GetAncestor.argtypes = [wt.HWND, wt.UINT]
user.GetAncestor.restype = wt.HWND
user.GetClassNameW.argtypes = [wt.HWND, wt.LPWSTR, ct.c_int]
user.IsIconic.argtypes = [wt.HWND]
user.IsZoomed.argtypes = [wt.HWND]
user.GetForegroundWindow.restype = wt.HWND
user.MonitorFromWindow.argtypes = [wt.HWND, wt.DWORD]
user.MonitorFromWindow.restype = wt.HMONITOR
user.GetMonitorInfoW.argtypes = [wt.HMONITOR, ct.POINTER(MonitorInfo)]


def terminal_window(client: int) -> int | None:
    """Find the terminal that owns the attached client's pseudoconsole."""
    kernel.FreeConsole()
    if not kernel.AttachConsole(client):
        return None
    try:
        hwnd = user.GetAncestor(kernel.GetConsoleWindow(), 3)  # GA_ROOTOWNER
        name = ct.create_unicode_buffer(128)
        user.GetClassNameW(hwnd, name, len(name))
        return hwnd if name.value == 'CASCADIA_HOSTING_WINDOW_CLASS' else None
    finally:
        kernel.FreeConsole()


def monitor_id(hwnd: int) -> str | None:
    if user.IsIconic(hwnd) or not user.GetForegroundWindow():
        return None
    monitor = user.MonitorFromWindow(hwnd, 0)
    info = MonitorInfo(size=ct.sizeof(MonitorInfo))
    if not monitor or not user.GetMonitorInfoW(monitor, ct.byref(info)):
        return None
    device = DisplayDevice(size=ct.sizeof(DisplayDevice))
    if user.EnumDisplayDevicesW(info.device, 0, ct.byref(device), 1):  # EDD_GET_DEVICE_INTERFACE_NAME
        return device.device_id or None
    return None


def codex_ancestors() -> set[int]:
    # pane_current_command reports Codex's child instead while a tool is running.
    snapshot = kernel.CreateToolhelp32Snapshot(2, 0)  # TH32CS_SNAPPROCESS
    if snapshot == wt.HANDLE(-1).value:
        raise ct.WinError(ct.get_last_error())
    parents = {}
    agents = []
    try:
        proc = ProcessEntry(size=ct.sizeof(ProcessEntry))
        more = kernel.Process32FirstW(snapshot, ct.byref(proc))
        while more:
            parents[proc.pid] = proc.parent
            if proc.name.lower() == 'codex.exe':
                agents.append(proc.pid)
            more = kernel.Process32NextW(snapshot, ct.byref(proc))
        if ct.get_last_error() != 18:  # ERROR_NO_MORE_FILES
            raise ct.WinError(ct.get_last_error())
    finally:
        kernel.CloseHandle(wt.HANDLE(snapshot))
    ancestors = set()
    for pid in agents:
        while pid and pid not in ancestors:
            ancestors.add(pid)
            pid = parents.get(pid, 0)
    return ancestors


@dataclass
class WindowSizes:
    pinned: dict[str, str] = field(default_factory=dict)
    previous_sample: tuple[str, tuple[int, int]] | None = None

    def update(self, display: str | None, client_size: tuple[int, int], panes: str, *, maximized: bool) -> None:
        width, height = map(str, client_size)
        windows = set()
        codex = set()
        agents = codex_ancestors() if display and maximized else set()
        for line in panes.splitlines():
            window, _, pid = line.partition(' ')
            windows.add(window)
            if pid.isdecimal() and int(pid) in agents:
                codex.add(window)
        for window in self.pinned.keys() - codex:
            if window in windows:
                if display and not maximized:
                    # The resize notification may have arrived while the window was still pinned.
                    command('resize-window', '-t', window, '-x', width, '-y', height)
                command('set-window-option', '-t', window, 'window-size', 'latest')
            del self.pinned[window]
        sample = (display, client_size) if display and maximized else None
        if sample and sample == self.previous_sample:
            for window in codex:
                if window not in self.pinned:
                    mode = command('show-options', '-w', '-v', '-t', window, 'window-size')
                    if mode != 'latest':
                        continue
                if self.pinned.get(window) != display:
                    command('resize-window', '-t', window, '-x', width, '-y', height)
                    # resize-window alone leaves a previously explicit 'latest' in show-options.
                    command('set-window-option', '-t', window, 'window-size', 'manual')
                    self.pinned[window] = display
        self.previous_sample = sample


def watch() -> None:
    server = command('display-message', '-p', '#{pid}')
    mutex = kernel.CreateMutexW(None, False, f'Local\\rc-psmux-monitor-size-{server}')
    if not mutex:
        raise ct.WinError(ct.get_last_error())
    process = None
    try:
        if ct.get_last_error() == 183:  # ERROR_ALREADY_EXISTS
            return
        process = kernel.OpenProcess(0x00100000, False, int(server))  # SYNCHRONIZE
        if not process:
            return
        # Remember ownership through a worker restart. Keep user-pinned windows separate.
        owned = command('show-options', '-gqv', '@rc-monitor-pins').split()
        sizes = WindowSizes(dict.fromkeys(owned, ''))
        desktop_client = None
        while kernel.WaitForSingleObject(process, 1000) == 258:  # WAIT_TIMEOUT, server still running
            try:
                clients = command('list-clients', '-F', '#{client_pid}|#{client_width}|#{client_height}|#{status}').splitlines()
                if not clients:
                    sizes.previous_sample = None
                    continue
                client, width, height, status = clients[0].split('|')
                # psmux includes one status row in client_height whenever status is visible.
                size = int(width), int(height) - int(status != 'off')
                hwnd = terminal_window(int(client)) if len(clients) == 1 and client.isdecimal() else None
                display = monitor_id(hwnd) if hwnd else None
                if hwnd:
                    desktop_client = client
                if len(clients) == 1 and desktop_client == client and not display:
                    # A minimized or sleeping display supplies no reliable geometry.
                    sizes.previous_sample = None
                else:
                    panes = command('list-panes', '-a', '-F', '#{window_id} #{pane_pid}')
                    try:
                        sizes.update(display, size, panes, maximized=bool(hwnd and user.IsZoomed(hwnd)))
                    except RuntimeError as exc:
                        if "can't find window" not in str(exc):
                            raise
                    if set(owned) != sizes.pinned.keys():
                        owned = sorted(sizes.pinned)
                        command('set-option', '-g', '@rc-monitor-pins', ' '.join(owned))
            except (TimeoutError, FileNotFoundError, ConnectionError):
                # A local request may have straddled sleep or a client reconnect.
                sizes.previous_sample = None
    finally:
        if process:
            kernel.CloseHandle(process)
        kernel.CloseHandle(mutex)


if __name__ == '__main__':
    watch()
