#!/usr/bin/env python3
"""Capture real rendered screens of the vein binary as plain text.

Usage: python3 tests/capture_screens.py ./vein docs/reports/screens
Requires a PTY and Linux (the integrated terminal screens use /bin/sh).
"""
import os, pty, select, fcntl, termios, struct, time, sys, signal, tempfile, shutil, codecs, re, unicodedata

BIN = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else './vein')
OUT = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else 'docs/reports/screens')
TMP = '/tmp/vein-capture-00000000'
shutil.rmtree(TMP, ignore_errors=True)
os.makedirs(TMP, exist_ok=True)
# Fixed path keeps the captures reproducible without hiding layout.
NORMALIZED_TMP = TMP

class Screen:
    def __init__(self, cols, rows):
        self.dec = codecs.getincrementaldecoder('utf-8')('replace')
        self.pending = ''
        self.resize(cols, rows)

    def resize(self, cols, rows):
        self.cols = cols
        self.rows = rows
        self.grid = [[' '] * cols for _ in range(rows)]
        self.r = 0
        self.c = 0
        self.top = 0
        self.bottom = rows - 1

    def clear(self):
        self.grid = [[' '] * self.cols for _ in range(self.rows)]
        self.r = 0
        self.c = 0
        self.top = 0
        self.bottom = self.rows - 1

    def feed(self, data):
        s = self.pending + self.dec.decode(data)
        self.pending = ''
        i = 0
        n = len(s)
        while i < n:
            ch = s[i]
            if ch == '\x1b':
                if i + 1 >= n:
                    self.pending = s[i:]
                    return
                nxt = s[i + 1]
                if nxt == '[':
                    j = i + 2
                    while j < n and not ('\x40' <= s[j] <= '\x7e'):
                        j += 1
                    if j >= n:
                        self.pending = s[i:]
                        return
                    self.csi(s[i + 2:j], s[j])
                    i = j + 1
                elif nxt in 'P]^_':
                    if nxt == ']':
                        j = i + 2
                        end = -1
                        while j < n:
                            if s[j] == '\x07':
                                end = j + 1
                                break
                            if s[j] == '\x1b' and j + 1 < n and s[j + 1] == '\\':
                                end = j + 2
                                break
                            j += 1
                    else:
                        end = s.find('\x1b\\', i + 2)
                        end = end + 2 if end != -1 else -1
                    if end == -1:
                        self.pending = s[i:]
                        return
                    i = end
                elif nxt in '()':
                    if i + 2 >= n:
                        self.pending = s[i:]
                        return
                    i += 3
                else:
                    i += 2
            elif ch == '\r':
                self.c = 0
                i += 1
            elif ch == '\n':
                self.r = min(self.r + 1, self.rows - 1)
                i += 1
            elif ch == '\b':
                self.c = max(0, self.c - 1)
                i += 1
            elif ord(ch) < 32:
                i += 1
            else:
                self.put(ch)
                i += 1

    def put(self, ch):
        w = 2 if (unicodedata.east_asian_width(ch) in ('W', 'F') and ord(ch) >= 0x1100) else 1
        if self.r >= self.rows or self.c >= self.cols:
            return
        if self.c + w > self.cols:
            return
        self.grid[self.r][self.c] = ch
        if w == 2:
            self.grid[self.r][self.c + 1] = ''
        self.c += w

    def csi(self, body, final):
        priv = ''
        while body and body[0] in '?><=':
            priv += body[0]
            body = body[1:]
        body = body.lstrip('!')
        nums = []
        for part in body.split(';') if body else []:
            try:
                nums.append(int(part) if part else 0)
            except ValueError:
                nums.append(0)
        def p(idx, default=1):
            v = nums[idx] if idx < len(nums) else 0
            return v if v != 0 else default
        if final in ('h', 'l') and priv == '?' and nums and nums[0] == 1049 and final == 'h':
            self.clear()
            return
        if final in ('H', 'f'):
            self.r = min(max(p(0) - 1, 0), self.rows - 1)
            self.c = min(max(p(1) - 1, 0), self.cols - 1)
        elif final == 'G':
            self.c = min(max(p(0) - 1, 0), self.cols - 1)
        elif final == 'd':
            self.r = min(max(p(0) - 1, 0), self.rows - 1)
        elif final == 'A':
            self.r = max(0, self.r - p(0))
        elif final == 'B':
            self.r = min(self.rows - 1, self.r + p(0))
        elif final == 'C':
            self.c = min(self.cols - 1, self.c + p(0))
        elif final == 'D':
            self.c = max(0, self.c - p(0))
        elif final == 'E':
            self.r = min(self.rows - 1, self.r + p(0))
            self.c = 0
        elif final == 'F':
            self.r = max(0, self.r - p(0))
            self.c = 0
        elif final == 'X':
            for k in range(p(0)):
                if self.c + k < self.cols and self.r < self.rows:
                    self.grid[self.r][self.c + k] = ' '
        elif final == 'K':
            mode = nums[0] if nums else 0
            if self.r < self.rows:
                if mode == 0:
                    for k in range(self.c, self.cols):
                        self.grid[self.r][k] = ' '
                elif mode == 1:
                    for k in range(0, self.c + 1):
                        self.grid[self.r][k] = ' '
                else:
                    self.grid[self.r] = [' '] * self.cols
        elif final == 'J':
            mode = nums[0] if nums else 0
            if self.r < self.rows:
                if mode == 0:
                    for k in range(self.c, self.cols):
                        self.grid[self.r][k] = ' '
                    for rr in range(self.r + 1, self.rows):
                        self.grid[rr] = [' '] * self.cols
                elif mode == 1:
                    for rr in range(0, self.r):
                        self.grid[rr] = [' '] * self.cols
                    for k in range(0, self.c + 1):
                        self.grid[self.r][k] = ' '
                else:
                    for rr in range(self.rows):
                        self.grid[rr] = [' '] * self.cols
        elif final == 'L':
            count = p(0)
            for _ in range(count):
                if self.r < self.rows:
                    self.grid.insert(self.r, [' '] * self.cols)
                    self.grid.pop()
        elif final == 'M':
            count = p(0)
            for _ in range(count):
                if self.r < self.rows:
                    self.grid.pop(self.r)
                    self.grid.append([' '] * self.cols)
        elif final == 'P':
            count = p(0)
            if self.r < self.rows:
                row = self.grid[self.r]
                del row[self.c:self.c + count]
                row.extend([' '] * (self.cols - len(row)))
        elif final == '@':
            count = p(0)
            if self.r < self.rows:
                row = self.grid[self.r]
                for _ in range(count):
                    row.insert(self.c, ' ')
                del row[self.cols:]

    def row(self, r):
        if r < 0 or r >= self.rows:
            return ''
        return ''.join(self.grid[r]).rstrip()

    def text(self):
        return '\n'.join(self.row(r) for r in range(self.rows))

