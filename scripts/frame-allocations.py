"""Source in GDB after starti. Linux x86-64, dynamic glibc and Cairo."""
import gdb
import os

exe = os.path.realpath(gdb.current_progspace().filename)
with open('/proc/%d/maps' % gdb.selected_inferior().pid) as maps:
    code = [tuple(int(n, 16) for n in line.split()[0].split('-'))
            for line in maps if 'r-xp' in line and line.rstrip().endswith(exe)]
assert code, 'Missing executable mapping'
frames = []
active = False
calls = {}
hooks = []
control = 0


class Probe(gdb.Breakpoint):
    def stop(self):
        global active, calls, control
        pc = int(gdb.parse_and_eval('*(unsigned long*)$rsp'))
        if not any(lo <= pc < hi for lo, hi in code):
            return False
        if self.kind_name == 'cairo_select_font_face':
            if not active:
                active = True
                calls = {}
                for hook in hooks:
                    hook.enabled = True
        elif self.kind_name == 'cairo_surface_flush':
            if active:
                frames.append(calls)
                active = False
                for hook in hooks:
                    hook.enabled = False
                if len(frames) == 25:
                    return True
        elif not active:
            control += 1
            self.enabled = False
        elif active:
            key = (self.kind_name, hex(pc - code[0][0]))
            calls[key] = calls.get(key, 0) + 1
        return False


for name in ('malloc', 'calloc', 'realloc', 'mmap', 'posix_memalign', 'aligned_alloc'):
    probe = Probe("*" + name, internal=True)
    probe.kind_name = name
    hooks.append(probe)
Probe("*" + 'cairo_select_font_face', internal=True).kind_name = 'cairo_select_font_face'
Probe("*" + 'cairo_surface_flush', internal=True).kind_name = 'cairo_surface_flush'
gdb.execute('continue')
sample = frames[5:]
print("Startup control hits:", control)
print('Warmed frames:', len(sample), 'direct allocations:', sum(sum(x.values()) for x in sample))
for item in sample:
    if item:
        print(item)
        break
if not control or len(sample) != 20 or any(sample):
    gdb.execute('quit 1')
gdb.execute('quit 0')
