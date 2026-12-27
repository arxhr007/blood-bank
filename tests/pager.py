#!/usr/bin/env python3
"""Drives bless through a pretend terminal and reads the screen back. Usage: tests/pager.py [BIN_DIR]"""
import fcntl, os, pty, re, select, signal, struct, subprocess, sys, tempfile, termios, time

BIN = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "bin")
failed = 0

def check(name, ok, detail=""):
    global failed
    failed += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {name}" + ("" if ok else f"  {detail!r}"[:900]))

class Term:
    """Just enough of a terminal: cursor home, clear to end of line, and text."""
    def __init__(self, args, rows=10, cols=40, stdin=None, cwd=None):
        self.rows, self.cols, self.raw = rows, cols, b""
        self.fd, slave = pty.openpty()
        self.size(rows, cols)
        self.before = termios.tcgetattr(slave)
        def own():
            os.setsid()
            fcntl.ioctl(1, termios.TIOCSCTTY, 0)
        self.p = subprocess.Popen([f"{BIN}/bless", *args], stdin=slave if stdin is None else stdin, stdout=slave, stderr=slave, preexec_fn=own, cwd=cwd)
        self.slave = slave
    def size(self, rows, cols):
        self.rows, self.cols = rows, cols
        fcntl.ioctl(self.fd, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))
    def pump(self, quiet):
        end = time.time() + quiet
        while time.time() < end:
            if select.select([self.fd], [], [], 0.01)[0]:
                self.raw += os.read(self.fd, 65536)
                end = time.time() + quiet
    def screen(self):
        text = self.raw.decode("utf8", "replace")
        text = text[text.rfind("\x1b[?1049h") + 1:]
        lines = [""] * (self.rows + 1); y = 0; x = 0
        for m in re.finditer(r"\x1b\[(\??[\d;]*)([A-Za-z])|(\r)|(\n)|([^\x1b])", text):
            if m[2] == "H": y = x = 0
            elif m[2] == "K": lines[y] = lines[y][:x]
            elif m[3]: x = 0
            elif m[4]: y = min(y + 1, self.rows)
            elif m[5]:
                lines[y] = lines[y][:x].ljust(x) + m[5] + lines[y][x + 1:]; x += 1
        return lines[:self.rows]
    def keys(self, k, quiet=0.12):
        os.write(self.fd, k.encode()); self.pump(quiet)
        return self.screen()
    def end(self, k="q"):
        if k: os.write(self.fd, k.encode())
        try:
            code = self.p.wait(3)
        except subprocess.TimeoutExpired:
            self.p.kill(); code = "stuck"
        self.pump(0.05)
        restored = termios.tcgetattr(self.slave) == self.before
        shown = self.raw.endswith(b"\x1b[?25h\x1b[?1049l") or b"\x1b[?1049h" not in self.raw
        os.close(self.fd); os.close(self.slave)
        return code, restored and shown

def numbers(a, b): return [f"line {i}" for i in range(a, b + 1)]

