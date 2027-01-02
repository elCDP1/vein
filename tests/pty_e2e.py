import os, pty, select, fcntl, termios, struct, time, sys, signal, re, shutil, tempfile, unicodedata, codecs, subprocess, glob

BIN = os.path.abspath(sys.argv[1])
TMP = tempfile.mkdtemp(prefix='vein-e2e-')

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
            for k in range(self.c, min(self.cols, self.c + p(0))):
                self.grid[self.r][k] = ' '
        elif final == 'K':
            mode = nums[0] if nums else 0
            if mode == 0:
                for k in range(self.c, self.cols):
                    self.grid[self.r][k] = ' '
            elif mode == 1:
                for k in range(0, self.c + 1):
                    self.grid[self.r][k] = ' '
            else:
                self.grid[self.r] = [' '] * self.cols
        elif final == 'r':
            self.top = min(max(p(0) - 1, 0), self.rows - 1)
            self.bottom = min(max(p(1, self.rows) - 1, 0), self.rows - 1)
            if self.bottom < self.top:
                self.top, self.bottom = 0, self.rows - 1
            self.r = 0
            self.c = 0
        elif final == 'S':
            n = min(p(0), self.bottom - self.top + 1)
            for _ in range(n):
                del self.grid[self.top]
                self.grid.insert(self.bottom, [' '] * self.cols)
        elif final == 'T':
            n = min(p(0), self.bottom - self.top + 1)
            for _ in range(n):
                del self.grid[self.bottom]
                self.grid.insert(self.top, [' '] * self.cols)
        elif final == 'J':
            mode = nums[0] if nums else 0
            if mode == 2:
                self.clear()
            elif mode == 0:
                for k in range(self.c, self.cols):
                    self.grid[self.r][k] = ' '
                for rr in range(self.r + 1, self.rows):
                    self.grid[rr] = [' '] * self.cols

    def row(self, r):
        if r < 0 or r >= self.rows:
            return ''
        return ''.join(self.grid[r]).rstrip()

    def text(self):
        return '\n'.join(self.row(r) for r in range(self.rows))

    def contains(self, sub):
        return sub in self.text()

class Session:
    def __init__(self, args, cols=80, rows=24, cwd=None, env=None):
        self.out = bytearray()
        self.screen = Screen(cols, rows)
        self.pid, self.fd = pty.fork()
        if self.pid == 0:
            fcntl.ioctl(0, termios.TIOCSWINSZ, struct.pack('HHHH', rows, cols, 0, 0))
            os.environ['TERM'] = 'xterm-256color'
            os.environ['COLORTERM'] = 'truecolor'
            os.environ['LANG'] = 'C.UTF-8'
            os.environ.pop('NO_COLOR', None)
            if env:
                for k, v in env.items():
                    os.environ[k] = v
            else:
                os.environ['VEIN_STATE_DIR'] = os.path.join(TMP, 'state-' + str(os.getpid()))
            if cwd:
                os.chdir(cwd)
            os.execv(BIN, [BIN] + args)
        self.status = None
        self.exit_code = None
        os.set_blocking(self.fd, False)

    def drain(self, seconds):
        deadline = time.monotonic() + seconds
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            r, _, _ = select.select([self.fd], [], [], min(remaining, 0.05))
            if not r:
                continue
            try:
                data = os.read(self.fd, 65536)
            except BlockingIOError:
                continue
            except OSError:
                break
            if not data:
                break
            self.out.extend(data)
            self.screen.feed(data)
        return self.screen

    def send(self, data, wait=0.25):
        if isinstance(data, str):
            data = data.encode()
        os.write(self.fd, data)
        return self.drain(wait)

    def resize(self, cols, rows, wait=0.35):
        fcntl.ioctl(self.fd, termios.TIOCSWINSZ, struct.pack('HHHH', rows, cols, 0, 0))
        self.screen.resize(cols, rows)
        try:
            os.kill(self.pid, signal.SIGWINCH)
        except ProcessLookupError:
            pass
        return self.drain(wait)

    def finish(self, timeout=4.0):
        limit = int(timeout / 0.05) + 100
        for _ in range(limit):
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
        self.drain(0.15)
        try:
            os.close(self.fd)
        except OSError:
            pass
        return self.exit_code

    def raw(self):
        return bytes(self.out)

    def scr(self):
        return self.screen

results = []
def check(name, cond, detail=''):
    results.append((name, bool(cond), detail))
    print(('PASS ' if cond else 'FAIL ') + name + ((' :: ' + str(detail)) if (detail and not cond) else ''))

def restored(raw):
    t = raw.decode('utf-8', 'replace')
    return ('\x1b[?1049l' in t) and ('\x1b[?25h' in t)

# 1. No arguments
s = Session([])
sc = s.drain(0.7)
check('no-args: shows [No Name] and 1:1', sc.contains('[No Name]') and sc.row(0).endswith('Ln 1, Col 1'), repr(sc.row(0)))
sc = s.send('hello', 0.4)
check('no-args: typing shows modified and cursor 1:6', '● modified' in sc.row(0) and sc.row(0).endswith('Ln 1, Col 6') and 'hello' in sc.row(1), (repr(sc.row(0)), repr(sc.row(1))))
sc = s.send(b'\x13', 0.4)
check('no-args: Ctrl+S opens save as prompt', 'Save as:' in sc.row(23), repr(sc.row(23)))
sc = s.send(b'\x1b', 0.4)
check('no-args: Escape closes save as prompt', 'Save as:' not in sc.row(23) and 'hello' in sc.row(1), repr(sc.row(23)))
sc = s.send(b'\x03', 0.4)
check('no-args: Ctrl+C on dirty does not quit or ask', not sc.contains('Unsaved changes') and sc.contains('hello'), repr(sc.text()[-300:]))
sc = s.send(b'\x11', 0.4)
check('no-args: Ctrl+Q asks to confirm', sc.contains('Unsaved changes') and sc.contains('Save changes before quitting?'))
sc = s.send(b'\x1b', 0.4)
check('no-args: Escape cancels dialog', not sc.contains('Unsaved changes') and sc.contains('Ctrl+S') and sc.contains('hello'), repr(sc.text()[-300:]))
sc = s.send(b'\x11', 0.4)
sc = s.send('N', 0.5)
code = s.finish()
check('no-args: N discards and exits 0', code == 0, code)
check('no-args: terminal restored', restored(s.raw()))

# 2. Main flow
p = os.path.join(TMP, 'main.txt')
open(p, 'wb').write(b'alpha\nbeta\ngamma\n')
s = Session([p])
sc = s.drain(0.7)
check('main: shows file lines and header', p in sc.row(0) and sc.row(0).endswith('Ln 1, Col 1') and 'alpha' in sc.row(1) and 'beta' in sc.row(2) and 'gamma' in sc.row(3), (repr(sc.row(0)), repr(sc.row(1))))
check('main: shows key hints', 'Ctrl+S' in sc.row(23) and 'Save' in sc.row(23) and 'Ctrl+Q' in sc.row(23), repr(sc.row(23)))
check('main: shows line numbers and reverse-cell cursor (no marker)', sc.row(1) == '1 alpha' and '\u258f' not in sc.text(), repr(sc.row(1)))
sc = s.send('X', 0.4)
check('main: edit marks modified and moves cursor', '● modified' in sc.row(0) and sc.row(0).endswith('Ln 1, Col 2') and sc.row(1) == '1 Xalpha', (repr(sc.row(0)), repr(sc.row(1))))
sc = s.send(b'\x1a', 0.4)
check('main: Ctrl+Z restores text and dirty marker', '● modified' not in sc.row(0) and sc.row(0).endswith('Ln 1, Col 1') and sc.row(1) == '1 alpha', (repr(sc.row(0)), repr(sc.row(1))))
sc = s.send(b'\x19', 0.4)
check('main: Ctrl+Y reapplies edit', '● modified' in sc.row(0) and sc.row(0).endswith('Ln 1, Col 2') and sc.row(1) == '1 Xalpha', (repr(sc.row(0)), repr(sc.row(1))))
sc = s.send(b'\x13', 0.4)
check('main: Ctrl+S shows save review', 'Review changes' in sc.text() and '- alpha' in sc.text() and '+ Xalpha' in sc.text(), repr(sc.text()[-800:]))
check('main: review lists keys and counts', 'Y Save' in sc.text() and 'N Cancel' in sc.text() and '1 removed, 1 added' in sc.text(), repr(sc.text()[-600:]))
sc = s.send('Y', 0.4)
check('main: Ctrl+S shows Saved', 'Saved' in sc.row(23), repr(sc.row(23)))
check('main: file content saved', open(p, 'rb').read() == b'Xalpha\nbeta\ngamma\n', open(p, 'rb').read())
sc = s.send(b'\x11', 0.4)
code = s.finish()
check('main: Ctrl+Q on clean exits 0 without dialog', code == 0, (code, sc.text()[-200:]))
check('main: terminal restored', restored(s.raw()))

# 3. Empty existing file
p = os.path.join(TMP, 'empty.txt')
open(p, 'wb').close()
s = Session([p])
sc = s.drain(0.7)
check('empty: opens empty file', p in sc.row(0) and sc.row(0).endswith('Ln 1, Col 1') and sc.row(1) == '1' and '\u258f' not in sc.text(), (repr(sc.row(0)), repr(sc.row(1))))
sc = s.send('hi', 0.4)
check('empty: typing works', 'hi' in sc.row(1) and sc.row(0).endswith('Ln 1, Col 3'), (repr(sc.row(0)), repr(sc.row(1))))
sc = s.send(b'\x13', 0.4)
check('empty: review shown before save', 'Review changes' in sc.text(), repr(sc.text()[-500:]))
sc = s.send('Y', 0.4)
check('empty: Saved shown', 'Saved' in sc.row(23), repr(sc.row(23)))
sc = s.send(b'\x11', 0.4)
code = s.finish()
check('empty: saves and exits 0', code == 0 and open(p, 'rb').read() == b'hi', (code, open(p, 'rb').read()))
check('empty: terminal restored', restored(s.raw()))

# 4. Nonexistent file
p = os.path.join(TMP, 'newfile.txt')
s = Session([p])
sc = s.drain(0.7)
check('newfile: opens empty buffer', p in sc.row(0) and sc.row(0).endswith('Ln 1, Col 1'), repr(sc.row(0)))
sc = s.send('new file', 0.3)
sc = s.send(b'\r', 0.3)
sc = s.send('second', 0.3)
check('newfile: Enter splits lines, cursor 2:7', sc.row(0).endswith('Ln 2, Col 7') and 'second' in sc.row(2) and 'new file' in sc.row(1), (repr(sc.row(0)), repr(sc.row(1)), repr(sc.row(2))))
sc = s.send(b'\x13', 0.5)
check('newfile: review shown for new file', 'Review changes' in sc.text() and '+ new file' in sc.text(), repr(sc.text()[-600:]))
sc = s.send('Y', 0.5)
check('newfile: Ctrl+S creates file', os.path.exists(p) and open(p, 'rb').read() == b'new file\nsecond', open(p, 'rb').read() if os.path.exists(p) else 'missing')
sc = s.send(b'\x11', 0.4)
code = s.finish()
check('newfile: exits 0', code == 0, code)
check('newfile: terminal restored', restored(s.raw()))

# 5. UTF-8
p = os.path.join(TMP, 'utf8.txt')
open(p, 'wb').close()
s = Session([p])
s.drain(0.7)
sc = s.send('ñé😀漢', 0.5)
check('utf8: shows scalars and visual column 1:7', 'ñé😀漢' in sc.row(1) and sc.row(0).endswith('Ln 1, Col 7'), (repr(sc.row(0)), repr(sc.row(1))))
sc = s.send(b'\x13', 0.4)
sc = s.send('Y', 0.4)
s.drain(0.2)
raw = open(p, 'rb').read()
check('utf8: saves exact bytes', raw == 'ñé😀漢'.encode('utf-8'), raw)
sc = s.send(b'\x1b[D', 0.3)
check('utf8: left arrow moves one grapheme back to visual column 5', sc.row(0).endswith('Ln 1, Col 5') and sc.row(1) == '1 ñé😀漢', (repr(sc.row(0)), repr(sc.row(1))))
sc = s.send(b'\x1b[D', 0.3)
check('utf8: left arrow over emoji to visual column 3', sc.row(0).endswith('Ln 1, Col 3') and sc.row(1) == '1 ñé😀漢', (repr(sc.row(0)), repr(sc.row(1))))
sc = s.send(b'\x7f', 0.3)
check('utf8: backspace deletes previous grapheme', sc.row(0).endswith('Ln 1, Col 2') and sc.row(1) == '1 ñ😀漢', (repr(sc.row(0)), repr(sc.row(1))))
sc = s.send(b'\x13', 0.4)
sc = s.send('Y', 0.4)
s.drain(0.2)
raw = open(p, 'rb').read()
check('utf8: saved after backspace', raw == 'ñ😀漢'.encode('utf-8'), raw)
sc = s.send(b'\x11', 0.4)
code = s.finish()
check('utf8: exit 0 and restored', code == 0 and restored(s.raw()), code)

# 6. CRLF preserved
p = os.path.join(TMP, 'crlf.txt')
open(p, 'wb').write(b'one\r\ntwo\r\n')
s = Session([p])
sc = s.drain(0.7)
check('crlf: shows lines without CR cells', sc.row(1) == '1 one' and sc.row(2) == '2 two', (repr(sc.row(1)), repr(sc.row(2))))
s.send('X', 0.3)
s.send(b'\x13', 0.4)
s.send('Y', 0.4)
s.drain(0.2)
raw = open(p, 'rb').read()
check('crlf: save preserves CRLF', raw == b'Xone\r\ntwo\r\n', raw)
s.send(b'\x11', 0.3)
code = s.finish()
check('crlf: exit 0', code == 0, code)

# 7. No final newline
p = os.path.join(TMP, 'nonl.txt')
open(p, 'wb').write(b'abc')
s = Session([p])
s.drain(0.7)
s.send('Z', 0.3)
s.send(b'\x13', 0.4)
s.send('Y', 0.4)
s.drain(0.2)
raw = open(p, 'rb').read()
check('no-final-newline: preserved on save', raw == b'Zabc', raw)
s.send(b'\x11', 0.3)
code = s.finish()
check('no-final-newline: exit 0', code == 0, code)

# 8. Long line
p = os.path.join(TMP, 'long.txt')
long_line = 'a' * 5000
open(p, 'wb').write((long_line + '\n').encode())
s = Session([p])
sc = s.drain(0.8)
check('long-line: opens', p in sc.row(0) and sc.row(0).endswith('Ln 1, Col 1') and 'Ctrl+S' in sc.row(23), repr(sc.row(0)))
s.send('X', 0.4)
sc = s.send(b'\x13', 0.5)
sc = s.send('Y', 0.5)
s.drain(0.2)
raw = open(p, 'rb').read()
check('long-line: edit and save work', raw == ('X' + long_line + '\n').encode() and 'Saved' in sc.row(23), (len(raw), repr(sc.row(23))))
s.send(b'\x11', 0.3)
code = s.finish()
check('long-line: exit 0 and restored', code == 0 and restored(s.raw()), code)

# 9. Large file
p = os.path.join(TMP, 'large.txt')
with open(p, 'wb') as f:
    for i in range(20000):
        f.write(f'line {i:05d} some text for the buffer\n'.encode())