class Session:
    def __init__(self, args, cols=100, rows=30, cwd=None, env=None):
        self.out = bytearray()
        self.screen = Screen(cols, rows)
        self.pid, self.fd = pty.fork()
        if self.pid == 0:
            fcntl.ioctl(0, termios.TIOCSWINSZ, struct.pack('HHHH', rows, cols, 0, 0))
            os.environ['TERM'] = 'xterm-256color'
            os.environ['COLORTERM'] = 'truecolor'
            os.environ['LANG'] = 'C.UTF-8'
            os.environ.pop('NO_COLOR', None)
            for k, v in (env or {}).items():
                os.environ[k] = v
            if cwd:
                os.chdir(cwd)
            os.execv(BIN, [BIN] + args)
        self.status = None
        self.exit_code = None

    def drain(self, seconds):
        end = time.time() + seconds
        while time.time() < end:
            r, _, _ = select.select([self.fd], [], [], 0.03)
            if r:
                try:
                    data = os.read(self.fd, 65536)
                except OSError:
                    break
                if not data:
                    break
                self.out.extend(data)
                self.screen.feed(data)
        return self.screen

    def send(self, data, wait=0.35):
        if isinstance(data, str):
            data = data.encode()
        os.write(self.fd, data)
        return self.drain(wait)

    def finish(self, timeout=3.0):
        end = time.time() + timeout
        while time.time() < end:
            self.drain(0.05)
            try:
                pid, status = os.waitpid(self.pid, os.WNOHANG)
            except ChildProcessError:
                self.exit_code = 0
                break
            if pid == self.pid:
                self.exit_code = os.waitstatus_to_exitcode(status)
                break
        if self.exit_code is None:
            try:
                os.kill(self.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            try:
                os.waitpid(self.pid, 0)
            except ChildProcessError:
                pass
            self.exit_code = 'TIMEOUT'
        try:
            os.close(self.fd)
        except OSError:
            pass

def normalize(text):
    text = text.replace(TMP, NORMALIZED_TMP)
    return re.sub(r'\(session (\d+)\)', lambda m: '(session ' + '0' * len(m.group(1)) + ')', text)

def save(name, screen):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), 'w', encoding='utf-8') as f:
        f.write(normalize(screen.text()).rstrip('\n') + '\n')
    print('wrote', name)