with tempfile.TemporaryDirectory() as d:
    f = f"{d}/f"
    open(f, "w").write("".join(f"line {i}\n" for i in range(1, 101)))
    t = Term(["f"], cwd=d); t.pump(0.3); s = t.screen()
    check("first screen", s[:9] == numbers(1, 9) and s[9] == "f  lines 1-9 of 100", s)
    for key, want in (" ", 9), ("j", 10), ("k", 9), ("\x1b[B", 10), ("b", 2), ("b", 1), ("k", 1), ("\x1b[6~", 9), ("d", 13), ("u", 9), ("50G", 50), ("G", 92), (" ", 92), ("j", 92), ("\x1b[A", 91), ("g", 1), ("5j", 6), ("\x1b[F", 92), ("\x1b[H", 1):
        s = t.keys(key)
        check(f"key {key!r} shows line {want}", s[:9] == numbers(want, want + 8), s)
    s = t.keys("G"); check("the end is marked", s[9].endswith("END"), s)
    s = t.keys("g/line 7\r"); check("search finds", s[0] == "line 7", s)
    s = t.keys("n"); check("n goes on", s[0] == "line 70", s)
    s = t.keys("N"); check("N goes back", s[0] == "line 7", s)
    s = t.keys("?LINE\r"); check("capitals must match", s[0] == "line 7" and "not found" in s[9], s)
    s = t.keys("/zzz\x7f\x7f\x7f55\r"); check("backspace edits a search", s[0] == "line 55" , s)
    s = t.keys("/abc\x1b"); check("escape leaves a search", s[0] == "line 55" and s[9].startswith("f "), s)
    t.size(6, 20); t.pump(0.8); s = t.screen(); check("a new window size is noticed", s[:5] == numbers(55, 59) and s[5].startswith("f "), s)
    check("q quits and puts the terminal right", t.end() == (0, True))
    t = Term(["f"], cwd=d); t.pump(0.3); check("Ctrl-C quits", t.end("\x03") == (0, True))
    t = Term(["f"], cwd=d); t.pump(0.3); t.p.send_signal(signal.SIGTERM); check("SIGTERM puts the terminal right", t.end("") == (143, True))

    open(f"{d}/w", "w").write("a" * 100 + "\nshort\n" + "tail\n" * 20)
    t = Term(["w"], cwd=d); t.pump(0.3); s = t.screen()
    check("long lines fold", s[:4] == ["a" * 40, "a" * 40, "a" * 20, "short"], s)
    s = t.keys("j"); check("scrolling goes row by row", s[:3] == ["a" * 40, "a" * 20, "short"], s)
    s = t.keys("k"); check("and back", s[:4] == ["a" * 40, "a" * 40, "a" * 20, "short"], s)
    t.end()
    t = Term(["-S", "-N", "w"], cwd=d); t.pump(0.3); s = t.screen()
    check("-S cuts, -N numbers", s[:2] == ["      1 " + "a" * 32, "      2 short"], s); t.end()
    t = Term(["-RiX", "f"], cwd=d); t.pump(0.3); t.keys("j"); code = t.end()
    check("-X stays on the normal screen", code[0] == 0 and b"1049" not in t.raw and b"line 2" in t.raw and t.raw.endswith(b"\x1b[10;1H\x1b[K\x1b[?25h"), (code, t.raw[-200:]))
    open(f"{d}/short", "w").write("one\ntwo\n")
    t = Term(["-FRX", "short"], cwd=d)
    check("-FRX, as git runs less", t.end("") == (0, True) and b"one\r\ntwo\r\n" in t.raw, t.raw)
    t = Term(["f", "w"], cwd=d); t.pump(0.3); s = t.keys("]f"); check("]f shows the next file", s[3] == "short" and "2 of 2" in s[9], s)
    s = t.keys("]f"); check("there is no third file", "no more files" in s[9], s); s = t.keys("[f"); check("[f goes back", s[0] == "line 1", s); t.end()

    open(f"{d}/evil", "wb").write(b"\x1b]0;title\x07\x1b[2J\xff\n\x1b[31mred\x1b[0m\n")
    t = Term(["evil"], cwd=d); t.pump(0.3); s = t.screen()
    check("a file cannot drive the terminal", s[0] == "^[]0;title^G^[[2J<FF>" and s[1] == "red" and b"\x1b]0" not in t.raw and b"\x1b[2J" not in t.raw and b"\x1b[31mred" in t.raw, s); t.end()

    slow = subprocess.Popen(["sh", "-c", "seq 3; sleep 0.7; seq 4 200; sleep 30"], stdout=subprocess.PIPE, start_new_session=True)
    t = Term([], stdin=slow.stdout); t.pump(0.3); s = t.screen(); check("a slow pipe shows what it has", s[:3] == ["1", "2", "3"], s)
    t.pump(0.9); s = t.screen(); check("and fills up", s[:9] == [str(i) for i in range(1, 10)], s)
    s = t.keys("G", 0.8); check("waiting for the end can be stopped", "reading" in s[9], s)
    s = t.keys("\x03", 0.3); check("with Ctrl-C", "stopped" in s[9] and t.p.poll() is None, s)
    check("and then quit", t.end() == (0, True)); os.killpg(slow.pid, 9)
    endless = subprocess.Popen(["yes"], stdout=subprocess.PIPE)
    t = Term([], stdin=endless.stdout); t.pump(0.3); t.keys("G", 0.1); s = t.keys("\x03", 0.4); check("an endless pipe can be stopped", s[0] == "y" and "stopped" in s[9], s)
    check("an endless pipe can be quit", t.end() == (0, True)); endless.kill()
    t = Term([], stdin=open(f)); t.pump(0.3); s = t.keys("G"); check("standard input from a file", s[:9] == numbers(92, 100), s); t.end()

    open(f"{d}/tiny", "w").write("one\ntwo\n"); open(f"{d}/none", "w").close()
    t = Term(["-F", "tiny"], cwd=d); check("-F prints a short text and leaves", t.end("") == (0, True) and b"one\r\ntwo\r\n" in t.raw and b"1049" not in t.raw, t.raw)
    t = Term(["none"], cwd=d); t.pump(0.3); s = t.keys("G "); check("an empty file", s[0] == "~" and "empty" in s[9], s); check("quits too", t.end() == (0, True))
    t = Term(["missing"], cwd=d); check("a missing file is reported", t.end("") == (1, True) and b"No such file" in t.raw, t.raw)
    p = subprocess.run([f"{BIN}/bless", f, "-"], input=b"\xffmore", capture_output=True, timeout=5)
    check("without a terminal it copies", p.stdout == open(f, "rb").read() + b"\xffmore" and p.returncode == 0)
    with open(f"{d}/big", "w") as g: g.writelines(f"row {i}\n" for i in range(2_000_000))
    t = Term(["big"], cwd=d); a = time.time(); t.pump(0.1)
    while not t.screen()[0] and time.time() - a < 5: t.pump(0.02)
    first = time.time() - a; a = time.time(); s = t.keys("G", 0.3)
    while s[8] != "row 1999999" and time.time() - a < 10: t.pump(0.05); s = t.screen()
    check("a 2 million line file", s[8] == "row 1999999" and first < 1, s); print(f"     opens in {first:.2f} s, reaches the end in {time.time() - a:.2f} s"); t.end()
sys.exit(1 if failed else 0)
