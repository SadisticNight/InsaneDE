"""Run an isolated labwc session. Emit measurements even if the terminal fails."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile
import time

parser = argparse.ArgumentParser()
parser.add_argument('binary', type=Path)
parser.add_argument('--seconds', type=int, default=7200)
args = parser.parse_args()
if args.seconds < 10:
    parser.error('need at least 10 seconds')
workload = r'''
import os, sys, time
end = time.monotonic() + int(sys.argv[1])
count = 0
while time.monotonic() < end:
    os.write(1, ('\033[32mPrueba ñ 1234567890\033[m\r\n' * 20).encode())
    count += 20
    time.sleep(.1)
with open('lines', 'w') as f:
    f.write(str(count))
time.sleep(2)
'''


def stop(process):
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(4)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def measure(binary, root, env):
    app = subprocess.Popen([binary, '-e', '/usr/bin/python3', '-c', workload,
                            str(args.seconds)], cwd=root, env=env)
    start = time.monotonic()
    samples = []
    print('seconds rss_kib pss_kib anon_kib descriptors', flush=True)
    try:
        proc = Path('/proc') / str(app.pid)
        while app.poll() is None:
            elapsed = int(time.monotonic() - start)
            if elapsed > args.seconds + 30:
                raise TimeoutError('terminal failed to exit')
            stats = {row.split(':')[0]: int(row.split()[1])
                     for row in (proc / 'smaps_rollup').read_text().splitlines()[1:]}
            sample = elapsed, stats['Rss'], stats['Pss'], stats['Pss_Anon'], len(list((proc / 'fd').iterdir()))
            samples.append(sample)
            print(*sample, flush=True)
            try:
                app.wait(timeout=min(30, args.seconds / 4))
            except subprocess.TimeoutExpired:
                pass
        if app.returncode or time.monotonic() - start < args.seconds:
            raise RuntimeError('premature exit')
        lines = int((root / 'lines').read_text())
        if lines <= 0:
            raise RuntimeError('empty workload')
        print('completed lines', lines)
        warm = [row for row in samples if row[0] >= 180]
        if warm:
            for col, name in [(1, 'rss_kib'), (3, 'anon_kib'), (4, 'descriptors')]:
                values = [row[col] for row in warm]
                print(name, 'min', min(values), 'max', max(values), 'delta', values[-1]-values[0])
    finally:
        stop(app)


with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    env = dict(os.environ, HOME=directory, XDG_RUNTIME_DIR=directory,
               XDG_CONFIG_HOME=directory, XDG_CONFIG_DIRS=directory,
               WLR_BACKENDS='headless', WLR_HEADLESS_OUTPUTS='1',
               WLR_RENDERER='pixman', SDL_VIDEODRIVER='wayland')
    for key in ('WAYLAND_DISPLAY', 'DISPLAY', 'WAYLAND_SOCKET', 'DBUS_SESSION_BUS_ADDRESS'):
        env.pop(key, None)
    wm = subprocess.Popen(['labwc', '-C', directory], env=env, cwd=root)
    try:
        for _ in range(100):
            sockets = [p for p in root.glob('wayland-*') if p.is_socket()]
            if sockets:
                break
            time.sleep(.05)
        if not sockets:
            raise RuntimeError('labwc did not start')
        env['WAYLAND_DISPLAY'] = sockets[0].name
        measure(args.binary.resolve(), root, env)
    finally:
        stop(wm)