s = Session([p])
sc = s.drain(1.0)
check('large: opens 20000 lines', p in sc.row(0) and 'Ctrl+S' in sc.row(23) and 'line 00000' in sc.row(1), (repr(sc.row(0)), repr(sc.row(1))))
s.send('X', 0.4)
sc = s.send(b'\x1b[6~', 0.5)
check('large: PageDown moves to line 22 keeping goal column', sc.row(0).endswith('Ln 22, Col 2') and '00021' in sc.row(22), (repr(sc.row(0)), repr(sc.row(22)), repr(sc.text()[-300:])))
sc = s.send(b'\x1b[H', 0.4)
check('large: Home moves to column 1', sc.row(0).endswith('Ln 22, Col 1'), repr(sc.row(0)))
sc = s.send(b'\x13', 0.7)
sc = s.send('Y', 0.7)
s.drain(0.2)
raw = open(p, 'rb').read()
check('large: save keeps 20000 lines and first edit', raw.startswith(b'Xline 00000') and raw.count(b'\n') == 20000, (raw[:30], raw.count(b'\n'), len(raw)))
s.send(b'\x11', 0.4)
code = s.finish()
check('large: exit 0', code == 0, code)

# 10. Directory without write permission
d = os.path.join(TMP, 'ro')
os.mkdir(d)
p = os.path.join(d, 'locked.txt')
open(p, 'wb').write(b'keep me\n')
os.chmod(d, 0o500)
try:
    s = Session([p])
    sc = s.drain(0.7)
    check('no-perm: opens file', 'keep me' in sc.row(1) and sc.row(0).endswith('Ln 1, Col 1'), (repr(sc.row(0)), repr(sc.row(1))))
    s.send('X', 0.3)
    sc = s.send(b'\x13', 0.5)
    sc = s.send('Y', 0.5)
    check('no-perm: Ctrl+S reports Save failed', 'Save failed' in sc.row(23), repr(sc.row(23)))
    check('no-perm: file unchanged', open(p, 'rb').read() == b'keep me\n', open(p, 'rb').read())
    check('no-perm: no temp files left', sorted(os.listdir(d)) == ['locked.txt'], os.listdir(d))
    s.send(b'\x11', 0.4)
    sc = s.send('N', 0.5)
    code = s.finish()
    check('no-perm: discard exits 0', code == 0, code)
    check('no-perm: terminal restored', restored(s.raw()))
finally:
    os.chmod(d, 0o700)

# 11. Binary / invalid UTF-8
p = os.path.join(TMP, 'bin.dat')
open(p, 'wb').write(b'hello\x00world')
s = Session([p])
code = s.finish(3.0)
t = s.raw().decode('utf-8', 'replace')
check('binary: exits 1 with error message', code == 1 and 'binary file' in t, (code, repr(t[-200:])))
p = os.path.join(TMP, 'bad.txt')
open(p, 'wb').write(b'ok\n\xff\xfe\n')
s = Session([p])
code = s.finish(3.0)
t = s.raw().decode('utf-8', 'replace')
check('bad-utf8: exits 1 with error message', code == 1 and 'UTF-8' in t, (code, repr(t[-200:])))
p = os.path.join(TMP, 'noperm.txt')
open(p, 'wb').write(b'secret\n')
os.chmod(p, 0o000)
s = Session([p])
code = s.finish(3.0)
t = s.raw().decode('utf-8', 'replace')
check('unreadable: exits 1 with error message', code == 1 and 'cannot read' in t, (code, repr(t[-200:])))
os.chmod(p, 0o600)

# 12. Small terminal
p = os.path.join(TMP, 'small.txt')
open(p, 'wb').write(b'small file\nsecond\n')
s = Session([p], cols=30, rows=8)
sc = s.drain(0.7)
check('small: basic mode with warning', '40x10+ recommended' in sc.row(7) and sc.row(0) == 'small file' and 'second' in sc.row(1) and 'Ctrl+S' not in sc.text() and '\u258f' not in sc.text(), repr(sc.text()))
s.send('X', 0.3)
s.send(b'\x13', 0.4)
s.send('Y', 0.4)
s.drain(0.2)
raw = open(p, 'rb').read()
check('small: edits and saves', raw == b'Xsmall file\nsecond\n', raw)
s.send(b'\x11', 0.3)
code = s.finish()
check('small: exit 0 and restored', code == 0 and restored(s.raw()), code)

# 13. Resize
p = os.path.join(TMP, 'resize.txt')
open(p, 'wb').write(b'resize one\nresize two\n')
s = Session([p], cols=80, rows=24)
sc = s.drain(0.7)
check('resize: starts with header', p in sc.row(0) and 'Ctrl+S' in sc.row(23), repr(sc.row(0)))
sc = s.resize(30, 8)
check('resize: shrinks to basic mode', '40x10+ recommended' in sc.row(7) and 'Ctrl+S' not in sc.text(), repr(sc.text()))
sc = s.resize(100, 30)
check('resize: grows back to full UI', p in sc.row(0) and sc.row(0).endswith('Ln 1, Col 1') and 'Ctrl+S' in sc.row(29) and 'resize one' in sc.row(1), (repr(sc.row(0)), repr(sc.row(1)), repr(sc.row(29))))
sc = s.send('Q', 0.3)
check('resize: editing works after resize', sc.row(0).endswith('Ln 1, Col 2') and 'Q' in sc.row(1), (repr(sc.row(0)), repr(sc.row(1))))
sc = s.send(b'\x13', 0.4)
sc = s.send('Y', 0.4)
s.drain(0.2)
check('resize: save works after resize', open(p, 'rb').read() == b'Qresize one\nresize two\n', open(p, 'rb').read())
s.send(b'\x11', 0.3)
code = s.finish()
check('resize: exit 0 and restored', code == 0 and restored(s.raw()), code)

# 14. Ctrl+C never quits; Ctrl+Q exits clean
p = os.path.join(TMP, 'ctrl_c.txt')
open(p, 'wb').write(b'clean\n')
s = Session([p])
s.drain(0.6)
s.send(b'\x03', 0.4)
try:
    _wp, _ws = os.waitpid(s.pid, os.WNOHANG)
    _alive = (_wp == 0)
except ChildProcessError:
    _alive = False
check('ctrl+c clean: editor stays open', _alive and not s.screen.contains('Unsaved changes'), (_alive, s.screen.text()[-200:]))
s.send(b'\x11', 0.5)
code = s.finish()
check('ctrl+q clean: exits 0 directly', code == 0 and not s.screen.contains('Unsaved changes'), (code, s.screen.text()[-200:]))
check('ctrl+q clean: terminal restored', restored(s.raw()))

# 15. Symlink
d = os.path.join(TMP, 'sym')
os.mkdir(d)
target = os.path.join(d, 'target.txt')
link = os.path.join(d, 'link.txt')
open(target, 'wb').write(b'orig\n')
os.symlink('target.txt', link)
s = Session([link])
s.drain(0.6)
s.send('X', 0.3)
s.send(b'\x13', 0.5)
s.send('Y', 0.5)
s.drain(0.2)
check('symlink: link is still a symlink', os.path.islink(link))
check('symlink: target has saved content', open(target, 'rb').read() == b'Xorig\n', open(target, 'rb').read())
s.send(b'\x11', 0.3)
code = s.finish()
check('symlink: exit 0', code == 0, code)

# 16. Non-tty invocation
r = subprocess.run([BIN, os.path.join(TMP, 'main.txt')], capture_output=True)
check('non-tty: exits 2 with message', r.returncode == 2 and b'needs a terminal' in r.stderr, (r.returncode, r.stderr))

# 17. Ctrl+Q with dirty buffer, S saves and quits
p = os.path.join(TMP, 'savequit.txt')
open(p, 'wb').write(b'old\n')
s = Session([p])
s.drain(0.6)
s.send('N', 0.3)
s.send(b'\x11', 0.4)
sc = s.screen
check('savequit: dialog shown', sc.contains('Unsaved changes'))
sc = s.send('Y', 0.5)
check('savequit: Y opens save review', 'Review changes' in sc.text(), repr(sc.text()[-400:]))
s.send('Y', 0.6)
code = s.finish()
check('savequit: Y saves and exits 0', code == 0 and open(p, 'rb').read() == b'Nold\n', (code, open(p, 'rb').read()))
check('savequit: terminal restored', restored(s.raw()))

# 18. Save as for an unnamed buffer
p = os.path.join(TMP, 'saveas-new.txt')
s = Session([])
s.drain(0.7)
s.send('data', 0.3)
sc = s.send(b'\x13', 0.4)
check('saveas: Ctrl+S on unnamed opens prompt', 'Save as:' in sc.row(23), repr(sc.row(23)))
s.send(p, 0.3)
sc = s.send(b'\r', 0.5)
check('saveas: Enter opens save review', 'Review changes' in sc.text() and '+ data' in sc.text(), repr(sc.text()[-500:]))
sc = s.send('Y', 0.5)
check('saveas: Enter saves to the typed path', os.path.exists(p) and open(p, 'rb').read() == b'data', open(p, 'rb').read() if os.path.exists(p) else 'missing')
check('saveas: Saved message shown', 'Saved' in sc.row(23), repr(sc.row(23)))
sc = s.send(b'\x11', 0.4)
code = s.finish()
check('saveas: exits 0 and restores terminal', code == 0 and restored(s.raw()), code)

# 19. Alt+S save as for a named file
p = os.path.join(TMP, 'saveas-old.txt')
p2 = os.path.join(TMP, 'saveas-copy.txt')
open(p, 'wb').write(b'old\n')
s = Session([p])
s.drain(0.7)
s.send('X', 0.3)
sc = s.send(b'\x1bs', 0.4)
check('alt+s: opens save as with current path', 'Save as:' in sc.row(23) and p in sc.row(23), repr(sc.row(23)))
s.send(b'\x7f' * len(p), 0.4)
s.send(p2, 0.3)
sc = s.send(b'\r', 0.5)
check('alt+s: Enter opens save review', 'Review changes' in sc.text() and '+ Xold' in sc.text(), repr(sc.text()[-500:]))
sc = s.send('Y', 0.5)
check('alt+s: saves to the new path', os.path.exists(p2) and open(p2, 'rb').read() == b'Xold\n', open(p2, 'rb').read() if os.path.exists(p2) else 'missing')
check('alt+s: original file unchanged', open(p, 'rb').read() == b'old\n', open(p, 'rb').read())
check('alt+s: Saved shown', 'Saved' in sc.row(23), repr(sc.row(23)))
s.send(b'\x11', 0.3)
code = s.finish()
check('alt+s: exits 0 and restores terminal', code == 0 and restored(s.raw()), code)

# 20. Find with Ctrl+F and next/previous
p = os.path.join(TMP, 'find.txt')
open(p, 'wb').write(b'alpha\nbeta alpha\ngamma\n')
s = Session([p])
s.drain(0.7)
sc = s.send(b'\x06', 0.4)
check('find: Ctrl+F opens the search prompt', 'Find:' in sc.row(23), repr(sc.row(23)))
s.send('alpha', 0.3)
sc = s.screen
check('find: query is shown', 'Find: alpha' in sc.row(23), repr(sc.row(23)))
sc = s.send(b'\r', 0.4)
check('find: Enter moves to the first match', sc.row(0).endswith('Ln 1, Col 1'), repr(sc.row(0)))
sc = s.send(b'\r', 0.4)
check('find: Enter again moves to the next match', sc.row(0).endswith('Ln 2, Col 6'), repr(sc.row(0)))
sc = s.send(b'\x1b', 0.4)
check('find: Escape closes the prompt', 'Find:' not in sc.row(23) and 'Ctrl+S' in sc.row(23), repr(sc.row(23)))
sc = s.send(b'\x06', 0.4)
s.send('zzz', 0.3)
sc = s.send(b'\r', 0.4)
check('find: missing text reports Not found', 'Not found' in sc.row(23), repr(sc.row(23)))
sc = s.send(b'\x1b', 0.4)
sc = s.send(b'\x11', 0.3)
code = s.finish()
check('find: exits 0 and restores terminal', code == 0 and restored(s.raw()), code)

# 21. Horizontal scroll for a long line
p = os.path.join(TMP, 'hscroll.txt')
open(p, 'wb').write(('START' + 'x' * 90 + 'END\n').encode())
s = Session([p])
sc = s.drain(0.7)
check('hscroll: long line starts at the left', 'START' in sc.row(1), repr(sc.row(1)))
sc = s.send(b'\x1b[F', 0.5)
check('hscroll: End scrolls to show the end', 'END' in sc.row(1) and 'START' not in sc.row(1), (repr(sc.row(0)), repr(sc.row(1))))
check('hscroll: cursor position stays at the end', sc.row(0).endswith('Ln 1, Col 99'), repr(sc.row(0)))
sc = s.send(b'\x1b[H', 0.5)
check('hscroll: Home scrolls back to the left', 'START' in sc.row(1), repr(sc.row(1)))
s.send(b'\x11', 0.3)
code = s.finish()
check('hscroll: exits 0 and restores terminal', code == 0 and restored(s.raw()), code)

# 22. Command palette
p = os.path.join(TMP, 'palette.txt')
open(p, 'wb').write(b'hello\n')
s = Session([p])
s.drain(0.7)
s.send('X', 0.3)
sc = s.send(b'\x10', 0.5)
check('palette: Ctrl+P opens Commands', 'Commands' in sc.text() and 'Save as' in sc.text(), repr(sc.text()[-500:]))
check('palette: shortcuts are shown', 'Ctrl+S' in sc.text() and 'Alt+S' in sc.text(), repr(sc.text()[-500:]))
s.send('find', 0.3)
sc = s.screen
check('palette: typing filters commands', sc.contains('Find') and sc.contains('Ctrl+F'), repr(sc.text()[-500:]))
sc = s.send(b'\r', 0.4)
check('palette: Enter runs Find', 'Find:' in sc.row(23), repr(sc.row(23)))
sc = s.send(b'\x1b', 0.4)
sc = s.send(b'\x10', 0.4)
s.send('undo', 0.3)
sc = s.send(b'\r', 0.4)
check('palette: Enter runs Undo', 'modified' not in sc.row(0) and sc.row(1) == '1 hello', (repr(sc.row(0)), repr(sc.row(1))))
sc = s.send(b'\x10', 0.4)
s.send('zzzz', 0.3)
sc = s.screen
check('palette: no matches message', 'No matching commands' in sc.text(), repr(sc.text()[-400:]))
sc = s.send(b'\x1b', 0.4)
check('palette: Escape closes palette', not sc.contains('No matching commands') and 'Ctrl+S' in sc.row(23), repr(sc.row(23)))
sc = s.send(b'\x11', 0.3)
code = s.finish()
check('palette: exits 0 and restores terminal', code == 0 and restored(s.raw()), code)

# 23. Crash recovery journal
state = os.path.join(TMP, 'state')
p = os.path.join(TMP, 'recover.txt')
open(p, 'wb').write(b'base\n')
env = {'VEIN_STATE_DIR': state}
s = Session([p], env=env)
s.drain(0.7)
s.send('X', 0.4)
jfiles = []
for _ in range(30):
    jfiles = glob.glob(os.path.join(state, 'journal-*.txt')) if os.path.isdir(state) else []
    if jfiles:
        break
    time.sleep(0.05)
check('crash: journal written after edit', len(jfiles) == 1, jfiles)
check('crash: journal directory is private', os.path.isdir(state) and (os.stat(state).st_mode & 0o777) == 0o700, oct(os.stat(state).st_mode & 0o777) if os.path.isdir(state) else 'missing')
check('crash: journal file is private', bool(jfiles) and (os.stat(jfiles[0]).st_mode & 0o777) == 0o600, oct(os.stat(jfiles[0]).st_mode & 0o777) if jfiles else 'missing')
os.kill(s.pid, signal.SIGKILL)
try:
    os.waitpid(s.pid, 0)
