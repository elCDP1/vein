#!/usr/bin/env python3
"""Measure Enter-to-first-repaint latency on 1k/20k/100k-line files."""
import fcntl, json, os, pty, select, shutil, signal, statistics, struct, subprocess, sys, tempfile, termios, time

def cpu_model():
    try:
        for line in open('/proc/cpuinfo'):
            if line.startswith('model name'):
                return line.split(':', 1)[1].strip()
    except OSError:
        pass
    return 'unknown'

def run_one(binary, lines, iters):
    tmp = tempfile.mkdtemp(prefix='vein-bench-')
    path = os.path.join(tmp, 'bench.txt')
    data = ''.join(f'line {i}\n' for i in range(lines)).encode()
    open(path, 'wb').write(data)
    state = os.path.join(tmp, 'state')
    pid, fd = pty.fork()
    if pid == 0:
        fcntl.ioctl(0, termios.TIOCSWINSZ, struct.pack('HHHH', 24, 80, 0, 0))
        os.environ['TERM'] = 'xterm-256color'
        os.environ['COLORTERM'] = 'truecolor'
        os.environ['VEIN_STATE_DIR'] = state
        os.execv(binary, [binary, path])
    def drain(timeout):
        out = bytearray()
        end = time.time() + timeout
        while time.time() < end:
            r, _, _ = select.select([fd], [], [], max(0, end - time.time()))
            if not r:
                break
            try:
                chunk = os.read(fd, 65536)
            except OSError:
                break
            if not chunk:
                break
            out.extend(chunk)
        return out
    drain(0.7)
    samples = []
    for _ in range(iters):
        drain(0.08)
        t0 = time.perf_counter()
        os.write(fd, b'\r')
        first = None
        deadline = t0 + 5.0
        while time.perf_counter() < deadline:
            r, _, _ = select.select([fd], [], [], deadline - time.perf_counter())
            if not r:
                break
            try:
                chunk = os.read(fd, 65536)
            except OSError:
                break
            if chunk:
                first = time.perf_counter() - t0
                break
        if first is not None:
            samples.append(first * 1000.0)
        drain(0.08)
    os.kill(pid, signal.SIGKILL)
    try:
        os.waitpid(pid, 0)
    except ChildProcessError:
        pass
    try:
        os.close(fd)
    except OSError:
        pass
    shutil.rmtree(tmp, ignore_errors=True)
    samples.sort()
    med = statistics.median(samples) if samples else 0.0
    p95 = samples[min(len(samples) - 1, int(len(samples) * 0.95))] if samples else 0.0
    return {'lines': lines, 'bytes': len(data), 'iterations': iters, 'samples_ms': [round(x, 2) for x in samples], 'median_ms': round(med, 2), 'p95_ms': round(p95, 2)}

def main():
    binary = sys.argv[1] if len(sys.argv) > 1 else './vein'
    iters = int(sys.argv[2]) if len(sys.argv) > 2 else 11
    try:
        commit = subprocess.check_output(['git', 'rev-parse', '--short', 'HEAD'], text=True).strip()
    except Exception:
        commit = 'unknown'
    try:
        tc = subprocess.check_output(['blood', '--version'], text=True).strip()
    except Exception:
        tc = 'unknown'
    try:
        kernel = subprocess.check_output(['uname', '-srm'], text=True).strip()
    except Exception:
        kernel = 'unknown'
    out = {'commit': commit, 'os': kernel, 'cpu': cpu_model(), 'toolchain': tc, 'terminal': '80x24 PTY', 'results': []}
    for n in (1000, 20000, 100000):
        out['results'].append(run_one(binary, n, iters))
    print(json.dumps(out, indent=2))

if __name__ == '__main__':
    main()