def make_env(tag, extra=None):
    state = os.path.join(TMP, 'state-' + tag)
    cfg = os.path.join(TMP, 'cfg-' + tag)
    os.makedirs(state, exist_ok=True)
    os.makedirs(cfg, exist_ok=True)
    env = {'VEIN_STATE_DIR': state, 'VEIN_CONFIG_DIR': cfg}
    if extra:
        env.update(extra)
    return env

def cleanup(s):
    if s.exit_code is None:
        try:
            os.write(s.fd, b'\x11')
            s.drain(0.3)
        except OSError:
            pass
        s.finish(1.0)

sample = os.path.join(TMP, 'sample.py')
open(sample, 'w').write('''# Vein sample
def greet(name):
    return f"hello {name}"

alpha = 1
beta = 2
alpha = alpha + beta
print(greet("world"))
''')

# 01 main editor
s = Session([sample], env=make_env('main'))
s.drain(0.7)
save('01-main-editor.txt', s.screen)
cleanup(s)

# 02 command palette
s = Session([sample], env=make_env('palette'))
s.drain(0.7)
s.send(b'\x10', 0.5)
save('02-command-palette.txt', s.screen)
s.send(b'\x1b', 0.2)
cleanup(s)

# 03 help (generated from command table)
s = Session([sample], env=make_env('help'))
s.drain(0.7)
s.send(b'\x10help\r', 0.5)
save('03-help.txt', s.screen)
s.send(b'\x1b', 0.2)
cleanup(s)

# 04 find matches, counter and case indicator
s = Session([sample], env=make_env('find'))
s.drain(0.7)
s.send(b'\x06', 0.3)
s.send(b'alpha', 0.4)
save('04-find.txt', s.screen)
s.send(b'\x1b', 0.2)
s.send(b'\x11', 0.2)
s.finish()

# 05/06 save review reproduction: 200 lines, ! at line 1 and ? at line 190
rep = os.path.join(TMP, 'review.txt')
open(rep, 'w').write(''.join('line %d\n' % i for i in range(1, 201)))
s = Session([rep], env=make_env('review'))
s.drain(0.7)
s.send('!', 0.2)
s.send(b'\x0c', 0.3)
s.send(b'190\r', 0.4)
s.send('?', 0.2)
s.send(b'\x13', 0.6)
save('05-save-review-hunk1.txt', s.screen)
s.send(b'\t', 0.5)
save('06-save-review-hunk2.txt', s.screen)
s.send(b'N', 0.3)
s.send(b'\x11', 0.2)
s.finish()

# 07 external change diff
ext = os.path.join(TMP, 'external.txt')
open(ext, 'w').write('old\nkeep\n')
s = Session([ext], env=make_env('external'))
s.drain(0.7)
s.send('X', 0.2)
open(ext, 'w').write('new\nkeep\n')
s.send(b'\x13', 0.6)
save('07-external-change.txt', s.screen)
s.send(b'\x1b', 0.3)
s.send(b'\x1b', 0.2)
cleanup(s)

# 08 themes
s = Session([sample], env=make_env('themes'))
s.drain(0.7)
s.send(b'\x07', 0.5)
save('08-themes.txt', s.screen)
s.send(b'\x1b', 0.2)
cleanup(s)