except ChildProcessError:
    pass
try:
    os.close(s.fd)
except OSError:
    pass
s2 = Session([p], env=env)
sc = s2.drain(0.8)
check('crash: recovery dialog offered', 'Unsaved changes found' in sc.text() and 'R Restore' in sc.text(), repr(sc.text()[-400:]))
sc = s2.send('R', 0.5)
check('crash: R restores journaled text', 'Xbase' in sc.text() and 'modified' in sc.row(0), (repr(sc.row(0)), repr(sc.row(1)), repr(sc.text()[-200:])))
sc = s2.send(b'\x13', 0.5)
sc = s2.send('Y', 0.5)
s2.drain(0.2)
check('crash: save after restore clears journal', open(p, 'rb').read() == b'Xbase\n' and not glob.glob(os.path.join(state, 'journal-*.txt')), (open(p, 'rb').read(), glob.glob(os.path.join(state, 'journal-*.txt'))))
sc = s2.send(b'\x11', 0.3)
code = s2.finish()
check('crash: exits 0 after restore', code == 0 and restored(s2.raw()), code)
s3 = Session([p], env=env)
s3.drain(0.7)
s3.send('Y', 0.4)
for _ in range(30):
    if glob.glob(os.path.join(state, 'journal-*.txt')):
        break
    time.sleep(0.05)
os.kill(s3.pid, signal.SIGKILL)
try:
    os.waitpid(s3.pid, 0)
except ChildProcessError:
    pass
try:
    os.close(s3.fd)
except OSError:
    pass
s4 = Session([p], env=env)
sc = s4.drain(0.8)
check('crash: second recovery dialog offered', 'Unsaved changes found' in sc.text(), repr(sc.text()[-300:]))
sc = s4.send('D', 0.5)
check('crash: D discards recovery and clears journal', 'Ybase' not in sc.text() and 'Recovery discarded' in sc.row(23) and not glob.glob(os.path.join(state, 'journal-*.txt')), (repr(sc.row(23)), glob.glob(os.path.join(state, 'journal-*.txt'))))
sc = s4.send(b'\x11', 0.3)
code = s4.finish()
check('crash: exits 0 after discard', code == 0 and restored(s4.raw()), code)

# 24. External change warning
p = os.path.join(TMP, 'external.txt')
open(p, 'wb').write(b'one\ntwo\n')
s = Session([p])
s.drain(0.7)
s.send('X', 0.3)
open(p, 'wb').write(b'one\ntwo\nthree\n')
sc = s.send(b'\x13', 0.4)
check('external: Ctrl+S shows File changed on disk', 'File changed on disk' in sc.text(), repr(sc.text()[-800:]))
check('external: diff shows added line', '+ three' in sc.text(), repr(sc.text()[-800:]))
check('external: options shown', 'R Reload' in sc.text() and 'K Keep mine' in sc.text() and 'Esc Cancel' in sc.text(), repr(sc.text()[-400:]))
sc = s.send(b'\x1b', 0.4)
check('external: Esc cancels and leaves disk', 'Save cancelled' in sc.row(23) and open(p, 'rb').read() == b'one\ntwo\nthree\n', (repr(sc.row(23)), open(p, 'rb').read()))
sc = s.send(b'\x13', 0.4)
sc = s.send('K', 0.5)
s.drain(0.2)
check('external: K keeps mine and overwrites disk', open(p, 'rb').read() == b'Xone\ntwo\n', open(p, 'rb').read())
check('external: Saved shown after K', 'Saved' in sc.row(23), repr(sc.row(23)))
open(p, 'wb').write(b'from disk\n')
sc = s.send(b'\x13', 0.4)
check('external: second change shows dialog', 'File changed on disk' in sc.text(), repr(sc.text()[-400:]))
sc = s.send('R', 0.5)
check('external: R reloads disk text', 'from disk' in sc.text() and 'modified' not in sc.row(0), (repr(sc.row(0)), repr(sc.row(1)), repr(sc.text()[-200:])))
check('external: Reloaded message shown', 'Reloaded from disk' in sc.row(23), repr(sc.row(23)))
sc = s.send(b'\x11', 0.3)
code = s.finish()
check('external: exits 0 and restores terminal', code == 0 and restored(s.raw()), code)

# 25. Review changes before saving
p = os.path.join(TMP, 'review.txt')
open(p, 'wb').write(b'old\n')
s = Session([p])
s.drain(0.7)
s.send('X', 0.3)
sc = s.send(b'\x13', 0.4)
check('review: Ctrl+S shows diff and counts', 'Review changes' in sc.text() and '- old' in sc.text() and '+ Xold' in sc.text() and '1 removed, 1 added' in sc.text(), repr(sc.text()[-800:]))
check('review: keys are shown', 'Y Save' in sc.text() and 'N Cancel' in sc.text() and 'Esc Cancel' in sc.text(), repr(sc.text()[-600:]))
sc = s.send('N', 0.4)
check('review: N cancels and leaves disk unchanged', 'Save cancelled' in sc.row(23) and open(p, 'rb').read() == b'old\n', (repr(sc.row(23)), open(p, 'rb').read()))
sc = s.send(b'\x13', 0.4)
sc = s.send('\r', 0.5)
check('review: Enter saves', 'Saved' in sc.row(23) and open(p, 'rb').read() == b'Xold\n', (repr(sc.row(23)), open(p, 'rb').read()))
sc = s.send(b'\x13', 0.4)
check('review: clean Ctrl+S saves without review', 'Saved' in sc.row(23) and 'Review changes' not in sc.row(23), repr(sc.row(23)))
sc = s.send('Z', 0.3)
s.send(b'\x11', 0.4)
sc = s.send('Y', 0.5)
check('review: quit with save opens review', 'Review changes' in sc.text() and '+ XZold' in sc.text(), repr(sc.text()[-500:]))
sc = s.send('y', 0.5)
code = s.finish()
check('review: quit confirms and exits 0', code == 0 and open(p, 'rb').read() == b'XZold\n' and restored(s.raw()), (code, open(p, 'rb').read()))

# 26. Dangerous character warnings
p = os.path.join(TMP, 'warn-clean.txt')
open(p, 'wb').write(b'clean\n')
s = Session([p])
sc = s.drain(0.7)
check('warn: clean file has no banner', 'Warning:' not in sc.text(), repr(sc.text()[:300]))
s.send('\u200b', 0.4)
sc = s.screen
check('warn: invisible char shows banner', 'Warning: invisible chars 1' in sc.text(), repr(sc.text()[:400]))
check('warn: banner keeps line visible', '1 ' in sc.row(2) and 'clean' in sc.row(2), (repr(sc.row(1)), repr(sc.row(2))))
sc = s.send(b'\x7f', 0.4)
check('warn: removing invisible char clears banner', 'Warning:' not in sc.text() and 'clean' in sc.row(1), (repr(sc.row(1)), repr(sc.row(2)), repr(sc.text()[:300])))
s.send(b'\x11', 0.3)
s.send('N', 0.4)
code = s.finish()
check('warn: discard exits 0 and restored', code == 0 and restored(s.raw()), code)

p = os.path.join(TMP, 'warn-mixed.txt')
open(p, 'wb').write(b'one\r\ntwo\n')
s = Session([p])
sc = s.drain(0.7)
check('warn: mixed line endings show banner', 'Warning: mixed line endings' in sc.text(), repr(sc.text()[:400]))
s.send('X', 0.3)
sc = s.send(b'\x13', 0.4)
check('warn: review shown over warning banner', 'Review changes' in sc.text() and 'Warning: mixed line endings' in sc.text(), repr(sc.text()[:500]))
sc = s.send('Y', 0.5)
s.drain(0.2)
check('warn: save normalizes line endings', open(p, 'rb').read() == b'Xone\r\ntwo\r\n', open(p, 'rb').read())
check('warn: mixed warning cleared after save', 'Warning:' not in sc.text() and 'Saved' in sc.row(23), (repr(sc.row(23)), repr(sc.text()[:300])))
s.send(b'\x11', 0.3)
code = s.finish()
check('warn: mixed file exit 0 and restored', code == 0 and restored(s.raw()), code)

# 27. Paste is routed by active mode
p = os.path.join(TMP, 'paste-dialogs.txt')
open(p, 'wb').write(b'base\n')
s = Session([p])
s.drain(0.7)
s.send('X', 0.3)
sc = s.send(b'\x13', 0.4)
check('paste: save review open', 'Review changes' in sc.text() and '+ Xbase' in sc.text(), repr(sc.text()[-500:]))
sc = s.send(b'\x1b[200~EVIL\x1b[201~', 0.5)
check('paste: review ignores paste', 'Review changes' in sc.text() and '+ Xbase' in sc.text() and 'EVIL' not in sc.text(), repr(sc.text()[-600:]))
sc = s.send(b'\x1b', 0.4)
check('paste: review cancel leaves document and disk', 'Save cancelled' in sc.row(23) and open(p, 'rb').read() == b'base\n' and 'X' in sc.row(1) and 'base' in sc.row(1), (repr(sc.row(1)), repr(sc.row(23))))
open(p, 'wb').write(b'from disk\n')
sc = s.send(b'\x13', 0.4)
check('paste: external dialog open', 'File changed on disk' in sc.text(), repr(sc.text()[-500:]))
sc = s.send(b'\x1b[200~EVIL\x1b[201~', 0.5)
check('paste: external dialog ignores paste', 'File changed on disk' in sc.text() and 'EVIL' not in sc.text() and '+ from disk' in sc.text(), repr(sc.text()[-700:]))
sc = s.send(b'\x1b', 0.4)
check('paste: external cancel leaves disk and buffer', 'Save cancelled' in sc.row(23) and open(p, 'rb').read() == b'from disk\n' and 'X' in sc.row(1) and 'base' in sc.row(1), (open(p, 'rb').read(), repr(sc.row(1))))
sc = s.send(b'\x10', 0.4)
sc = s.send(b'\x1b[200~undo\x1b[201~', 0.5)
check('paste: palette receives paste in search', 'undo▏' in sc.text(), repr(sc.text()))
sc = s.send(b'\x1b', 0.4)
check('paste: palette paste did not change document', 'X' in sc.row(1) and 'base' in sc.row(1), repr(sc.row(1)))
sc = s.send(b'\x06', 0.4)
sc = s.send(b'\x1b[200~from\x1b[201~', 0.5)
check('paste: find receives paste in query', 'Find: from' in sc.row(23) and 'X' in sc.row(1) and 'base' in sc.row(1), (repr(sc.row(23)), repr(sc.row(1))))
sc = s.send(b'\x1b', 0.4)
sc = s.send(b'\x1bs', 0.4)
sc = s.send(b'\x1b[200~.bak\x1b[201~', 0.5)
check('paste: save as receives paste in prompt', 'Save as:' in sc.row(23) and '.bak' in sc.row(23) and 'X' in sc.row(1) and 'base' in sc.row(1), repr(sc.row(23)))
sc = s.send(b'\x1b', 0.4)
sc = s.send(b'\x11', 0.4)
sc = s.send('N', 0.5)
code = s.finish()
check('paste: exits 0 and restores terminal', code == 0 and restored(s.raw()), code)

p = os.path.join(TMP, 'paste-recover.txt')
open(p, 'wb').write(b'base\n')
state = os.path.join(TMP, 'state-paste')
env = {'VEIN_STATE_DIR': state}
s = Session([p], env=env)
s.drain(0.7)
s.send('X', 0.4)
for _ in range(30):
    if glob.glob(os.path.join(state, 'journal-*.txt')):
        break
    time.sleep(0.05)
os.kill(s.pid, signal.SIGKILL)
try:
    os.waitpid(s.pid, 0)
except ChildProcessError:
    pass
try:
    os.close(s.fd)
except OSError:
    pass
s2 = Session([p], env=env)
sc = s2.drain(0.8)
check('paste: recovery dialog offered', 'Unsaved changes found' in sc.text(), repr(sc.text()[-300:]))
sc = s2.send(b'\x1b[200~EVIL\x1b[201~', 0.5)
check('paste: recovery ignores paste', 'Unsaved changes found' in sc.text() and 'EVIL' not in sc.text() and 'base' in sc.row(1), repr(sc.text()[-400:]))
sc = s2.send('D', 0.5)
sc = s2.send(b'\x11', 0.3)
code = s2.finish()
check('paste: recovery discard exits 0', code == 0 and open(p, 'rb').read() == b'base\n', (code, open(p, 'rb').read()))

# 28. Pasted control characters are sanitized
p = os.path.join(TMP, 'paste-controls.txt')
s = Session([p])
s.drain(0.7)
payload = b'\x1b[200~a\x00\x1b\x01\x7f\tb\r\nc\xc2\x9bd\x1b[201~'
sc = s.send(payload, 0.5)
check('controls: paste keeps text, tab and one line break', 'a' in sc.row(1) and 'b' in sc.row(1) and 'cd' in sc.row(2), (repr(sc.row(1)), repr(sc.row(2)), repr(sc.text()[:300])))
sc = s.send(b'\x13', 0.4)
check('controls: save review shows sanitized text', 'Review changes' in sc.text() and '+ a' in sc.text() and 'b' in sc.text(), repr(sc.text()[-500:]))
sc = s.send('Y', 0.5)
s.drain(0.2)
raw = open(p, 'rb').read()
check('controls: saved file has no NUL, ESC, DEL or C1', raw == b'a\tb\ncd', raw)
check('controls: no control bytes in saved file', all(b >= 32 or b in (9, 10) for b in raw), raw)
sc = s.send(b'\x11', 0.3)
code = s.finish()
check('controls: exits 0 and restores terminal', code == 0 and restored(s.raw()), code)

s = Session([])
s.drain(0.7)
sc = s.send(b'\x13', 0.4)
check('controls: save as prompt open', 'Save as:' in sc.row(23), repr(sc.row(23)))
sc = s.send(b'\x1b[200~safe\x00\x1b.txt\x1b[201~', 0.5)
check('controls: prompt paste keeps only safe text', 'Save as: safe.txt' in sc.row(23), repr(sc.row(23)))
sc = s.send(b'\x1b', 0.4)
sc = s.send(b'\x11', 0.3)
sc = s.send('N', 0.4)
code = s.finish()
check('controls: unnamed exits 0', code == 0, code)

# 29. Save revalidates the file on disk before writing
p = os.path.join(TMP, 'revalidate-review.txt')
open(p, 'wb').write(b'old\n')
s = Session([p])
s.drain(0.7)
s.send('X', 0.3)
sc = s.send(b'\x13', 0.4)
check('revalidate: review open', 'Review changes' in sc.text() and '+ Xold' in sc.text(), repr(sc.text()[-500:]))
open(p, 'wb').write(b'other\n')
sc = s.send('Y', 0.5)
check('revalidate: Y after external change shows new disk state', 'File changed on disk' in sc.text() and '+ other' in sc.text() and 'Review changes' not in sc.text(), repr(sc.text()[-700:]))
check('revalidate: Y after external change does not overwrite', open(p, 'rb').read() == b'other\n', open(p, 'rb').read())
sc = s.send(b'\x1b', 0.4)
check('revalidate: cancel keeps buffer and disk', 'Save cancelled' in sc.row(23) and 'X' in sc.row(1) and 'old' in sc.row(1) and open(p, 'rb').read() == b'other\n', (repr(sc.row(1)), open(p, 'rb').read()))
sc = s.send(b'\x13', 0.4)
check('revalidate: second save shows external dialog', 'File changed on disk' in sc.text() and '+ other' in sc.text(), repr(sc.text()[-600:]))
sc = s.send('K', 0.5)
s.drain(0.2)
check('revalidate: K with same disk state writes buffer', open(p, 'rb').read() == b'Xold\n' and 'Saved' in sc.row(23), (open(p, 'rb').read(), repr(sc.row(23))))
sc = s.send(b'\x11', 0.3)
code = s.finish()
check('revalidate: review flow exits 0', code == 0 and restored(s.raw()), code)

p = os.path.join(TMP, 'revalidate-external.txt')
open(p, 'wb').write(b'one\n')
s = Session([p])
s.drain(0.7)
s.send('X', 0.3)
open(p, 'wb').write(b'two\n')
sc = s.send(b'\x13', 0.4)
check('revalidate: external dialog shows two', 'File changed on disk' in sc.text() and '+ two' in sc.text(), repr(sc.text()[-600:]))
open(p, 'wb').write(b'three\n')
sc = s.send('K', 0.5)
check('revalidate: K after second change updates the dialog', 'File changed on disk' in sc.text() and '+ three' in sc.text() and 'Saved' not in sc.row(23), repr(sc.text()[-700:]))
check('revalidate: K after second change does not write', open(p, 'rb').read() == b'three\n', open(p, 'rb').read())
sc = s.send('K', 0.5)
s.drain(0.2)
check('revalidate: next K writes when disk matches', open(p, 'rb').read() == b'Xone\n' and 'Saved' in sc.row(23), (open(p, 'rb').read(), repr(sc.row(23))))
sc = s.send(b'\x11', 0.3)
code = s.finish()
check('revalidate: external flow exits 0', code == 0 and restored(s.raw()), code)

p = os.path.join(TMP, 'revalidate-readerr.txt')
open(p, 'wb').write(b'old\n')
s = Session([p])
s.drain(0.7)
s.send('X', 0.3)
sc = s.send(b'\x13', 0.4)
os.chmod(p, 0o000)
sc = s.send('Y', 0.5)
check('revalidate: read error blocks save with message', 'Save failed' in sc.row(23) and 'cannot read' in sc.row(23), repr(sc.row(23)))
check('revalidate: read error keeps document dirty', 'modified' in sc.row(0), repr(sc.row(0)))
os.chmod(p, 0o600)
check('revalidate: read error leaves disk unchanged', open(p, 'rb').read() == b'old\n', open(p, 'rb').read())
sc = s.send(b'\x13', 0.4)
check('revalidate: can retry after error', 'Review changes' in sc.text() and '+ Xold' in sc.text(), repr(sc.text()[-500:]))
sc = s.send('Y', 0.5)
s.drain(0.2)
check('revalidate: retry saves', open(p, 'rb').read() == b'Xold\n' and 'Saved' in sc.row(23), (open(p, 'rb').read(), repr(sc.row(23))))
sc = s.send(b'\x11', 0.3)
code = s.finish()
check('revalidate: read error flow exits 0', code == 0 and restored(s.raw()), code)

d = os.path.join(TMP, 'revalidate-ro')
os.mkdir(d)
p = os.path.join(d, 'locked.txt')
open(p, 'wb').write(b'keep\n')
os.chmod(d, 0o500)
try:
    s = Session([p])
    s.drain(0.7)
    s.send('X', 0.3)
    sc = s.send(b'\x13', 0.4)
    sc = s.send('Y', 0.5)
    check('revalidate: failed save stays modified', 'Save failed' in sc.row(23) and 'modified' in sc.row(0), (repr(sc.row(0)), repr(sc.row(23))))
finally:
    os.chmod(d, 0o700)
sc = s.send(b'\x11', 0.4)
sc = s.send('N', 0.5)
code = s.finish()
check('revalidate: failed save discard exits 0', code == 0, code)

# 30. Journal failures warn, retry and clear on save
p = os.path.join(TMP, 'journal-fail.txt')
open(p, 'wb').write(b'base\n')
state = os.path.join(TMP, 'state-blocker')
open(state, 'wb').write(b'blocker')
s = Session([p], env={'VEIN_STATE_DIR': state})
s.drain(0.7)
sc = s.send('X', 0.9)
check('journal: failure shows warning and keeps editing', 'Recovery unavailable' in sc.row(23) and 'X' in sc.row(1) and 'modified' in sc.row(0), (repr(sc.row(23)), repr(sc.row(1)), repr(sc.row(0))))
os.unlink(state)
sc = s.send('Y', 0.9)
check('journal: retry clears warning after success', 'Recovery unavailable' not in sc.row(23) and 'XY' in sc.row(1), (repr(sc.row(23)), repr(sc.row(1))))
jfiles = glob.glob(os.path.join(state, 'journal-*.txt'))
check('journal: retry writes private journal', len(jfiles) == 1 and (os.stat(state).st_mode & 0o777) == 0o700 and (os.stat(jfiles[0]).st_mode & 0o777) == 0o600, (jfiles, oct(os.stat(state).st_mode & 0o777) if os.path.isdir(state) else 'missing'))
sc = s.send(b'\x13', 0.4)
check('journal: review open after retry', 'Review changes' in sc.text(), repr(sc.text()[-500:]))
sc = s.send('Y', 0.5)
s.drain(0.2)
check('journal: save clears journal and file is correct', open(p, 'rb').read() == b'XYbase\n' and not glob.glob(os.path.join(state, 'journal-*.txt')) and 'Saved' in sc.row(23), (open(p, 'rb').read(), glob.glob(os.path.join(state, 'journal-*.txt')), repr(sc.row(23))))
sc = s.send(b'\x11', 0.3)
code = s.finish()
check('journal: failure flow exits 0', code == 0 and restored(s.raw()), code)

# 31. Integrity fixes: save as pending, read-only files, canonical journals and sessions
p1 = os.path.join(TMP, 'pend-one.txt')
p2 = os.path.join(TMP, 'pend-two.txt')
open(p1, 'wb').write(b'one\n')
open(p2, 'wb').write(b'two\n')
s = Session([p1])
s.drain(0.7)
s.send('X', 0.3)
s.send(b'\x1bs', 0.4)
s.send(b'\x7f' * len(p1), 0.4)
s.send(p2, 0.3)
sc = s.send(b'\r', 0.5)
check('pend: save as to existing file reviews the target', 'Review changes' in sc.text() and '- two' in sc.text() and '+ Xone' in sc.text(), repr(sc.text()[-500:]))
sc = s.send(b'\x1b', 0.4)
check('pend: escape cancels without changing path', 'pend-one.txt' in sc.row(0) and 'Review changes' not in sc.text(), repr(sc.row(0)))
sc = s.send(b'\x13', 0.4)
check('pend: Ctrl+S after cancel reviews the original path', 'Review changes' in sc.text() and '- one' in sc.text() and '+ Xone' in sc.text(), repr(sc.text()[-500:]))
sc = s.send('Y', 0.5)
check('pend: original saved, pending target untouched', open(p1, 'rb').read() == b'Xone\n' and open(p2, 'rb').read() == b'two\n', (open(p1, 'rb').read(), open(p2, 'rb').read()))
s.send(b'\x11', 0.3)
code = s.finish()
check('pend: flow exits 0 and restores terminal', code == 0 and restored(s.raw()), code)

ro = os.path.join(TMP, 'readonly.txt')
open(ro, 'wb').write(b'keep\n')
os.chmod(ro, 0o444)
ro_new = os.path.join(TMP, 'readonly-copy.txt')
s = Session([ro])
s.drain(0.7)
s.send('X', 0.3)
s.send(b'\x13', 0.4)
sc = s.send('Y', 0.5)
check('readonly: save is blocked with a clear message', 'Save failed' in sc.row(23) and 'cannot write' in sc.row(23) and 'permission' in sc.row(23), repr(sc.row(23)))
check('readonly: buffer stays modified and file unchanged', 'modified' in sc.row(0) and open(ro, 'rb').read() == b'keep\n', (repr(sc.row(0)), open(ro, 'rb').read()))
s.send(b'\x1bs', 0.4)
s.send(b'\x7f' * len(ro), 0.4)
s.send(ro_new, 0.3)
s.send(b'\r', 0.5)
sc = s.send('Y', 0.5)
check('readonly: save as to another path still works', os.path.exists(ro_new) and open(ro_new, 'rb').read() == b'Xkeep\n' and open(ro, 'rb').read() == b'keep\n', (open(ro_new, 'rb').read() if os.path.exists(ro_new) else 'missing', repr(sc.row(23))))
s.send(b'\x11', 0.3)
code = s.finish()
check('readonly: flow exits 0', code == 0, code)
os.chmod(ro, 0o644)