# 09 integrated terminal panel
s = Session([sample], env=make_env('terminal', {'SHELL': '/bin/sh', 'PS1': '$ '}))
s.drain(0.7)
s.send(b'\x14', 0.8)
s.send(b'echo "Hello from $SHELL"\r', 0.8)
save('09-terminal-panel.txt', s.screen)
# 10 running process confirmation
s.send(b'sleep 30\r', 0.4)
s.send(b'\x14', 0.5)
save('10-terminal-confirm.txt', s.screen)
s.send(b'\x1b', 0.3)
s.send(b'\x14', 0.5)
s.send(b'y', 0.8)
s.send(b'\x11', 0.3)
s.finish()

# 11 quit confirmation
s = Session([sample], env=make_env('quit'))
s.drain(0.7)
s.send('X', 0.2)
s.send(b'\x11', 0.4)
save('11-confirm-quit.txt', s.screen)
s.send(b'n', 0.4)
s.finish()

# 12 replace confirmation
s = Session([sample], env=make_env('replace'))
s.drain(0.7)
s.send(b'\x10replace\r', 0.5)
s.send(b'alpha\r', 0.4)
s.send(b'omega\r', 0.5)
save('12-replace-confirm.txt', s.screen)
s.send(b'\x1b', 0.2)
cleanup(s)

# 13 go to line prompt
s = Session([sample], env=make_env('goto'))
s.drain(0.7)
s.send(b'\x0c', 0.4)
save('13-go-to-line.txt', s.screen)
s.send(b'\x1b', 0.2)
cleanup(s)

# 14 crash recovery dialog
rec = os.path.join(TMP, 'recover.txt')
open(rec, 'w').write('base\n')
state = os.path.join(TMP, 'state-recover')
cfg = os.path.join(TMP, 'cfg-recover')
os.makedirs(state, exist_ok=True)
os.makedirs(cfg, exist_ok=True)
env = {'VEIN_STATE_DIR': state, 'VEIN_CONFIG_DIR': cfg}
s = Session([rec], env=env)
s.drain(0.7)
s.send('X', 0.2)
s.drain(0.8)
os.kill(s.pid, signal.SIGKILL)
try:
    os.waitpid(s.pid, 0)
except ChildProcessError:
    pass
s.exit_code = -9
try:
    os.close(s.fd)
except OSError:
    pass
s = Session([rec], env=env)
s.drain(0.8)
save('14-recovery.txt', s.screen)
s.send(b'D', 0.4)
s.send(b'\x11', 0.3)
s.finish()

# 15 basic mode
s = Session([sample], cols=40, rows=10, env=make_env('basic'))
s.drain(0.7)
save('15-basic-mode.txt', s.screen)
cleanup(s)

# 16-19 Settings: appearance, behavior, keyboard and a keybinding conflict
s = Session([sample], env=make_env('settings'))
s.drain(0.7)
s.send(b'\x10settings\r', 0.6)
save('16-settings-appearance.txt', s.screen)
s.send(b'\t', 0.4)
save('17-settings-behavior.txt', s.screen)
s.send(b'\t', 0.4)
save('18-settings-keyboard.txt', s.screen)
s.send(b'\r', 0.4)
s.send(b'\x07', 0.4)
save('19-keybinding-conflict.txt', s.screen)
s.send(b'\x1b', 0.2)
s.send(b'\x1b', 0.2)
cleanup(s)

# 20 temporary footer message after saving
msg = os.path.join(TMP, 'message.txt')
open(msg, 'w').write('alpha\n')
s = Session([msg], env=make_env('message'))
s.drain(0.7)
s.send('X', 0.2)
s.send(b'\x13', 0.5)
s.send(b'Y', 0.5)
save('20-footer-message.txt', s.screen)
time.sleep(3.6)
s.drain(0.3)
save('22-footer-restored.txt', s.screen)
s.send(b'\x11', 0.2)
cleanup(s)

# 21 narrow save review with two footer rows
narrow = os.path.join(TMP, 'narrow.txt')
open(narrow, 'w').write('alpha\nbeta\ngamma\n')
s = Session([narrow], cols=48, rows=16, env=make_env('narrow'))
s.drain(0.7)
s.send('X', 0.2)
s.send(b'\x13', 0.5)
save('21-save-review-narrow.txt', s.screen)
s.send(b'N', 0.2)
s.send(b'\x1b', 0.2)
cleanup(s)

shutil.rmtree(TMP, ignore_errors=True)