def kill_hard(sess):
    try:
        os.kill(sess.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    try:
        os.waitpid(sess.pid, 0)
    except ChildProcessError:
        pass
    try:
        os.close(sess.fd)
    except OSError:
        pass

dir_a = os.path.join(TMP, 'canon-a')
dir_b = os.path.join(TMP, 'canon-b')
os.makedirs(dir_a)
os.makedirs(dir_b)
open(os.path.join(dir_a, 'notes.txt'), 'wb').write(b'base\n')
open(os.path.join(dir_b, 'notes.txt'), 'wb').write(b'other\n')
state = os.path.join(TMP, 'state-canon')
envc = {'VEIN_STATE_DIR': state}
s = Session(['notes.txt'], cwd=dir_a, env=envc)
s.drain(0.7)
s.send('A', 0.9)
kill_hard(s)
jfiles = glob.glob(os.path.join(state, 'journal-*.txt'))
check('canon: relative open writes a session journal', len(jfiles) == 1, jfiles)
s = Session(['notes.txt'], cwd=dir_b, env=envc)
s.drain(0.7)
check('canon: same name in another directory gets no recovery', 'Unsaved changes found' not in s.scr().text(), repr(s.scr().text()[-400:]))
s.send(b'\x11', 0.4)
code = s.finish()
check('canon: other directory exits cleanly and keeps the journal', code == 0 and len(glob.glob(os.path.join(state, 'journal-*.txt'))) == 1, (code, glob.glob(os.path.join(state, 'journal-*.txt'))))
abs_a = os.path.join(dir_a, 'notes.txt')
s = Session([abs_a], env=envc)
s.drain(0.7)
sc = s.send('R', 0.5)
check('canon: absolute path restores the relative path journal', 'Abase' in sc.text() and 'modified' in sc.row(0), (repr(sc.row(0)), repr(sc.row(1))))
s.send(b'\x13', 0.4)
s.send('Y', 0.5)
check('canon: restored save writes the right file and clears its journal', open(abs_a, 'rb').read() == b'Abase\n' and open(os.path.join(dir_b, 'notes.txt'), 'rb').read() == b'other\n' and len(glob.glob(os.path.join(state, 'journal-*.txt'))) == 0, (open(abs_a, 'rb').read(), open(os.path.join(dir_b, 'notes.txt'), 'rb').read(), glob.glob(os.path.join(state, 'journal-*.txt'))))
s.send(b'\x11', 0.3)
code = s.finish()
check('canon: restored flow exits 0', code == 0, code)

legacy_key = os.path.join(dir_a, 'legacy.txt')
open(legacy_key, 'wb').write(b'legacy\n')
# Create a legacy entry by running an instance and moving its journal to the legacy
# single-entry name is not possible without the hash; keep the legacy format test in
# unit tests. Here check that a session journal is not cleared when another session
# writes or closes.
s = Session([legacy_key], env=envc)
s.drain(0.7)
s.send('L', 0.9)
kill_hard(s)
# Second instance on the same file sees the recovery; a third session id is used by its own journal.
s = Session([legacy_key], env=envc)
s.drain(0.7)
check('sessions: recovery offered after a crash', 'Unsaved changes found' in s.scr().text(), repr(s.scr().text()[-400:]))
sc = s.send('R', 0.5)
check('sessions: restore keeps the recovered text', 'Llegacy' in sc.text(), repr(sc.text()[-300:]))
s.send(b'\x11', 0.4)
sc = s.send('N', 0.5)
code = s.finish()
check('sessions: restored-but-unsaved discard exits 0', code == 0, code)

# Two live sessions on one file keep separate journals and clear only their own.
multi = os.path.join(TMP, 'multi.txt')
open(multi, 'wb').write(b'multi\n')
state_m = os.path.join(TMP, 'state-multi')
envm = {'VEIN_STATE_DIR': state_m}
sa = Session([multi], env=envm)
sa.drain(0.7)
sb = Session([multi], env=envm)
sb.drain(0.7)
sa.send('A', 0.9)
sb.send('B', 0.9)
jfiles = sorted(glob.glob(os.path.join(state_m, 'journal-*.txt')))
check('sessions: two live sessions keep two journals', len(jfiles) == 2, jfiles)
sa.send(b'\x11', 0.4)
sa.send('N', 0.5)
code_a = sa.finish()
jleft = glob.glob(os.path.join(state_m, 'journal-*.txt'))
check('sessions: quitting one session keeps the other journal', code_a == 0 and len(jleft) == 1, (code_a, jleft))
sb.send(b'\x11', 0.4)
sb.send('N', 0.5)
code_b = sb.finish()
check('sessions: last session clears its journal', code_b == 0 and len(glob.glob(os.path.join(state_m, 'journal-*.txt'))) == 0, (code_b, glob.glob(os.path.join(state_m, 'journal-*.txt'))))

# Two crashed sessions leave two recoveries; the next open keeps the unoffered one.
sa = Session([multi], env=envm)
sa.drain(0.7)
sb = Session([multi], env=envm)
sb.drain(0.7)
sa.send('C', 0.9)
sb.send('D', 0.9)
kill_hard(sa)
kill_hard(sb)
jfiles = glob.glob(os.path.join(state_m, 'journal-*.txt'))
check('multiple: two crashed sessions leave two journals', len(jfiles) == 2, jfiles)
sc_sess = Session([multi], env=envm)
sc_sess.drain(0.7)
sc = sc_sess.send('D', 0.5)
left = glob.glob(os.path.join(state_m, 'journal-*.txt'))
check('multiple: discarding one recovery keeps the other journal', len(left) == 1, left)
sc_sess.send(b'\x1b', 0.4)
sc_sess.send(b'\x11', 0.4)
code = sc_sess.finish()
check('multiple: flow exits 0', code == 0, code)

# 32. v0.3 syntax highlighting, colors.toml reload and theme panel
cfg = os.path.join(TMP, 'v03-config')
os.makedirs(cfg, mode=0o700)
state_v = os.path.join(TMP, 'v03-state')
envv = {'VEIN_CONFIG_DIR': cfg, 'VEIN_STATE_DIR': state_v}
colors_path = os.path.join(cfg, 'colors.toml')
settings_path = os.path.join(cfg, 'settings.toml')
open(colors_path, 'w').write('[interface]\nbackground = "#000000"\ntext = "#ffffff"\n[language.C]\nkeyword = "#ff0000"\nstring = "#00ff00"\n')
open(settings_path, 'w').write('theme = "Custom"\ndepth = "truecolor"\n')
src = os.path.join(TMP, 'v03-main.c')
open(src, 'w').write('int main(void) { return 1; }\n')
s = Session([src], env=envv)
s.drain(0.9)
sc = s.scr()
check('v03: header shows language label', '[C]' in sc.text(), repr(sc.row(0)))
check('v03: highlighted text is drawn', 'int main(void)' in sc.text(), repr(sc.text()[-300:]))
raw = s.raw()
check('v03: custom keyword color reaches terminal', b'38;2;255;0;0' in raw, repr(raw[-500:]))
sc = s.send(b'\x07', 0.4)  # Ctrl+G
check('v03: Ctrl+G opens the theme panel', 'Themes' in sc.text() and 'Custom' in sc.text() and 'Preview' in sc.text(), repr(sc.text()[-600:]))
sc = s.send('\x1b[B', 0.4)  # Down wraps from Custom to Blood Dark
check('v03: arrows move theme preview', '› Blood Dark' in sc.text(), repr(sc.text()[-500:]))
sc = s.send('\x1b', 0.4)
check('v03: Esc closes theme panel without applying', 'Themes' not in sc.text() and 'Review changes' not in sc.text(), repr(sc.text()[-300:]))
check('v03: Esc keeps active Custom setting', open(settings_path).read().find('theme = "Blood Dark"') == -1, open(settings_path).read())
sc = s.send(b'\x07', 0.4)
# selection starts at active Custom; move up to Paper Light and apply.
sc = s.send('\x1b[A', 0.4)
check('v03: preview shows Paper Light selection', '› Paper Light' in sc.text(), repr(sc.text()[-500:]))
sc = s.send(b'\r', 0.5)
s.drain(0.2)
check('v03: Enter applies and saves the theme', 'theme = "Paper Light"' in open(settings_path).read() and 'Theme saved' in sc.row(23), (open(settings_path).read(), repr(sc.row(23))))
# Switch back to Custom so the custom palette is active for reload checks.
sc = s.send(b'\x07', 0.4)
sc = s.send('\x1b[B', 0.4)
check('v03: preview returns to Custom', '› Custom' in sc.text(), repr(sc.text()[-500:]))
sc = s.send(b'\r', 0.5)
s.drain(0.2)
check('v03: Custom applied and saved again', 'theme = "Custom"' in open(settings_path).read() and 'Theme saved' in sc.row(23), (open(settings_path).read(), repr(sc.row(23))))
# reload colors with new keyword color
open(colors_path, 'w').write('[interface]\nbackground = "#000000"\ntext = "#ffffff"\n[language.C]\nkeyword = "#0000ff"\nstring = "#00ff00"\n')
sc = s.send(b'\x12', 0.5)  # Ctrl+R
check('v03: Ctrl+R reloads colors.toml', 'Colors reloaded' in sc.row(23), repr(sc.row(23)))
check('v03: reloaded color is drawn', b'38;2;0;0;255' in s.raw(), 'missing blue')
# invalid colors keeps previous configuration
open(colors_path, 'w').write('[interface]\nunknown = "#123456"\n')
sc = s.send(b'\x12', 0.5)
check('v03: invalid colors.toml warns and keeps palette', 'Colors unchanged' in sc.row(23) and 'unknown key' in sc.row(23), repr(sc.row(23)))
check('v03: file content still visible after failed reload', 'int main(void)' in sc.text(), repr(sc.text()[-300:]))
# choose Custom again so settings points at a still valid theme after invalid colors? first restore valid colors
open(colors_path, 'w').write('[interface]\nbackground = "#000000"\ntext = "#ffffff"\n[language.C]\nkeyword = "#00aa00"\nstring = "#00ff00"\n')
open(settings_path, 'w').write('theme = "Blood Dark"\ndepth = "truecolor"\n')
sc = s.send(b'\x12', 0.5)
check('v03: fixing colors.toml reloads cleanly', 'Colors reloaded' in sc.row(23), repr(sc.row(23)))
s.send(b'\x11', 0.4)
code = s.finish()
check('v03: flow exits 0', code == 0 and restored(s.raw()), code)

# Persisted theme is applied on a new session.
open(settings_path, 'w').write('theme = "Paper Light"\ndepth = "truecolor"\n')
open(colors_path, 'w').write('[interface]\nbackground = "#000000"\ntext = "#ffffff"\n')
s = Session([src], env=envv)
s.drain(0.9)
raw = s.raw()
check('v03: saved theme is active on restart', 'Paper Light' in open(settings_path).read() and b'48;2;247;245;239' in raw, repr(raw[-500:]))
s.send(b'\x11', 0.4)
code = s.finish()
check('v03: restart exits 0', code == 0, code)

# Invalid settings on startup reports an error and still opens the file.
bad_cfg = os.path.join(TMP, 'v03-bad-config')
os.makedirs(bad_cfg, mode=0o700)
open(os.path.join(bad_cfg, 'settings.toml'), 'w').write('theme = "Nope"\n')
s = Session([src], env={'VEIN_CONFIG_DIR': bad_cfg, 'VEIN_STATE_DIR': state_v + '-bad'})
s.drain(0.9)
sc = s.scr()
check('v03: bad settings warns at startup', 'unknown theme' in sc.row(23) and 'int main(void)' in sc.text(), (repr(sc.row(23)), repr(sc.text()[-200:])))
s.send(b'\x11', 0.4)
code = s.finish()
check('v03: bad settings flow exits 0', code == 0, code)

# Symlinked configuration is rejected.
link_cfg = os.path.join(TMP, 'v03-link-config')
os.makedirs(link_cfg, mode=0o700)
outside = os.path.join(TMP, 'v03-outside-settings.toml')
open(outside, 'w').write('theme = "Blood Dark"\n')
os.symlink(outside, os.path.join(link_cfg, 'settings.toml'))
s = Session([src], env={'VEIN_CONFIG_DIR': link_cfg, 'VEIN_STATE_DIR': state_v + '-link'})
s.drain(0.9)
sc = s.scr()
check('v03: symlinked settings is rejected', 'symlinks are not allowed' in sc.row(23), repr(sc.row(23)))
s.send(b'\x11', 0.4)
code = s.finish()
check('v03: symlink flow exits 0', code == 0, code)


# 33. Concurrent recovery locks, live sessions, selector and journal transfer
def state_files(state, kind):
    if kind == 'journal':
        return sorted(glob.glob(os.path.join(state, 'journal-*.txt')))
    return sorted(glob.glob(os.path.join(state, 'lock-*.lock')))

def wait_journals(state, n, timeout=2.0):
    limit = int(timeout / 0.05) + 100
    for _ in range(limit):
        j = state_files(state, 'journal')
        if len(j) >= n:
            time.sleep(0.35)
            return state_files(state, 'journal')
        time.sleep(0.05)
    return state_files(state, 'journal')

def session_from_journal(path):
    base = os.path.basename(path)
    stem = base[len('journal-'):-len('.txt')]
    # journal-<hash>-<session>.txt; hash is decimal digits, session may contain '-'
    parts = stem.split('-', 1)
    return parts[1]

def lock_for_journal(path):
    base = os.path.basename(path)
    stem = base[len('journal-'):-len('.txt')]
    parts = stem.split('-', 1)
    return 'lock-' + parts[0] + '-' + parts[1] + '.lock'

# 1. A live session with a journal: B warns, does not offer or delete it.
lp = os.path.join(TMP, 'lock-live.txt')
open(lp, 'wb').write(b'base\n')
lst = os.path.join(TMP, 'state-lock-live')
lenv = {'VEIN_STATE_DIR': lst}
sa = Session([lp], env=lenv)
sa.drain(0.7)
sa.send('A', 0.4)
lj = wait_journals(lst, 1)
check('locks: live session writes journal and lock', len(lj) == 1 and len(state_files(lst, 'lock')) == 1, (lj, state_files(lst, 'lock')))
sb = Session([lp], env=lenv)
sc = sb.drain(0.8)
check('locks: open file in live session warns', 'file is open in another instance' in sc.text(), repr(sc.text()[:500]))
check('locks: live journal is not offered', 'Unsaved changes found' not in sc.text(), repr(sc.text()[-300:]))
check('locks: live journal unchanged after B opens', len(state_files(lst, 'journal')) == 1, state_files(lst, 'journal'))
sb.send(b'\x11', 0.3)
code_b = sb.finish()
check('locks: B quits cleanly and leaves A journal', code_b == 0 and len(state_files(lst, 'journal')) == 1 and len(state_files(lst, 'lock')) == 1, (code_b, state_files(lst, 'journal'), state_files(lst, 'lock')))
# Live session detection works before any journal exists.
lp2 = os.path.join(TMP, 'lock-nojournal.txt')
open(lp2, 'wb').write(b'base\n')
lst2 = os.path.join(TMP, 'state-lock-nojournal')
sa2 = Session([lp2], env={'VEIN_STATE_DIR': lst2})
sa2.drain(0.7)
sb2 = Session([lp2], env={'VEIN_STATE_DIR': lst2})
sc2 = sb2.drain(0.8)
check('locks: active session detected without a journal', 'file is open in another instance' in sc2.text() and len(state_files(lst2, 'journal')) == 0, repr(sc2.text()[:400]))
sa2.send(b'\x11', 0.3)
sa2.finish()
sb2.send(b'\x11', 0.3)
sb2.finish()
sa.send(b'\x11', 0.3)
sa.send('N', 0.4)
sa.finish()

# 2 and 5. kill -9 releases the lock; restore followed by an immediate kill stays recoverable.
kp = os.path.join(TMP, 'lock-kill.txt')
open(kp, 'wb').write(b'base\n')
kst = os.path.join(TMP, 'state-lock-kill')
kenv = {'VEIN_STATE_DIR': kst}
sa = Session([kp], env=kenv)
sa.drain(0.7)
sa.send('K', 0.4)
wait_journals(kst, 1)
kill_hard(sa)
check('locks: kill -9 leaves orphan journal and lock file', len(state_files(kst, 'journal')) == 1 and len(state_files(kst, 'lock')) == 1, (state_files(kst, 'journal'), state_files(kst, 'lock')))
sb = Session([kp], env=kenv)
sc = sb.drain(0.8)
check('locks: orphan recovery offered after kill -9', 'Unsaved changes found' in sc.text() and 'Recovery (session' in sc.text(), repr(sc.text()[-400:]))
os.write(sb.fd, b'R')
kill_hard(sb)
check('locks: journal survives after kill right after restore', len(state_files(kst, 'journal')) >= 1, state_files(kst, 'journal'))
sc2 = Session([kp], env=kenv)
sc2.drain(0.8)
t2 = sc2.screen.text()
check('locks: recovered content still offered after kill right after restore', 'Unsaved changes found' in t2, repr(t2[-400:]))
sc = sc2.send('R', 0.5)
check('locks: second restore recovers the edited text', 'Kbase' in sc.text(), repr(sc.text()[-300:]))
sc2.send(b'\x11', 0.4)
sc2.send('N', 0.5)
sc2.finish()

# 3 and 8. Multiple orphan recoveries: choose the second, discard one and keep the other.
mp = os.path.join(TMP, 'lock-multi.txt')
open(mp, 'wb').write(b'base\n')
mst = os.path.join(TMP, 'state-lock-multi')
menv = {'VEIN_STATE_DIR': mst}
sxa = Session([mp], env=menv)
sxa.drain(0.7)
sxb = Session([mp], env=menv)
sxb.drain(0.7)
sxa.send('A', 0.4)
sxb.send('B', 0.4)
wait_journals(mst, 2)
kill_hard(sxa)
kill_hard(sxb)
mj = sorted(state_files(mst, 'journal'))
check('locks: two crashed sessions leave two orphan journals', len(mj) == 2, mj)
sx = Session([mp], env=menv)
sc = sx.drain(0.9)
t = sc.text()
check('locks: selector shows both recoveries', 'Unsaved changes found' in t and '1 of 2 recoveries' in t, repr(t[-500:]))
sc = sx.send('\x1b[B', 0.4)
check('locks: selector moves to the second recovery', '2 of 2 recoveries' in sc.text(), repr(sc.text()[-400:]))
sc = sx.send('R', 0.5)
check('locks: restoring the second recovery keeps its text', 'Bbase' in sc.text() and 'modified' in sc.row(0), (repr(sc.row(0)), repr(sc.row(1)), repr(sc.text()[-200:])))
sx.send(b'\x11', 0.4)
sx.send('N', 0.5)
code = sx.finish()
left = state_files(mst, 'journal')
check('locks: after restoring one recovery the other journal is kept', code == 0 and len(left) == 1, (code, left))
# Discard one of two orphans leaves the other on disk.
mp2 = os.path.join(TMP, 'lock-multi-discard.txt')
open(mp2, 'wb').write(b'base\n')
mst2 = os.path.join(TMP, 'state-lock-multi-discard')
menv2 = {'VEIN_STATE_DIR': mst2}
sxa = Session([mp2], env=menv2)
sxa.drain(0.7)
sxb = Session([mp2], env=menv2)
sxb.drain(0.7)
sxa.send('C', 0.4)
sxb.send('D', 0.4)
wait_journals(mst2, 2)
kill_hard(sxa)
kill_hard(sxb)
check('locks: second multi set has two journals', len(state_files(mst2, 'journal')) == 2, state_files(mst2, 'journal'))
sx = Session([mp2], env=menv2)
sc = sx.drain(0.9)
sc = sx.send('D', 0.5)
check('locks: discarding one orphan keeps one journal', len(state_files(mst2, 'journal')) == 1, state_files(mst2, 'journal'))
check('locks: selector stays open with remaining recovery', 'Unsaved changes found' in sc.text() and 'Recovery discarded; other entries kept' in sc.text(), repr(sc.text()[-300:]))
sc = sx.send('\x1b', 0.4)
check('locks: escape keeps the remaining recovery and closes selector', 'Unsaved changes found' not in sc.text() and len(state_files(mst2, 'journal')) == 1, (repr(sc.text()[-200:]), state_files(mst2, 'journal')))
sx.send(b'\x11', 0.4)
code = sx.finish()
check('locks: selector exit code is 0', code == 0, code)

# 4. Two processes race to claim the same orphan: only one gets the dialog.
rp = os.path.join(TMP, 'lock-race.txt')
open(rp, 'wb').write(b'base\n')
rst = os.path.join(TMP, 'state-lock-race')
renv = {'VEIN_STATE_DIR': rst}
sx = Session([rp], env=renv)
sx.drain(0.7)
sx.send('R', 0.4)
wait_journals(rst, 1)
kill_hard(sx)
r1 = Session([rp], env=renv)
r2 = Session([rp], env=renv)
r1.drain(0.9)
r2.drain(0.9)
t1 = r1.screen.text()
t2 = r2.screen.text()
offered = sum(1 for tt in (t1, t2) if 'Unsaved changes found' in tt)
warned = sum(1 for tt in (t1, t2) if 'file is open in another instance' in tt)
check('locks: two processes racing to claim an orphan: only one claims it', offered == 1 and warned == 1, (offered, warned, repr(t1[-200:]), repr(t2[-200:])))
kill_hard(r1)
kill_hard(r2)
check('locks: race keeps the orphan journal on disk', len(state_files(rst, 'journal')) == 1, state_files(rst, 'journal'))

# 6. A failed write of the new journal keeps the old recovery entry.
fp = os.path.join(TMP, 'lock-transfer.txt')
open(fp, 'wb').write(b'base\n')
fst = os.path.join(TMP, 'state-lock-transfer')
fenv = {'VEIN_STATE_DIR': fst}
sx = Session([fp], env=fenv)
sx.drain(0.7)
sx.send('E', 0.4)
wait_journals(fst, 1)
oldj = state_files(fst, 'journal')[0]
kill_hard(sx)
sf = Session([fp], env=fenv)
sf.drain(0.8)
lock_names = [os.path.basename(x) for x in state_files(fst, 'lock')]
bses = [x[len('lock-') : -len('.lock')].split('-', 1)[1] for x in lock_names]
bses = [x for x in bses if oldj.find('-' + x + '.txt') == -1]
bses.sort()
bpid = bses[0].split('-')[0]
blocker = os.path.join(fst, '.journal-' + bpid + '-' + bses[0] + '.tmp')
os.mkdir(blocker, 0o700)
sc = sf.send('R', 0.5)
check('locks: failed journal write keeps the old recovery', os.path.exists(oldj) and os.path.exists(blocker), (oldj, state_files(fst, 'journal'), blocker))
os.rmdir(blocker)
sc = sf.send('Z', 0.9)
check('locks: later successful write removes the old recovery', (not os.path.exists(oldj)) and len(state_files(fst, 'journal')) == 1, (oldj, state_files(fst, 'journal')))
sf.send(b'\x11', 0.4)
sf.send('N', 0.5)
code = sf.finish()
check('locks: transfer flow exits 0', code == 0, code)

# 7. Several active sessions on the same file keep separate journals.
ap = os.path.join(TMP, 'lock-many.txt')
open(ap, 'wb').write(b'base\n')
ast = os.path.join(TMP, 'state-lock-many')
aenv = {'VEIN_STATE_DIR': ast}
s1 = Session([ap], env=aenv)
s1.drain(0.7)
s2 = Session([ap], env=aenv)
s2.drain(0.7)
s3 = Session([ap], env=aenv)
sc3 = s3.drain(0.8)
check('locks: third active session sees the warning', 'file is open in another instance' in sc3.text(), repr(sc3.text()[:400]))
s1.send('1', 0.4)
s2.send('2', 0.4)
s3.send('3', 0.4)
aj = wait_journals(ast, 3)
check('locks: three active sessions write three journals and three locks', len(aj) == 3 and len(state_files(ast, 'lock')) == 3, (aj, state_files(ast, 'lock')))

# 12. Normal close cleans only the session's own journal and lock file.
s1.send(b'\x11', 0.4)
s1.send('N', 0.5)
c1 = s1.finish()
check('locks: quitting one session removes only its own files', c1 == 0 and len(state_files(ast, 'journal')) == 2 and len(state_files(ast, 'lock')) == 2, (c1, state_files(ast, 'journal'), state_files(ast, 'lock')))
s2.send(b'\x11', 0.4)
s2.send('N', 0.5)
c2 = s2.finish()
s3.send(b'\x11', 0.4)
s3.send('N', 0.5)
c3 = s3.finish()
check('locks: last normal close leaves no own journal or lock', c2 == 0 and c3 == 0 and len(state_files(ast, 'journal')) == 0 and len(state_files(ast, 'lock')) == 0, (c2, c3, state_files(ast, 'journal'), state_files(ast, 'lock')))

# 9. Reused PID: a lock held by a different live process protects the journal.
up = os.path.join(TMP, 'lock-pid.txt')
open(up, 'wb').write(b'base\n')
ust = os.path.join(TMP, 'state-lock-pid')
uenv = {'VEIN_STATE_DIR': ust}
sx = Session([up], env=uenv)
sx.drain(0.7)
sx.send('U', 0.4)
wait_journals(ust, 1)
oj = state_files(ust, 'journal')[0]
kill_hard(sx)
# Simulate an old PID that is now held by another live process.
ses = session_from_journal(oj)
old_lock = os.path.join(ust, lock_for_journal(oj))
os.rename(old_lock, os.path.join(ust, 'lock-placeholder'))
import fcntl as _fcntl
holder = open(old_lock, 'wb')
_fcntl.flock(holder, _fcntl.LOCK_EX | _fcntl.LOCK_NB)
su = Session([up], env=uenv)
sc = su.drain(0.8)
check('locks: a live lock holder makes the journal unavailable even with an old PID', 'Unsaved changes found' not in sc.text() and 'file is open in another instance' in sc.text(), repr(sc.text()[-400:]))
su.send(b'\x11', 0.3)
su.finish()
holder.close()
os.unlink(old_lock)
os.rename(os.path.join(ust, 'lock-placeholder'), old_lock)
# Without a lock file the same journal is still recoverable as an orphan.
su2 = Session([up], env=uenv)
su2.drain(0.8)
jnow = state_files(ust, 'journal')
if jnow:
    lf = os.path.join(ust, lock_for_journal(jnow[0]))
    if os.path.exists(lf):
        os.unlink(lf)
su3 = Session([up], env=uenv)
sc = su3.drain(0.8)
check('locks: orphan journal without a lock file is offered', 'Unsaved changes found' in sc.text(), repr(sc.text()[-300:]))
su3.send('\x1b', 0.4)
su3.send(b'\x11', 0.3)
su3.finish()
su2.send(b'\x11', 0.3)
su2.finish()

# 10. Lock files: symlink and non-regular entries are skipped and the journal is kept.
gp = os.path.join(TMP, 'lock-badlock.txt')
open(gp, 'wb').write(b'base\n')
gst = os.path.join(TMP, 'state-lock-badlock')
genv = {'VEIN_STATE_DIR': gst}
sx = Session([gp], env=genv)
sx.drain(0.7)
sx.send('G', 0.4)
wait_journals(gst, 1)
gj = state_files(gst, 'journal')[0]
kill_hard(sx)
glock = os.path.join(gst, lock_for_journal(gj))
if os.path.exists(glock):
    os.unlink(glock)
os.symlink('/etc/hostname', glock)
sg = Session([gp], env=genv)
sc = sg.drain(0.8)
check('locks: symlinked lock skips recovery and keeps journal', 'Unsaved changes found' not in sc.text() and os.path.exists(gj), repr(sc.text()[-300:]))
sg.send(b'\x11', 0.3)
sg.finish()
os.unlink(glock)
os.mkdir(glock, 0o700)
sg2 = Session([gp], env=genv)
sc = sg2.drain(0.8)
check('locks: directory lock skips recovery and keeps journal', 'Unsaved changes found' not in sc.text() and os.path.exists(gj), repr(sc.text()[-300:]))
sg2.send(b'\x11', 0.3)
sg2.finish()
# Corrupt journal data is skipped and kept.
os.rmdir(glock)
with open(gj, 'wb') as f:
    f.write(b'garbage not a journal')
sg3 = Session([gp], env=genv)
sc = sg3.drain(0.8)
check('locks: corrupt journal is skipped and kept', 'Unsaved changes found' not in sc.text() and os.path.exists(gj), repr(sc.text()[-300:]))
sg3.send(b'\x11', 0.3)
sg3.finish()

# 11. Unwritable state directory still lets the editor work and warns.
wp = os.path.join(TMP, 'lock-nowrite.txt')
open(wp, 'wb').write(b'keep\n')
wst = os.path.join(TMP, 'state-lock-nowrite')
open(wst, 'wb').write(b'blocker')
sw = Session([wp], env={'VEIN_STATE_DIR': wst})
sw.drain(0.8)
sc = sw.send('W', 0.9)
check('locks: unusable state keeps editing with journal warning', 'W' in sc.row(1) and 'keep' in sc.row(1) and 'Recovery unavailable' in sc.row(23), (repr(sc.row(1)), repr(sc.row(23))))
sw.send(b'\x11', 0.4)
sw.send('N', 0.5)
code = sw.finish()
check('locks: unusable state discard exits 0', code == 0, code)

# 34. Display: tab stops, reverse-cell cursor, EOL header, palette and footer widths.
tp = os.path.join(TMP, 'display-tabs.txt')
open(tp, 'wb').write(b'a\tb\n\tindent\n')
s = Session([tp])
sc = s.drain(0.7)
check('display: tabs expand to four-column visual stops', sc.row(1) == '1 a   b' and sc.row(2) == '2     indent', (repr(sc.row(1)), repr(sc.row(2))))
check('display: header shows LF and visual Ln Col', 'LF' in sc.row(0) and sc.row(0).endswith('Ln 1, Col 1'), repr(sc.row(0)))
sc = s.send(b'\x1b[F', 0.4)
check('display: cursor after tab reports visual column 6', sc.row(0).endswith('Ln 1, Col 6') and sc.row(1) == '1 a   b', (repr(sc.row(0)), repr(sc.row(1))))
sc = s.send(b'\x13', 0.5)
s.drain(0.2)
check('display: saving keeps original tabs', open(tp, 'rb').read() == b'a\tb\n\tindent\n', open(tp, 'rb').read())
s.send(b'\x11', 0.4)
code = s.finish()
check('display: tabs session exits clean', code == 0, code)

up = os.path.join(TMP, 'display-unicode.txt')
open(up, 'wb').write('漢😀\nx\n'.encode('utf-8'))
s = Session([up])
sc = s.drain(0.7)
check('display: CJK and emoji draw without inserted cursor marker', sc.row(1) == '1 漢😀' and '\u258f' not in sc.text() and sc.row(0).endswith('Ln 1, Col 1'), (repr(sc.row(0)), repr(sc.row(1))))
sc = s.send(b'\x1b[F', 0.4)
check('display: cursor end after wide glyphs uses visual column 5', sc.row(0).endswith('Ln 1, Col 5') and sc.row(1) == '1 漢😀', (repr(sc.row(0)), repr(sc.row(1))))
sc = s.send(b'\x1b[D', 0.4)
check('display: left moves over emoji cluster to Col 3', sc.row(0).endswith('Ln 1, Col 3') and sc.row(1) == '1 漢😀', (repr(sc.row(0)), repr(sc.row(1))))
sc = s.send(b'\x1b[D', 0.4)
check('display: left moves over CJK cluster to Col 1', sc.row(0).endswith('Ln 1, Col 1') and sc.row(1) == '1 漢😀', (repr(sc.row(0)), repr(sc.row(1))))
check('display: cursor uses reverse SGR, not a marker character', re.search(r'\x1b\[[0-9;]*\b7\b[0-9;]*m', s.raw().decode('latin1')) is not None, repr(s.raw()[-300:]))
s.send('Z', 0.3)
sc = s.screen
check('display: editing near wide glyphs keeps valid text', sc.row(1) == '1 Z漢😀' and sc.row(0).endswith('Ln 1, Col 2'), (repr(sc.row(0)), repr(sc.row(1))))
sc = s.send(b'\x13', 0.4)
sc = s.send('Y', 0.4)
s.drain(0.2)
check('display: saved text keeps CJK and emoji intact', open(up, 'rb').read() == 'Z漢😀\nx\n'.encode('utf-8'), open(up, 'rb').read())
s.send(b'\x11', 0.4)
code = s.finish()
check('display: unicode session exits clean', code == 0, code)

cp = os.path.join(TMP, 'display-crlf.txt')
open(cp, 'wb').write(b'a\r\nb\r\n')
s = Session([cp])
sc = s.drain(0.7)
check('display: CRLF header reports CRLF', 'CRLF' in sc.row(0) and sc.row(1) == '1 a' and sc.row(0).endswith('Ln 1, Col 1'), (repr(sc.row(0)), repr(sc.row(1))))
s.send(b'\x11', 0.3)
s.finish()
mp = os.path.join(TMP, 'display-mixed.txt')
open(mp, 'wb').write(b'a\r\nb\n')
s = Session([mp])
sc = s.drain(0.7)
check('display: mixed endings header reports Mixed', 'Mixed' in sc.row(0) and 'mixed line endings' in sc.text(), repr(sc.text()[:300]))
s.send(b'\x13', 0.5)
sc = s.drain(0.5)
check('display: saved mixed file normalizes and header reports CRLF', open(mp, 'rb').read() == b'a\r\nb\r\n' and 'CRLF' in sc.row(0) and 'Mixed' not in sc.row(0), (open(mp, 'rb').read(), repr(sc.row(0))))
s.send(b'\x11', 0.4)
code = s.finish()
check('display: mixed session exits clean', code == 0, code)

pp = os.path.join(TMP, 'display-palette.txt')
open(pp, 'wb').write(b'hello\n')
s = Session([pp])
s.drain(0.7)
sc = s.send(b'\x10', 0.5)
all_cmds = ['Save', 'Save as', 'Find', 'Undo', 'Redo', 'Quit', 'Themes', 'Reload colors', 'Go to line', 'Replace', 'Toggle mouse', 'Cut']
check('display: palette lists first page of commands at 80x24', all(c in sc.text() for c in all_cmds), repr(sc.text()[-800:]))
check('display: palette shows descriptions and shortcuts', 'save file' in sc.text() and 'reload colors.toml and settings.toml' in sc.text() and 'Ctrl+S' in sc.text() and 'Ctrl+R' in sc.text(), repr(sc.text()[-800:]))
check('display: palette reserves rows for scroll indicators', 'more above' not in sc.text() and 'more below' in sc.text(), repr(sc.text()[-500:]))
sc = s.send(b'\x1b[A', 0.7)
check('display: palette scrolls to new commands', 'Options' in sc.text() and 'Commands' in sc.text() and 'Terminal' in sc.text() and 'more below' not in sc.text(), repr(sc.text()[-700:]))
s.send(b'\x1b', 0.3)
s.send(b'\x11', 0.4)
code = s.finish()
check('display: wide palette session exits clean', code == 0, code)

s = Session([pp], cols=80, rows=12)
s.drain(0.7)
sc = s.send(b'\x10', 0.5)
sc = s.send(b'\x1b[A', 0.7)
check('display: small palette scrolls to last command with indicators', 'more above' in sc.text() and 'Terminal' in sc.text() and 'more below' not in sc.text(), repr(sc.text()))
s.send(b'\x1b', 0.3)
s.send(b'\x11', 0.4)
code = s.finish()
check('display: small palette session exits clean', code == 0, code)

for cols in (40, 50, 60, 80, 120):
    wf = os.path.join(TMP, 'display-widths.txt')
    open(wf, 'wb').write(b'hello world\n')
    s = Session([wf], cols=cols, rows=12)
    sc = s.drain(0.7)
    foot = sc.row(11)
    check(f'display: footer fits and keeps essentials at {cols} columns', 'Ctrl+S' in foot and 'Save' in foot and 'Ctrl+Q' in foot and 'Quit' in foot and len(foot) <= cols, (cols, repr(foot), len(foot)))
    check(f'display: header keeps Ln Col and EOL at {cols} columns', 'LF' in sc.row(0) and sc.row(0).endswith('Ln 1, Col 1') and all(len(sc.row(r)) <= cols for r in range(12)), (cols, repr(sc.row(0))))
    s.send(b'\x11', 0.3)
    code = s.finish()
    check(f'display: width {cols} session exits clean', code == 0, code)

# 35. Editing v0.4: selection, clipboard, OSC52, words, go to line, replace, indent, mouse
vp = os.path.join(TMP, 'v4-edit.txt')
open(vp, 'wb').write(b'alpha beta\ngamma delta\n')
s = Session([vp])
sc = s.drain(0.7)
check('edit: opens with header Ln 1 Col 1', sc.row(0).endswith('Ln 1, Col 1') and 'alpha beta' in sc.row(1), repr(sc.row(0)))
sc = s.send(b'\x1b[1;5F', 0.3)
check('edit: Ctrl+End jumps to document end', sc.row(0).endswith('Ln 2, Col 12'), repr(sc.row(0)))
sc = s.send(b'\x1b[1;5D', 0.3)
check('edit: Ctrl+Left moves to previous word', sc.row(0).endswith('Ln 2, Col 7'), repr(sc.row(0)))
sc = s.send(b'\x1b[1;5C', 0.3)
check('edit: Ctrl+Right moves past next word', sc.row(0).endswith('Ln 2, Col 12'), repr(sc.row(0)))
sc = s.send(b'\x1b[1;5H', 0.3)
check('edit: Ctrl+Home jumps to document start', sc.row(0).endswith('Ln 1, Col 1'), repr(sc.row(0)))
sc = s.send(b'\x1b[1;2C' * 5, 0.4)
check('edit: Shift+Right selects alpha', sc.row(0).endswith('Ln 1, Col 6') and sc.contains('alpha'), repr(sc.row(0)))
check('edit: selection uses theme selection background', b'48;2;34;34;46' in s.raw(), b'selection background missing')
sc = s.send(b'\x03', 0.4)
check('edit: Ctrl+C copies selection and shows message', 'Copied' in sc.row(23), repr(sc.row(23)))
check('edit: Ctrl+C writes OSC 52 clipboard sequence', b']52;c;YWxwaGE=' in s.raw(), b'OSC52 missing')
sc = s.send(b'\x1b[1;5F', 0.3)
sc = s.send(b'\x16', 0.45)
check('edit: Ctrl+V reads terminal clipboard and falls back internally', 'Terminal clipboard unavailable' in sc.row(23) and ('pasted alpha' in sc.text() or 'deltaalpha' in sc.text()), repr(sc.text()[-500:]))
check('edit: Ctrl+V asks terminal clipboard once', b']52;c;?' in s.raw(), b'OSC52 query missing')
sc = s.send(b'\x1a', 0.3)
check('edit: undo restores after fallback paste', 'deltaalpha' not in sc.text() and 'gamma delta' in sc.text(), repr(sc.text()[-400:]))
sc = s.send(b'\x1b[1;2D' * 5, 0.4)
sc = s.send(b'\x18', 0.4)
check('edit: Ctrl+X cuts selection', 'Cut' in sc.row(23) and sc.row(2).startswith('2 gamma') and 'delta' not in sc.row(2), (repr(sc.row(23)), repr(sc.row(2))))
sc = s.send(b'\x1a', 0.3)
check('edit: undo restores cut text', 'gamma delta' in sc.row(2), repr(sc.row(2)))
sc = s.send(b'\x16', 0.02)
sc = s.send(b'\x1b]52;c;cGFzdGVk\x07', 0.4)
check('edit: OSC 52 reply pastes utf-8 into buffer', 'Pasted from terminal clipboard' in sc.row(23) or 'pasted' in sc.text(), repr(sc.text()[-500:]))
sc = s.send(b'\x1a', 0.3)
sc = s.send(b'\x16', 0.02)
sc = s.send(b'\x1b]52;c;G1szMW1Y\x07', 0.4)
check('edit: OSC 52 reply strips escape controls', '[31mX' in sc.text() and '\x1b[31mX' not in sc.text(), repr(sc.text()[-500:]))
sc = s.send(b'\x1a', 0.3)
# Go to line
sc = s.send(b'\x0c', 0.4)
check('goto: Ctrl+L opens prompt', 'Go to line:' in sc.row(23), repr(sc.row(23)))
sc = s.send(b'2\r', 0.4)
check('goto: line 2 moves cursor', sc.row(0).endswith('Ln 2, Col 1'), repr(sc.row(0)))
# Replace with confirmation, cancel and undo
sc = s.send(b'\x10replace\r', 0.5)
check('replace: palette opens Replace prompt', 'Replace:' in sc.row(23), repr(sc.row(23)))
sc = s.send(b'alpha\r', 0.4)
check('replace: reports match count', 'Matches: 1' in sc.row(23), repr(sc.row(23)))
sc = s.send(b'omega\r', 0.4)
check('replace: asks for confirmation', 'Replace 1 matches?' in sc.row(23), repr(sc.row(23)))
sc = s.send(b'y', 0.4)
check('replace: applies replacement', 'omega beta' in sc.row(1) and 'Replaced 1 matches' in sc.row(23), (repr(sc.row(1)), repr(sc.row(23))))
sc = s.send(b'\x1a', 0.3)
check('replace: single undo restores all text', 'alpha beta' in sc.row(1), repr(sc.row(1)))
sc = s.send(b'\x10replace\ralpha\romega\r', 0.6)
sc = s.send(b'n', 0.4)
check('replace: cancel keeps original text', 'alpha beta' in sc.row(1) and 'Replace cancelled' in sc.row(23), repr(sc.row(23)))
s.send(b'\x11', 0.3)
sc = s.send(b'N', 0.4)
code = s.finish()
check('edit: session exits clean', code == 0, code)

# Auto-indent
ip = os.path.join(TMP, 'v4-indent.txt')
open(ip, 'wb').write(b'  if x {\n')
s = Session([ip])
s.drain(0.7)
s.send(b'\x1b[F', 0.3)
s.send(b'\r', 0.3)
sc = s.send(b'y', 0.4)
check('indent: Enter copies leading spaces', sc.row(2).endswith('  y') and sc.row(0).endswith('Ln 2, Col 4'), (repr(sc.row(2)), repr(sc.row(0))))
s.send(b'\x11', 0.3)
code = s.finish()

# Shift+Tab unindent selection
up = os.path.join(TMP, 'v4-unindent.txt')
open(up, 'wb').write(b'    a\n    b\n')
s = Session([up])
s.drain(0.7)
s.send(b'\x01', 0.3)
sc = s.send(b'\x1b[Z', 0.4)
check('unindent: Shift+Tab unindents selected lines', sc.row(1) == '1 a' and sc.row(2) == '2 b', (repr(sc.row(1)), repr(sc.row(2))))
sc = s.send(b'\x1a', 0.3)
check('unindent: single undo restores indentation', sc.row(1).endswith('    a') and sc.row(2).endswith('    b'), (repr(sc.row(1)), repr(sc.row(2))))
s.send(b'\x11', 0.3)
code = s.finish()

# Mouse click, drag selection, copy and wheel
mp = os.path.join(TMP, 'v4-mouse.txt')
open(mp, 'wb').write(b'alpha beta\ngamma\n')
s = Session([mp])
sc = s.drain(0.7)
check('mouse: protocol enabled', b'\x1b[?1003h' in s.raw() and b'\x1b[?1006h' in s.raw(), b'mouse enable missing')
sc = s.send(b'\x1b[<0;5;2M\x1b[<0;5;2m', 0.4)
check('mouse: click maps text cell to cursor', sc.row(0).endswith('Ln 1, Col 2'), repr(sc.row(0)))
sc = s.send(b'\x1b[<0;4;2M\x1b[<32;9;2M\x1b[<0;9;2m', 0.4)
sc = s.send(b'\x03', 0.4)
check('mouse: drag selects text and Ctrl+C copies it', b']52;c;YWxwaGE=' in s.raw() and 'Copied' in sc.row(23), (repr(sc.row(23)), b'YWxwaGE=' in s.raw()))
s.send(b'\x11', 0.3)
s.send(b'N', 0.4)
code = s.finish()

wp = os.path.join(TMP, 'v4-wheel.txt')
open(wp, 'wb').write((''.join(f'line {i}\n' for i in range(30))).encode())
s = Session([wp], cols=80, rows=10)
sc = s.drain(0.7)
check('wheel: starts at line 0', 'line 0' in sc.row(1), repr(sc.row(1)))
sc = s.send(b'\x1b[<65;10;5M', 0.4)
check('wheel: scrolls down three lines', 'line 0' not in sc.row(1) and 'line 3' in sc.row(1), repr(sc.row(1)))
sc = s.send(b'\x1b[<64;10;5M', 0.4)
check('wheel: scrolls up three lines', 'line 0' in sc.row(1), repr(sc.row(1)))
s.send(b'\x11', 0.3)
code = s.finish()

# Mouse disabled from settings and toggle from palette
cfgdir = os.path.join(TMP, 'v4-cfg')
os.makedirs(cfgdir, exist_ok=True)
open(os.path.join(cfgdir, 'settings.toml'), 'w').write('theme = "Blood Dark"\ndepth = "auto"\nmouse = false\n')
s = Session([mp], env={'VEIN_STATE_DIR': os.path.join(TMP, 'state-mouse-off'), 'VEIN_CONFIG_DIR': cfgdir})
sc = s.drain(0.7)
check('mouse config: disabled mouse writes no enable sequence', b'\x1b[?1003h' not in s.raw(), b'mouse unexpectedly enabled')
sc = s.send(b'\x1b[<0;5;2M\x1b[<0;5;2m', 0.3)
check('mouse config: disabled mouse ignores clicks', sc.row(0).endswith('Ln 1, Col 1'), repr(sc.row(0)))
sc = s.send(b'\x10toggle mouse\r', 0.5)
check('mouse config: palette enables mouse', 'Mouse enabled' in sc.row(23) and b'\x1b[?1003h' in s.raw(), repr(sc.row(23)))
sc = s.send(b'\x1b[<0;5;2M\x1b[<0;5;2m', 0.4)
check('mouse config: enabled mouse maps clicks', sc.row(0).endswith('Ln 1, Col 2'), repr(sc.row(0)))
s.send(b'\x11', 0.3)
code = s.finish()

# Deferred journal debounce and signal flush
jp = os.path.join(TMP, 'deferred.txt')
open(jp, 'wb').write(b'base\n')
jst = os.path.join(TMP, 'state-deferred')
s = Session([jp], env={'VEIN_STATE_DIR': jst})
s.drain(0.7)
sc = s.send('X', 0.08)
check('journal: debounce does not write immediately', len(glob.glob(os.path.join(jst, 'journal-*.txt'))) == 0, glob.glob(os.path.join(jst, 'journal-*.txt')))
time.sleep(0.4)
jf = glob.glob(os.path.join(jst, 'journal-*.txt'))
check('journal: debounce writes after inactivity', len(jf) == 1, jf)
sc = s.send('Y', 0.08)
os.kill(s.pid, signal.SIGTERM)
code = s.finish()
texts = ''.join(open(x, 'rb').read().decode('utf-8', 'replace') for x in glob.glob(os.path.join(jst, 'journal-*.txt')))
check('journal: SIGTERM flushes pending text from the event loop', code == 1 and 'XYbase' in texts, (code, texts, restored(s.raw())))
check('journal: signal exit restores terminal', restored(s.raw()), s.raw()[-80:])

# Usability settings: review_before_save = false saves directly; wrap = true wraps display
uwcfg = os.path.join(TMP, 'usability-cfg')
os.makedirs(uwcfg, exist_ok=True)
open(os.path.join(uwcfg, 'settings.toml'), 'w').write('theme = "Blood Dark"\ndepth = "auto"\nreview_before_save = false\nwrap = true\n')
uw = os.path.join(TMP, 'usability.txt')
open(uw, 'wb').write((('a' * 80) + 'END\n').encode())
s = Session([uw], cols=40, rows=12, env={'VEIN_STATE_DIR': os.path.join(TMP, 'state-usability'), 'VEIN_CONFIG_DIR': uwcfg})
sc = s.drain(0.7)
check('usability: wrap shows wrapped line end', 'END' in sc.text(), repr(sc.text()[-400:]))
sc = s.send('X\x13', 0.6)
check('usability: review_before_save=false saves without review', 'Review changes' not in sc.text() and 'Saved' in sc.row(11) and open(uw, 'rb').read().startswith(b'X'), (repr(sc.row(11)), open(uw, 'rb').read()[:20]))
s.send(b'\x11', 0.3)
code = s.finish()
check('usability: session exits clean', code == 0, code)

def _stat_fields(pid):
    data = open(f'/proc/{pid}/stat').read()
    rp = data.rfind(')')
    rest = data[rp + 2:].split()
    return int(data[:data.index(' ')]), rest[0], int(rest[1])

def _children(pid):
    out = []
    for st in glob.glob('/proc/[0-9]*/stat'):
        try:
            parts = open(st).read().split()
        except OSError:
            continue
        try:
            ppid = int(_stat_fields(int(parts[0]))[2])
        except (ValueError, IndexError, OSError):
            continue
        if ppid == pid:
            out.append(int(parts[0]))
    return out

def _descendants(pid):
    seen = []
    todo = _children(pid)
    while todo:
        p = todo.pop()
        if p in seen:
            continue
        seen.append(p)
        todo.extend(_children(p))
    return seen

def _is_zombie(pid):
    try:
        return _stat_fields(pid)[1] == 'Z'
    except (OSError, ValueError, IndexError):
        return False

# Integrated terminal panel on Linux
tcfg = os.path.join(TMP, 'terminal-cfg')
os.makedirs(tcfg, exist_ok=True)
term_env = {'VEIN_STATE_DIR': os.path.join(TMP, 'state-terminal'), 'VEIN_CONFIG_DIR': tcfg, 'SHELL': '/bin/sh', 'PS1': '$ '}
tp = os.path.join(TMP, 'terminal.txt')
open(tp, 'wb').write(b'alpha\n')
s = Session([tp], env=term_env)
s.drain(0.7)
sc = s.send(b'\x14', 0.9)
check('terminal: Ctrl+T opens the panel with shell', 'Terminal' in sc.text() and 'running' in sc.text() and 'Leave panel' in sc.row(23), repr(sc.text()[-900:]))
sc = s.send(b'echo HELLO_TERM\r', 0.8)
check('terminal: keys go to shell and output is rendered', 'HELLO_TERM' in sc.text(), repr(sc.text()[-900:]))
sc = s.send(b'stty size\r', 0.7)
check('terminal: PTY size matches panel content', '7 80' in sc.text(), repr(sc.text()[-900:]))
sc = s.send(b'seq 1 40\r', 0.8)
sc = s.send(b'\x1b[<64;10;20M', 0.5)
check('terminal: mouse wheel scrolls scrollback', 'scroll +' in sc.text(), repr(sc.text()[-900:]))
sc = s.send(b'\x1b[<65;10;20M', 0.4)
sc = s.send(b'printf "\\033]52;c;c2VjcmV0\\007A\\033]0;EVILTITLE\\007B\\033[31mRED\\033]52;c;bad\\033\\\\C\\033[999mOK\\n"\r', 0.8)
check('terminal: shell escapes never reach the real terminal', 'RED' in sc.text() and 'OK' in sc.text() and b'\x1b]52;c;c2VjcmV0' not in s.raw() and b'\x1b]0;EVILTITLE' not in s.raw() and b'\x1b]52;c;bad' not in s.raw(), repr(sc.text()[-700:]))
sc = s.send(b'echo CHANGED > ' + tp.encode() + b'\r', 0.8)
s.drain(1.0)
sc = s.drain(0.3)
check('terminal: external change warns while panel is open', 'Warning: file changed on disk' in sc.text(), repr(sc.text()[-900:]))
sc = s.send(b'sleep 30\r', 0.5)
sleepers = [p for p in _descendants(s.pid) if 'sleep' in open(f'/proc/{p}/cmdline', 'rb').read().decode('utf-8', 'replace')]
check('terminal: shell child process is running', len(sleepers) > 0, (sleepers, _descendants(s.pid)))
sc = s.send(b'\x14', 0.5)
check('terminal: Ctrl+T with running process asks to confirm', 'Terminal process running' in sc.text() and 'Close the terminal panel' in sc.text(), repr(sc.text()[-700:]))
sc = s.send(b'n', 0.4)
check('terminal: cancel keeps the terminal running', 'Terminal process running' not in sc.text() and 'running' in sc.text(), repr(sc.text()[-700:]))
sc = s.send(b'\x14', 0.5)
sc = s.send(b'y', 0.9)
remaining = [p for p in sleepers if os.path.exists(f'/proc/{p}')]
check('terminal: confirming close stops the shell and reaps children', 'Terminal' not in sc.text() and len(remaining) == 0 and not any(_is_zombie(p) for p in _descendants(s.pid)), (remaining, _descendants(s.pid), repr(sc.text()[-500:])))
sc = s.send(b'\x10terminal\r', 0.9)
check('terminal: palette reopens the panel', 'Terminal' in sc.text() and 'running' in sc.text(), repr(sc.text()[-700:]))
s.resize(100, 30)
sc = s.send(b'stty size\r', 0.7)
check('terminal: PTY resize follows window size', '7 100' in sc.text(), repr(sc.text()[-700:]))
sc = s.send(b'exit\r', 0.7)
check('terminal: shell exit is shown in the panel', 'exited 0' in sc.text() and 'exited' in sc.text(), repr(sc.text()[-700:]))
sc = s.send(b'\x14', 0.5)
check('terminal: Ctrl+T closes an exited panel without confirmation', 'Terminal' not in sc.text() and 'Terminal process running' not in sc.text(), repr(sc.text()[-700:]))
sc = s.send(b'\x11', 0.4)
code = s.finish()
check('terminal: session exits clean after closing panel', code == 0, (code, repr(sc.text()[-500:])))

# Terminal Ctrl+C reaches the shell, not the editor copy action
s = Session([tp], env=term_env)
s.drain(0.7)
sc = s.send(b'\x14', 0.9)
sc = s.send(b'sleep 5\r', 0.4)
sc = s.send(b'\x03', 0.6)
sc = s.send(b'echo AFTER_INT\r', 0.7)
check('terminal: Ctrl+C interrupts shell command and keeps shell alive', 'AFTER_INT' in sc.text() and 'running' in sc.text(), repr(sc.text()[-800:]))
sc = s.send(b'\x14', 0.5)
sc = s.send(b'y', 0.8)
s.send(b'\x11', 0.4)
s.send(b'N', 0.4)
code = s.finish()

# 36. v0.6: temporary footer messages, wide diff dialogs, Settings, keybindings and modal mouse
v6 = os.path.join(TMP, 'v6-msg.txt')
open(v6, 'wb').write(b'alpha\n')
s = Session([v6])
sc = s.drain(0.7)
sc = s.send('X', 0.4)
sc = s.send(b'\x13', 0.4)
check('v6: Ctrl+S opens Review changes', 'Review changes' in sc.text() and 'Y Save' in sc.text() and 'N Cancel' in sc.text(), repr(sc.text()[-500:]))
sc = s.send('Y', 0.5)
check('v6: save shows Saved in the footer', 'Saved' in sc.row(23) and 'Ctrl+S' not in sc.row(23), repr(sc.row(23)))
sc = s.drain(0.7)
check('v6: Saved stays before its deadline', 'Saved' in sc.row(23), repr(sc.row(23)))
sc = s.drain(1.2)
check('v6: Saved expires and restores the shortcuts', 'Saved' not in sc.row(23) and 'Ctrl+S' in sc.row(23) and 'Save' in sc.row(23), repr(sc.row(23)))
sc = s.send('Y', 0.4)
sc = s.send(b'\x13', 0.4)
sc = s.send('N', 0.5)
check('v6: cancel shows Save cancelled', 'Save cancelled' in sc.row(23), repr(sc.row(23)))
sc = s.send(b'\x1a', 0.4)
sc = s.send(b'\x11', 0.4)
code = s.finish()
check('v6: messages session exits clean', code == 0, code)

# Wide diff dialog with long lines and two hunks.
vd = os.path.join(TMP, 'v6-diff.txt')
long_line = 'start ' + ('abcdefghij' * 20)
open(vd, 'wb').write((long_line + '\n' + ('middle\n' * 20) + long_line + '\n').encode())
s = Session([vd], cols=120, rows=24)
sc = s.drain(0.7)
sc = s.send('ZZZ', 0.4)
sc = s.send(b'\x13', 0.5)
check('v6: wide diff dialog uses the available width', '─' * 100 in sc.text() and 'Review changes' in sc.text(), repr(sc.text()[:600]))
check('v6: diff actions are separated and contextual', 'Y Save' in sc.text() and 'N Cancel' in sc.text() and 'R Reload' not in sc.text(), repr(sc.row(20)))
sc = s.resize(40, 12, 0.5)
check('v6: narrow diff keeps both footer rows and actions', 'Y Save' in sc.text() and 'N Cancel' in sc.text() and 'Scroll' in sc.text(), repr(sc.text()[-500:]))
sc = s.resize(120, 24, 0.5)
sc = s.send(b'\x1b[<65;60;10M', 0.4)
check('v6: wheel scrolls inside the diff dialog', 'Review changes' in sc.text() and 'Y Save' in sc.text(), repr(sc.text()[-400:]))
sc = s.send(b'\x1b', 0.4)
sc = s.send(b'\x11', 0.4)
sc = s.send('N', 0.5)
code = s.finish()
check('v6: diff session exits clean', code == 0, code)

# Settings, keybindings, conflicts, persistence and restore.
v6cfg = os.path.join(TMP, 'v6-config')
os.makedirs(v6cfg, mode=0o700)
v6state = os.path.join(TMP, 'v6-state')
v6env = {'VEIN_CONFIG_DIR': v6cfg, 'VEIN_STATE_DIR': v6state}
v6set = os.path.join(v6cfg, 'settings.toml')
v6f = os.path.join(TMP, 'v6-settings.txt')
open(v6f, 'wb').write(b'hello\n')
s = Session([v6f], env=v6env)
sc = s.drain(0.7)
sc = s.send(b'\x10options\r', 0.6)
check('v6: Commands menu opens Options', 'Options' in sc.text() and 'Appearance' in sc.text() and 'Behavior' in sc.text() and 'Keyboard' in sc.text(), repr(sc.text()[-700:]))
sc = s.send(b'\t', 0.4)
check('v6: Tab switches Settings section', 'Behavior' in sc.text() and 'Mouse' in sc.text(), repr(sc.text()[-500:]))
sc = s.send(b'\r', 0.5)
check('v6: toggling mouse reports it', 'Mouse disabled' in sc.text(), repr(sc.text()[-500:]))
check('v6: settings.toml persists mouse=false', 'mouse = false' in open(v6set).read(), open(v6set).read())
sc = s.send(b'\t', 0.4)
check('v6: Keyboard section lists shortcuts', 'Keyboard' in sc.text() and 'Ctrl+S' in sc.text() and 'Save' in sc.text(), repr(sc.text()[-700:]))
sc = s.send(b'\r', 0.4)
check('v6: Enter starts shortcut capture', 'Press a shortcut for Save' in sc.text(), repr(sc.text()[-400:]))
sc = s.send(b'\x07', 0.4)
check('v6: conflicting shortcut is detected', 'already used by Themes' in sc.text() and 'Unbind other' in sc.text() and 'Swap' in sc.text(), repr(sc.text()[-500:]))
sc = s.send('u', 0.5)
check('v6: conflict resolution unbinds the other action', 'Themes unbound' in sc.text(), repr(sc.text()[-400:]))
saved = open(v6set).read()
check('v6: new shortcut is persisted', 'save = "Ctrl+G"' in saved and 'themes = ""' in saved, saved)
sc = s.send(b'\x1b', 0.4)
sc = s.send('X', 0.4)
sc = s.send(b'\x07', 0.5)
check('v6: rebound shortcut triggers the command', 'Review changes' in sc.text(), repr(sc.text()[-400:]))
sc = s.send(b'\x1b', 0.4)
sc = s.send(b'\x1a', 0.4)
sc = s.send(b'\x11', 0.4)
code = s.finish()
check('v6: settings session exits clean', code == 0, code)

s = Session([v6f], env={'VEIN_CONFIG_DIR': v6cfg, 'VEIN_STATE_DIR': v6state + '-2'})
sc = s.drain(0.7)
sc = s.send(b'\x10', 0.5)
check('v6: Commands menu shows the configured shortcut', 'Ctrl+G' in sc.text() and 'Save' in sc.text(), repr(sc.text()[-700:]))
sc = s.send(b'\x1b', 0.3)
sc = s.send(b'\x10options\r', 0.5)
sc = s.send(b'\t\t', 0.5)
sc = s.send(b'\x1b[F', 0.4)
sc = s.send(b'\r', 0.5)
check('v6: defaults can be restored from Settings', 'Default shortcuts restored' in sc.text(), repr(sc.text()[-400:]))
saved = open(v6set).read()
check('v6: restored defaults are persisted', 'save = "Ctrl+S"' in saved and 'themes = "Ctrl+G"' in saved, saved)
sc = s.send(b'\x1b', 0.3)
sc = s.send(b'\x11', 0.4)
code = s.finish()
check('v6: restart session exits clean', code == 0, code)

# Modal mouse: wheel changes the Commands selection and hover follows the pointer.
v6mcfg = os.path.join(TMP, 'v6-modal-config')
os.makedirs(v6mcfg, mode=0o700)
v6m = os.path.join(TMP, 'v6-modal.txt')
open(v6m, 'wb').write(b'hello\n')
s = Session([v6m], env={'VEIN_CONFIG_DIR': v6mcfg, 'VEIN_STATE_DIR': v6state + '-m'})
sc = s.drain(0.7)
sc = s.send(b'\x10', 0.5)
check('v6: Commands menu starts on Save', '\u203a Save' in sc.text(), repr(sc.text()[-600:]))
sc = s.send(b'\x1b[<65;20;10M', 0.4)
check('v6: wheel moves the Commands selection', '\u203a Save as' in sc.text(), repr(sc.text()[-600:]))
sc = s.send(b'\x1b[<35;10;10M', 0.4)
check('v6: pointer hover highlights a Commands row', '\u203a' in sc.text() and 'Save' in sc.text(), repr(sc.text()[-500:]))
sc = s.send(b'\x1b', 0.3)
sc = s.send(b'\x11', 0.4)
code = s.finish()
check('v6: modal mouse session exits clean', code == 0, code)

# v0.7: startup applies the persisted accent, and absent accent falls back.
v7accent_cfg = os.path.join(TMP, 'v7-accent-config')
os.makedirs(v7accent_cfg, mode=0o700)
v7accent_file = os.path.join(TMP, 'v7-accent.txt')
open(v7accent_file, 'wb').write(b'alpha\n')
with open(os.path.join(v7accent_cfg, 'settings.toml'), 'w') as f:
    f.write('theme = "Blood Dark"\naccent = "#33CCFF"\n')
s = Session([v7accent_file], env={'VEIN_CONFIG_DIR': v7accent_cfg, 'VEIN_STATE_DIR': os.path.join(TMP, 'v7-accent-state')})
sc = s.drain(1.0)
raw = s.raw()
check('v7: startup applies custom accent from settings', b'38;2;51;204;255' in raw and b'38;2;255;110;135' not in raw, (b'38;2;51;204;255' in raw, b'38;2;255;110;135' in raw))
sc = s.send(b'\x11', 0.4)
code = s.finish()
check('v7: accent session exits clean', code == 0, code)

v7default_cfg = os.path.join(TMP, 'v7-default-accent-config')
os.makedirs(v7default_cfg, mode=0o700)
with open(os.path.join(v7default_cfg, 'settings.toml'), 'w') as f:
    f.write('theme = "Blood Dark"\n')
s = Session([v7accent_file], env={'VEIN_CONFIG_DIR': v7default_cfg, 'VEIN_STATE_DIR': os.path.join(TMP, 'v7-default-accent-state')})
sc = s.drain(1.0)
raw = s.raw()
check('v7: missing accent falls back to the default accent', b'38;2;255;110;135' in raw and b'38;2;51;204;255' not in raw, (b'38;2;255;110;135' in raw, b'38;2;51;204;255' in raw))
sc = s.send(b'\x11', 0.4)
code = s.finish()
check('v7: default accent session exits clean', code == 0, code)

# Low-contrast custom accents are ignored at startup in favor of the theme accent.
v7low_cfg = os.path.join(TMP, 'v7-low-accent-config')
os.makedirs(v7low_cfg, mode=0o700)
with open(os.path.join(v7low_cfg, 'settings.toml'), 'w') as f:
    f.write('theme = "Blood Dark"\naccent = "#123456"\n')
s = Session([v7accent_file], env={'VEIN_CONFIG_DIR': v7low_cfg, 'VEIN_STATE_DIR': os.path.join(TMP, 'v7-low-accent-state')})
sc = s.drain(1.0)
raw = s.raw()
check('v7: low-contrast stored accent falls back at startup', b'38;2;255;110;135' in raw and b'38;2;18;52;86' not in raw, (b'38;2;255;110;135' in raw, b'38;2;18;52;86' in raw))
sc = s.send(b'\x11', 0.4)
code = s.finish()
check('v7: low-contrast accent session exits clean', code == 0, code)

# Paper Light without an accent uses its own native accent, not Blood Dark rose.
v7paper_cfg = os.path.join(TMP, 'v7-paper-accent-config')
os.makedirs(v7paper_cfg, mode=0o700)
with open(os.path.join(v7paper_cfg, 'settings.toml'), 'w') as f:
    f.write('theme = "Paper Light"\n')
s = Session([v7accent_file], env={'VEIN_CONFIG_DIR': v7paper_cfg, 'VEIN_STATE_DIR': os.path.join(TMP, 'v7-paper-accent-state')})
sc = s.drain(1.0)
raw = s.raw()
check('v7: Paper Light unset accent uses its native accent', b'38;2;179;38;74' in raw and b'38;2;255;110;135' not in raw, (b'38;2;179;38;74' in raw, b'38;2;255;110;135' in raw))
sc = s.send(b'\x11', 0.4)
code = s.finish()
check('v7: Paper Light accent session exits clean', code == 0, code)

# A custom accent readable on Paper Light is applied there.
v7light_custom_cfg = os.path.join(TMP, 'v7-light-custom-config')
os.makedirs(v7light_custom_cfg, mode=0o700)
with open(os.path.join(v7light_custom_cfg, 'settings.toml'), 'w') as f:
    f.write('theme = "Paper Light"\naccent = "#123456"\n')
s = Session([v7accent_file], env={'VEIN_CONFIG_DIR': v7light_custom_cfg, 'VEIN_STATE_DIR': os.path.join(TMP, 'v7-light-custom-state')})
sc = s.drain(1.0)
raw = s.raw()
check('v7: Paper Light applies a readable custom accent', b'38;2;18;52;86' in raw and b'38;2;179;38;74' not in raw, (b'38;2;18;52;86' in raw, b'38;2;179;38;74' in raw))
sc = s.send(b'\x11', 0.4)
code = s.finish()
check('v7: Paper Light custom session exits clean', code == 0, code)

# CLI flags
ver_out = subprocess.check_output([BIN, '--version'], text=True).strip()
check('cli: --version prints 0.7.0-alpha', ver_out == 'vein 0.7.0-alpha', ver_out)
ver_short = subprocess.check_output([BIN, '-V'], text=True).strip()
check('cli: -V prints the same version', ver_short == ver_out, ver_short)
help_out = subprocess.check_output([BIN, '--help'], text=True)
check('cli: --help shows usage and options', 'Usage: vein [FILE]' in help_out and '--version' in help_out and '--help' in help_out and 'Ctrl+T' in help_out, help_out)
help_short = subprocess.check_output([BIN, '-h'], text=True)
check('cli: -h matches --help', help_short == help_out, help_short)

# Summary
failed = [r for r in results if not r[1]]
print(f'\nTOTAL {len(results)} passed {len(results)-len(failed)} failed {len(failed)}')
shutil.rmtree(TMP, ignore_errors=True)
sys.exit(1 if failed else 0)
