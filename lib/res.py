#!/usr/bin/env python3
"""a res — resume agents: bare = interactive pick; save/show/restore = tmux snapshot across a reboot (a resume/a snap = same cmd).
claude/codex/agy/grok resume their session (claude launch id goes stale on compaction), `a ssh` host windows reconnect, rest reopen
as shells. Restore fires on session-create (tm_ensure_sess); A_SNAP_SESSION overrides. sway: AT MOST ONE foot+firefox (5 foots squashed ws1, 9/11)."""
import sys, os, json, glob, re, socket, subprocess, time

DEV = socket.gethostname()
TMS = os.environ.get("A_SNAP_SESSION", "a")
HOME = os.path.expanduser("~")
GIT = HOME + "/a/adata/git"
LOC = HOME + "/a/adata/local"
SNAPDIR = f"{LOC}/sessions"                           # machine-rewritten: local, never git (Sean 09-11); .prev = undo
SNAP = f"{SNAPDIR}/{DEV}.json"
PROJ = HOME + "/.claude/projects"
PD = lambda cwd: PROJ + "/" + "".join(c if c.isalnum() else "-" for c in cwd)
ID = re.compile(r"--(?:resume|session-id)[ =]+([0-9a-f-]{36})")
UUID = re.compile(r"[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}")
TXT = r'"type":"text","text":"((?:[^"\\]|\\.)*)"'
try: CF = open(GIT + "/workspace/config.txt").read()
except OSError: CF = ""
C = dict(re.findall(r"^m_(\w+): *(.*)", CF, re.M))
MF = "".join(f" --{k} {C[k]}" for k in ("model", "effort") if C.get(k)) if C.get("agent", "claude") == "claude" else ""
RESUME = {"claude": f"claude --dangerously-skip-permissions{MF} --resume %s; exec bash",
          "codex": "codex resume --last; exec bash", "agy": "agy --dangerously-skip-permissions -c; exec bash",
          "grok": "grok --always-approve --continue; exec bash"}
DG = HOME + "/a/adata/primary/git"
try: roots = open(DG+"/.source").read()
except OSError: roots = ""
HOST = (DG if roots[:1]!='T' and 'S' in roots else GIT)+"/ssh/%s.txt"


LINUX = os.path.isdir("/proc")
PS = {}
def _out(*a): return subprocess.run(a, capture_output=True, text=True).stdout


def _ps():                                            # populate PS on platforms without /proc (macOS)
    PS.clear(); PS.update((p[0], (p[1], "".join(p[2:]))) for l in _out("ps", "-axww", "-o", "pid=,ppid=,command=").splitlines() if len(p := l.split(None, 2)) > 1)


def _children(pid):
    if LINUX:
        try: return open(f"/proc/{pid}/task/{pid}/children").read().split()
        except OSError: return []
    return [p for p, (pp, _c) in PS.items() if pp == pid]


def _cmdline(pid):
    if LINUX:
        try: return open(f"/proc/{pid}/cmdline", "rb").read().decode("utf-8", "replace")
        except OSError: return ""
    return PS.get(str(pid), ("", ""))[1]


def tree(pid):
    s = [str(pid)]
    for p in s: [s.append(c) for c in _children(p) if c not in s]
    return s


def agent(pids):
    for p in (t for pid in pids for t in tree(pid)):  # match the LAUNCHED BINARY, never a prompt substring:
        cl = _cmdline(p)                              # every agent carries the tool-list in argv, so "x in cl" false-matches
        for tk in cl.split("\0")[:2]:                 # argv[0:2] = exe (+ `node <script>`); the prompt sits later
            b = os.path.basename(tk)
            if b in RESUME:
                if b == "claude":                     # live id from claude's own pid file (argv --resume goes stale on /clear; guessing newest-in-cwd resumed a headless book run as fable/max, 10-09)
                    try: return ("claude", json.load(open(f"{HOME}/.claude/sessions/{p}.json"))["sessionId"])
                    except (OSError, ValueError, KeyError): m = ID.search(cl); return ("claude", m.group(1) if m else "")
                return (b, "")
    return (None, "")


def have(sid): return sid and (glob.glob(f"{PROJ}/*/{sid}.jsonl") or [""])[0]


def windows():                                        # all panes: claude may be off the active pane after `a done` splits
    w = {}
    for l in _out("tmux", "list-panes", "-s", "-t", TMS, "-F", "#{window_id}\t#{window_name}\t#{pane_current_path}\t#{pane_pid}\t#{pane_start_command}").splitlines():
        i, n, cwd, pid, sc = (l.split("\t", 4) + [""] * 5)[:5]
        w.setdefault(i, [i, n, cwd, [], sc])[3].append(pid)
    return list(w.values())


def save():
    if os.popen("tmux show -gv @res 2>/dev/null").read().strip()!="1":restore();os.system("tmux set -g @res 1");return  # @res gate: restore before a save can overwrite the snapshot (fresh server = @res unset)
    if not LINUX: _ps()
    info = [(wid, n, cwd, *agent(pid), sc) for wid, n, cwd, pid, sc in windows()]
    if not info: print("x no windows — snapshot kept"); return []
    jobs = []
    for wid, name, cwd, kind, sid, sc in info:
        if "a i" in sc: continue
        cmd = ""
        if kind == "claude": cmd = RESUME["claude"] % sid if have(sid) else ""
        elif kind: cmd = RESUME[kind]
        elif "hold.sh" in sc: cmd = sc              # parked (a res park) → restore the holder: lazy resume
        elif os.path.exists(HOST % name): cmd = "a ssh %s; exec bash" % name
        jobs.append({"window": name, "cwd": cwd, "cmd": cmd,
                     "preview": (_preview(sid) if cmd and sid else "") or _pane_tail(wid)})  # bake tail → syncs cross-device; pane tail when transcript is silent
    os.makedirs(SNAPDIR, exist_ok=True)
    gui = gui_save() or _snap().get("gui", [])   # sway down: keep last known gui
    with open(SNAP + ".tmp", "w") as f: json.dump(dict(host=DEV, session=TMS, jobs=jobs, gui=gui), f, indent=1); f.flush(); os.fsync(f.fileno())   # synced: a hard stop emptied SNAP (12-02)
    if os.path.exists(SNAP): os.replace(SNAP, SNAP + ".prev")
    os.replace(SNAP + ".tmp", SNAP)
    print(f"✓ snapshot {len(jobs)} window(s) + {len(gui)} gui · {time.strftime('%Y-%m-%d %H:%M')} → {SNAP}")
    for j in jobs: print(f"   {j['window']:16.16} {(j['cmd'].split() or ['(shell)'])[0]:8.8} {j['preview'][:56]}")
    try: park()
    except Exception as e: print("x park:", e)    # a park bug must never break the snapshot pass (one timer runs save+park)
    return jobs


HOLD = """#!/bin/bash
# a hold — parked agent (a res park): kB placeholder in the pane; visiting the window (or any key) resumes it
printf '\\033[?1004h'
tail -n8 "$1" 2>/dev/null
printf '\\n⏸ parked %s · visit or key resumes\\n' "$3"
IFS= read -rsn1 -d ''; while IFS= read -rsn1 -t 0.1; do :; done
printf '\\033[?1004l'
exec bash -c "$2"
"""

def _hold(f=LOC + "/hold.sh"): open(f + "~", "w").write(HOLD); os.replace(f + "~", f); return f   # rename: live holders keep their inode

def _presume(kind, pids, cwd):   # non-claude resume: (shell cmd, transcript file for the idle clock) else (None, None)
    cls = [_cmdline(t) for pid in pids for t in tree(pid)]
    ids = UUID.findall(" ".join(cls).replace("\0", " ")) if kind else []
    if kind == "codex":                               # explicit uuid in argv, else newest rollout recorded for this cwd
        for f in sorted(glob.glob(HOME + "/.codex/sessions/*/*/*/rollout-*.jsonl"), key=os.path.getmtime, reverse=True)[:40]:
            try: m = json.loads(open(f).readline())["payload"]
            except (OSError, ValueError, KeyError): continue   # rollout mid-write or old schema — not this one, keep scanning
            if m["session_id"] in ids or (not ids and m.get("cwd") == cwd): return f"codex resume {m['session_id']}; exec bash", f
    if kind == "agy":                                 # agy's own cwd → conversation map (what -c resumes)
        try: sid = ids[0] if ids else json.load(open(HOME + "/.gemini/antigravity-cli/cache/last_conversations.json"))[cwd]
        except (OSError, ValueError, KeyError): return None, None   # no conversation map or cwd never used — nothing safe to resume
        return f"agy --dangerously-skip-permissions --conversation {sid}; exec bash", None
    if kind == "grok": return (f"grok --always-approve --resume {ids[0]}; exec bash" if ids else RESUME["grok"]), None
    for cl in cls:   # a m native agent: FILE = the agent
        cl = cl.split("\0")
        if os.path.basename(cl[0]) == "a" and cl[1:2] == ["m"] and len(cl) > 2 and cl[2] != "new":
            return f"a m {cl[2]}", f"{GIT}/m/agents/{cl[2]}.txt"
    return None, None

def park(target=None):                                # cold agent → holder in its own pane (sleeping tabs); `a res park <win>` parks one now
    try: sec = int(os.environ.get("A_PARK_SEC") or 60 * int((re.search(r"^park_min: *(\d+)", CF, re.M) or (0, "60"))[1]))
    except ValueError: sec = 3600                     # park_min: minutes, 0 = off; A_PARK_SEC (seconds) for rigs; no/garbage config → 60 min
    if sec <= 0 and not target: return
    seen = {l.strip() for l in os.popen("tmux list-clients -F '#{window_id}'")}         # windows a human is looking at now
    act = dict(l.split() for l in os.popen(f"tmux lsw -t {TMS} -F '#{{window_id}} #{{window_activity}}'") if " " in l)
    rows = [(w, n, cwd, pids, sc, *agent(pids)) for w, n, cwd, pids, sc in windows()]
    pc = [(r[5], r[2]) for r in rows]
    for w, n, cwd, pids, sc, kind, sid in rows:
        if target and target not in (w, n, w[1:]): continue
        if "a i" in sc or len(pids) > 1 or (not target and w in seen): continue         # multi-pane = a done review pending
        if kind == "claude" and (f := have(sid)): cmd = RESUME["claude"] % sid
        elif kind in ("codex", "grok", "agy") and pc.count((kind, cwd)) > 1: continue     # newest-per-cwd resume would cross threads
        else: cmd, f = _presume(kind, pids, cwd)
        if not cmd: continue
        idle = time.time() - (os.path.getmtime(f) if f and os.path.exists(f) else int(act.get(w, "0")))   # no transcript → tmux window_activity
        if idle < sec and not target: continue
        os.makedirs(f"{LOC}/hold", exist_ok=True)
        tf = f"{LOC}/hold/{w[1:]}.txt"
        open(tf, "w").write("\n".join(l for l in os.popen(f"tmux capture-pane -p -t {w}").read().splitlines() if l.strip())[-700:] + "\n")
        subprocess.run(["tmux", "respawn-pane", "-k", "-t", w, "bash", _hold(), tf, cmd, kind or "a m"])
        print(f"⏸ parked {n} · idle {int(idle)}s · visit resumes: {cmd[:56]}")


def warm(c, W, H, home, cur):  # nav keys (tmux.c WM): 4 agents each way wake + take client c's size before he arrives
    if not LINUX: _ps()
    ws = [l.split() for l in os.popen("tmux lsw -t " + home + " -F '#{window_id} #{window_index} #{window_width}x#{window_height} #{P:#{pane_pid} }'")]
    i = [w[0] for w in ws].index(cur); held = lambda w: "hold.sh" in _cmdline(w[3])
    ram = int(open("/proc/meminfo").read().split()[7]) // 1024 - int(os.getenv("A_RAM_MIN_MB") or 4096) if LINUX else 9e9  # MemAvailable; a wake costs ~350 MB
    A = [w for w in ws[i + 1:] + ws[:i] if held(w) or agent(w[3:])[0]]  # parked or live: a woken agent keeps its slot
    for w in A[:4] + A[4:][-4:]:
        if (h := held(w)) and (ram := ram - 350) < 0 or not h and w[2] == f"{W}x{H}": continue
        # c hops to a-warm + back = the window's latest client (size sticks), focus-in wakes the holder; resize last: 1 reflow, not 3
        os.system(f"tmux new -dt {home} -s a-warm 2>/dev/null; tmux selectw -t a-warm:{w[1]} \\; switchc -c {c} -t a-warm \\; switchc -c {c} -t {home} \\; resizew -t {w[0]} -x {W} -y {H} \\; set -wu -t {w[0]} window-size")
        open(LOC + "/warm.log", "a").write(f"{time.strftime('%F %T')} {'wake' if h else 'size'} {w[1]} {c}\n")


def _sway(*args):
    s = os.environ.get("SWAYSOCK") or max(glob.glob(f"/run/user/{os.getuid()}/sway-ipc.*.sock"), key=os.path.getmtime, default=None)
    if not s: return None
    m = next((x for x in ("/opt/sway-dev/bin/swaymsg", "/usr/local/bin/swaymsg") if os.path.exists(x)), "swaymsg")
    try: return subprocess.run([m, *args], capture_output=True, text=True, env={**os.environ, "SWAYSOCK": s}).stdout
    except OSError: return None


def _gwalk(n, ws=""):   # (app family, ws) per real gui window; firefox-nightly counts as firefox
    if n.get("type") == "workspace": ws = n.get("name", ws)
    app = (n.get("app_id") or "").split("-")[0]
    return [{"app": app, "ws": ws}] * bool(app in ("foot", "firefox") and n.get("pid")) + [x for c in n.get("nodes", []) + n.get("floating_nodes", []) for x in _gwalk(c, ws)]


def gui_save():
    t = _sway("-t", "get_tree")
    return _gwalk(json.loads(t)) if t else []


def gui_restore(gui, dry=False):                      # AT MOST ONE foot + one firefox, never the saved count (5 foots squashed ws1, 09-11)
    if not gui: return
    t = _sway("-t", "get_tree")
    if t is None: print("(no sway — gui skipped)"); return
    have = {h["app"] for h in _gwalk(json.loads(t))}
    for app, run in (("foot", "foot tmux attach -t " + TMS), ("firefox", "firefox")):
        g = next((x for x in gui if x["app"] == app), None)
        if not g: continue
        if app in have: print(f"  gui: {app} already open"); continue
        print(f'  {"[dry] " * dry}↻ {app} → ws {g["ws"]} (one only)')
        if not dry: _sway(f'workspace {g["ws"]}; exec {run}')


def _pane_tail(wid):
    for l in reversed(_out("tmux", "capture-pane", "-p", "-t", wid).splitlines()):
        if any(c.isalnum() for c in l) and "⏵" not in l and "shift+tab" not in l: return " ".join(l.split())[:60]
    return ""


def _end(f, n=65536):   # last n bytes as text
    with open(f, "rb") as fh: fh.seek(max(0, fh.seek(0, 2) - n)); return fh.read().decode("utf-8", "ignore")

def _preview(sid):
    for fp in glob.glob(f"{PROJ}/*/{sid}.jsonl"):
        try: m = _hum(_end(fp))
        except OSError: continue
        if m: return re.sub(r"\s+", " ", m[-1])[:60]
    return ""


def _live(): return _out("tmux", "list-windows", "-t", TMS, "-F", "#{window_name}").split()


def show(flt=""):
    files = sorted(glob.glob(f"{SNAPDIR}/*.json"), key=os.path.getmtime, reverse=True)
    if not files: print("(no snapshots — run `a res save` on a device)"); return
    live, n = _live(), 0
    for f in files:
        try: d = json.load(open(f))
        except (OSError, ValueError): continue
        host, here = d.get("host", os.path.basename(f)[:-5]), d.get("host") == DEV
        rows = [j for j in d["jobs"] if flt.lower() in (j["window"] + j["cmd"] + j["cwd"] + j.get("preview", "")).lower()]
        if not rows: continue
        print(f"\n\033[1m{host}\033[0m{' ·here' * here}  {len(rows)} win  ({_age(time.time() - os.path.getmtime(f))} ago)")
        for j in rows:
            sid = ID.search(j["cmd"])
            desc = (_preview(sid[1]) if here and sid else "") or j.get("preview", "") or ("claude " + sid[1][:7] if sid else j["cmd"][:44] or "(shell)")
            print(f"  {'●' if here and j['window'] in live else '⏸'} {j['window']:15.15} {os.path.basename(j['cwd']):<8} {desc[:58]}"); n += 1
    print(f"\n{n} window(s) · {len(files)} device(s){'  /'+flt if flt else '   search: a res show <text>'}")


def _snap():
    for f in SNAP, SNAP + ".prev":
        try: return json.load(open(f))
        except (OSError, ValueError): pass
    return {}

def restore(dry=False):
    d = _snap()
    seen = _live(); fresh = not seen   # idempotent: skip open windows; none = no session yet
    n = 0
    for j in d.get("jobs", []):
        if j["window"] in seen: seen.remove(j["window"]); continue  # absorb one open window per name; dups still restore
        cwd = j["cwd"] if os.path.isdir(j["cwd"]) else HOME
        verb = ["new-session", "-d", "-s", TMS] if fresh and not n else ["new-window", "-d", "-t", TMS + ":"]  # ':' = session target (bare name can hit a like-named window)
        argv = ["tmux"] + verb + ["-n", j["window"], "-c", cwd] + ([j["cmd"]] if j["cmd"] else [])
        print("  $ " + " ".join(argv)) if dry else subprocess.run(argv); n += 1
        print(f"  {'[dry] ' * dry}↻ {j['window']:24} {j['cmd'][:50] or '(shell)'}")
    gui_restore(d.get("gui", []), dry)
    print(f"{'[dry] ' * dry}✓ restored {n} window(s) into tmux '{TMS}'")


def _age(s):
    s = int(s); return f"{s//60}m" if s < 3600 else (f"{s//3600}h" if s < 86400 else f"{s//86400}d")


def _snip(ut, q, w):
    i = ut.lower().find(q or "\0")
    s = " ".join((ut[max(0, i - 22):i + w] if i >= 0 else ut.rsplit("\n", 1)[-1]).split())[:max(10, w)]
    j = s.lower().find(q or "\0")
    return f"{s[:j]}\x1b[4m{s[j:j+len(q)]}\x1b[24m{s[j+len(q):]}" if j >= 0 else s


def _stamp(d, t): l = time.localtime(t); return f"r-{os.path.basename(d)}-{time.strftime('%b', l)}{l.tm_mday}-{l.tm_hour % 12 or 12}{l.tm_min:02d}{'ap'[l.tm_hour > 11]}"   # Sep4-346p = tm_name (tmux.c): the WHEN in every agent window name
def _claunch(r):
    subprocess.run(["tmux", "new-window", "-n", _stamp(r[2], r[0]), "-c", r[2], r[5] if len(r) > 5 else RESUME["claude"] % r[1]])


def _hum(t): return [x for x in re.findall(r'"role":"user","content":"([^"]{2,400})', t) if not x.startswith(("<", "[Request"))]


def _agy(cut):                                        # agy rows (its live sqlite — the cache json lags days); no local .db = not resumable here; r[5] = resume cmd
    import sqlite3
    A = HOME + "/.gemini/antigravity-cli/"
    try: Q = list(sqlite3.connect(f"file:{A}conversation_summaries.db?mode=ro", uri=True).execute("SELECT conversation_id,title,preview,step_count,workspace_uris FROM conversation_summaries WHERE step_count>0"))
    except Exception: return []
    return [[mt, i, w, n, "agy " + " ".join(dict.fromkeys((t, p))), f"agy --dangerously-skip-permissions --conversation {i}; exec bash"] for i, t, p, n, u in Q
            if os.path.exists(f := f"{A}conversations/{i}.db") and (mt := os.path.getmtime(f)) >= cut and os.path.isdir(w := (json.loads(u or "null") or ["file://" + A])[0][7:])]


def _load(cut=0):                                     # typed sessions only (claude -p = sdk-cli); cut = mtime floor else newest 150
    rows = []
    for f in sorted(glob.glob(f"{PROJ}/*/*.jsonl"), key=os.path.getmtime, reverse=True)[:None if cut else 150]:
        if os.path.getmtime(f) < cut: break
        try: txt = open(f, errors="ignore").read()
        except OSError: continue
        ms, c = _hum(txt), re.search(r'"entrypoint":"([^"]+)","cwd":"([^"]+)"', txt)
        if ms and c and c[1] == "cli" and os.path.isdir(c[2]):
            rows.append([os.path.getmtime(f), os.path.basename(f)[:-6], c[2], len(ms),
                         "\n".join(ms).replace('\\"', '"').replace("\\n", " ")])
    return sorted(rows + _agy(cut) + [[mt, k := "a m " + os.path.basename(f)[:-4], HOME, (t := open(f, errors="ignore").read()).count("## user"), k + "\n" + t[-8000:].strip(), k]
                                      for f in glob.glob(GIT + "/m/agents/*.txt") if (mt := os.path.getmtime(f)) >= cut], key=lambda r: -r[0])   # a m rows: FILE = the agent, r[5] = resume cmd




def pick():
    if not os.environ.get("TMUX"): print("x need tmux"); return
    import termios, tty, select
    t1 = time.perf_counter_ns(); rows = _load()       # his words, not tool blobs
    if not sys.stdin.isatty():                        # scripted use: print once, never hang
        for r in rows[:20]: print(f"{_age(time.time()-r[0]):>4} {r[3]:3d}t {os.path.basename(r[2]):<12} {_snip(r[4], '', 58)}")
        return
    corp = [(r, (os.path.basename(r[2]) + "\n" + r[4]).lower()) for r in rows]
    NAT = {"c": ("codex", "codex resume; exec bash"), "g": ("agy", RESUME["agy"]), "k": ("grok", "grok --always-approve --resume; exec bash")}
    q, sel, act, mode = "", 0, None, ""
    old = termios.tcgetattr(0)
    sys.stdout.write("\x1b[?1049h\x1b[?25l")
    try:
        tty.setcbreak(0)
        while True:
            ql = q.lower() if mode == "/" else ""     # rank: most user-text hits first, then newest; best sits AT the menu
            m = sorted(((r, l) for r, l in corp if ql in l), key=lambda x: (not x[0][4].lower().startswith(ql), -x[1].count(ql), -x[0][0])) if ql else corp   # text-prefix hits first: "agy" = agy rows, not claude convos about agy
            W, H = os.get_terminal_size()
            items = [r for r, _l in reversed(m[:H - 5])]
            sel = max(0, min(sel, len(items) - 1))
            o = "\x1b[H" + "\x1b[K\n" * (H - 1 - len(items))
            for i, it in enumerate(items):
                ln = f" {_age(time.time()-it[0]):>4} {it[3]:>4}t {os.path.basename(it[2]):<10.10} {_snip(it[4], ql, W-24)}"
                o += ("\x1b[7m" if i == len(items) - 1 - sel else "") + ln + "\x1b[0m\x1b[K\n"
            hh = float(v) if (v := q.rstrip("h")).replace(".", "", 1).isdigit() else 0
            st = f"hrs: {q}▌ [ revive ALL {sum(r[0] >= time.time() - hh * 3600 for r in rows)} ≤{hh:g}h ] ↵=go esc=back" if mode == "h" \
                else f"/{q}▌ {len(m)}/{len(rows)} ↵=open esc=back" if mode == "/" \
                else "[/]search  [h]revive ≤hrs  [c]odex  [g]=agy  [k]grok  ↑↓↵ open  [q]uit"
            o += (st + f" · {(time.perf_counter_ns()-t1)/1e6:.4f}ms")[:W] + "\x1b[K"
            sys.stdout.write(o); sys.stdout.flush()
            b = os.read(0, 1); t1 = time.perf_counter_ns()
            if b in b"\x03\x04": return
            if b == b"\x1b":
                if not select.select([0], [], [], 0.02)[0]:
                    if mode: mode = q = ""; continue
                    return
                b2 = os.read(0, 2); sel += b2.endswith(b"A") - b2.endswith(b"B")
            elif b in b"\r\n":
                if mode == "h":
                    if hh: act = ("hrs", hh); break
                elif items: act = items[len(items) - 1 - sel]; break
            elif b in b"\x7f\x08": q, sel = q[:-1], 0
            elif not mode:
                if b == b"q": return
                if (a := NAT.get(b.decode("utf-8", "ignore"))): act = a; break
                if b in b"/h": mode, q = b.decode(), ""
                elif b.isdigit(): mode, q = "h", b.decode()
            elif b >= b" ": q, sel = q + b.decode("utf-8", "ignore"), 0
    finally:
        termios.tcsetattr(0, termios.TCSADRAIN, old); sys.stdout.write("\x1b[?1049l\x1b[?25h"); sys.stdout.flush()
    if isinstance(act, list): _claunch(act)
    elif act and act[0] == "hrs":
        rs = _load(time.time() - act[1] * 3600)
        for r in rs: _claunch(r)
        print(f"+ revived {len(rs)} ≤{act[1]:g}h")
    elif act: subprocess.run(["tmux", "new-window", "-n", _stamp(act[0], time.time()), act[1]])


RQ = r'''LIVE=$(tmux list-panes -s -t a -F "#{pane_start_command}" 2>/dev/null|grep -oE "[0-9a-f]{8}-[0-9a-f-]{27}")
for j in $(ls -t ~/.claude/projects/*/*.jsonl 2>/dev/null|head -15);do s=$(basename "$j" .jsonl)
 c=$(grep -o "\"cwd\":\"[^\"]*\"" "$j" 2>/dev/null|head -1|cut -d\" -f4)
 p=$(grep -o "\"role\":\"user\",\"content\":\"[^\"]\{1,46\}" "$j" 2>/dev/null|grep -vE "local-command|command-name"|head -1|sed "s/.*content\":\"//")
 printf "%s|%s|%s|%s|%s\n" "$(echo "$LIVE"|grep -q "$s"&&echo 1||echo 0)" "$s" "${c:-?}" "$(stat -c %Y "$j" 2>/dev/null||stat -f %m "$j" 2>/dev/null||echo 0)" "${p:-?}";done'''


def remote(host):   # parked → resume into the box's tmux (survives ssh drop), then attach
    try: rows = [l.split("|") for l in subprocess.run(["a", "ssh", host, RQ], capture_output=True, text=True, timeout=15).stdout.splitlines() if l.count("|") == 4]
    except Exception: rows = []
    if not rows: print(f"(no agent transcripts on {host} — reachable?)"); return
    print(f"\n\033[1m{host}\033[0m — agent work  (● live=attach · ⏸ parked=resume):")
    for i, (live, _s, cwd, _mt, prev) in enumerate(rows, 1):
        print(f"{i:2d}) {'● live' if live == '1' else '⏸ park'} {os.path.basename(cwd) or '/':<12} {prev}")
    try: x = input(f"# {host}: pick # (resume/attach), q: ").strip()
    except EOFError: return
    if not (x.isdigit() and 1 <= int(x) <= len(rows)): return
    live, sid, cwd, mt, _p = rows[int(x) - 1]
    if live != "1":
        subprocess.run(["a", "ssh", host, "tmux", "new-window", "-t", "a", "-c", cwd, "-n", _stamp(cwd, int(mt) if mt.isdigit() else 0),
                        f"claude --dangerously-skip-permissions{MF} --resume {sid}"])
    os.execvp("a", ["a", "ssh", host])


def _row(n):
    try: f = open(LOC + '/done.log').read().splitlines()[int(n)].split('\t'); return f[2], f[3], int(f[0]), f[4][-50:], f[5] if len(f) > 5 else ''
    except Exception: return '', '', 0, '', ''

def _tr(t, k, d):  # later sessions merely quoting k don't count; grep, not python read: the corpus is GBs
    fs = [f for f in glob.glob(d + '/*.jsonl') if os.path.getmtime(f) >= t]
    for l in subprocess.run(['grep', '-aHF', '--', k] + fs, capture_output=True, text=True, errors='ignore').stdout.splitlines() if k.strip() and fs else []:
        f, _, l = l.partition(':')
        if (re.search(r'"timestamp":"([^"]*)"', l) or [0, '~'])[1] < time.strftime('%FT%T', time.gmtime(t + 9)): return f
    return ''

def _first(t, k):  # first prompt of that transcript, any project
    try: return json.loads(re.search(r'"user","content":("(?!<)([^"\\]|\\.)*")', open(_tr(t, k, PROJ + '/*')).read())[1])
    except Exception: return ''

def watch(n):                                         # /review SSE: push on events only (pidfd exit, transcript/snapshot inotify)
    import select, ctypes, signal; signal.signal(signal.SIGPIPE, signal.SIG_DFL); C = ctypes.CDLL(None); last = ''
    name, cwd, t, m, _ = _row(n); p = None
    while True:
        s = 'data: %s\n' % json.dumps(dict(review(n), prompt=p or ''))
        if s != last: last = s; print(s, flush=True)
        if p is None: p = _first(t, m); continue
        if not LINUX: time.sleep(60); continue
        ap = next((int(p) for w in windows() if w[1:3] == [name, cwd] for q in w[3] for p in tree(q) if any(os.path.basename(t) in RESUME for t in _cmdline(p).split('\0')[:2])), 0)
        pfd = max(0, C.syscall(434, ap, 0)); ifd = C.inotify_init1(0)   # micromamba py lacks os.pidfd_open
        for d in (PD(cwd), SNAPDIR): C.inotify_add_watch(ifd, d.encode(), 0x3c2)
        if select.select([ifd] + [pfd] * (pfd > 0), [], [], 240)[0]: time.sleep(0.6)
        else: print(':\n', flush=True)
        os.close(ifd); pfd and os.close(pfd)

def panes(): return [l.split('\t') for l in _out('tmux', 'list-panes', '-st', TMS, '-F', '#{window_name}\t#{pane_current_path}\t#{pane_pid}\t#{window_index}\t#{pane_id}').splitlines()]

def review(n, revive=False):
    name, cwd, t, m, rid = _row(n)
    if not LINUX: _ps()
    live = [p for p in panes() for a in [agent([p[2]])] if a[0] and (rid and a[1] == rid or p[:2] == [name, cwd])]   # sid match survives label.sh/a ssh renames + cd; name+cwd = pre-sid rows and post-/clear windows
    sid = '' if live else rid if have(rid) else os.path.basename(_tr(t, m, PROJ + '/*'))[:-6]
    state, preview, win = 'UNAVAILABLE', 'No saved agent for this review.', ''
    if live: state, preview, win = 'ALIVE', '', live[0][3]   # no text preview: /review embeds the live /op terminal instead
    elif sid:
        state, preview = 'RESUMABLE', 'Saved output: ' + _preview(sid)
        if revive: subprocess.run(['tmux', 'new-window', '-d', '-n', name, '-c', cwd, 'sh', '-c', RESUME['claude'] % sid], check=True); state = 'RESUMING'
    return dict(state=state, preview=preview, window=win)

def grep(q):   # /review search box: rows whose live pane holds q, wraps joined; w<index> = hit windows for rows without a done line
    H = [p for p, c in [(p, subprocess.Popen(['tmux', 'capture-pane', '-pJS-', '-t', p[4]], stdout=-1)) for p in panes()] if ' '.join(q).lower().encode() in b' '.join(c.communicate()[0].lower().split())]
    N = [k for p in H for k in (agent([p[2]])[1], f'\t{p[0]}\t{p[1]}\t') if k]
    print(*[n for n, l in enumerate(open(LOC + '/done.log')) if any(k in l for k in N)], *{'w' + p[3] for p in H})

def sweep(kind, dry=False):
    rd = lambda p: os.path.exists(p) and open(p).read() or ''
    cz, hit = rd(f'{LOC}/review_closed.txt'), set()
    op = {i: r for i in range(rd(f'{LOC}/done.log').count('\n') + 1) if (r := _row(i))[1] and f'{r[2]}\t{r[0]}\n' not in cz}
    if kind == 'agent': hit = {i for i in op if review(i)['state'] == 'UNAVAILABLE'}
    else:
        for cwd in {r[1] for r in op.values()}:
            t0 = min(r[2] for r in op.values() if r[1] == cwd)
            for fp in glob.glob(f'{PD(cwd)}/*.jsonl'):
                if os.path.getmtime(fp) < t0: continue
                s = open(fp, errors='ignore').read()
                last = next((m[-1] for l in reversed(s.splitlines()) if '"role":"assistant"' in l and (m := re.findall(TXT, l))), '')
                if 'nothing pending' in last[-99:].lower(): hit |= {i for i, r in op.items() if r[1] == cwd and r[3] in s}
    if not dry: open(f'{LOC}/review_closed.txt', 'a').write(''.join(f'{op[i][2]}\t{op[i][0]}\n' for i in hit))
    print(f"{len(hit)}/{len(op)} {'would be ' if dry else ''}archived — undo: edit adata/local/review_closed.txt")
    for i in sorted(hit): print(f'  ✓ {op[i][0] or "(no window)"} · {os.path.basename(op[i][1])} · {op[i][3]}')

def revive(*a):   # [n=150] [go]: newest n claude + a m convos whose last line lacks "nothing pending" → parked windows; no go = list
    live = os.popen("tmux lsp -a -F '#{pane_start_command}' 2>&-").read(); n = int(([x for x in a if x.isdigit()] or [150])[0])
    for r in _load(1):
        f = have(r[1]) or f"{GIT}/m/agents/{r[1][4:]}.txt"   # agy rows have neither file
        if r[1] in live or not os.path.exists(f): continue
        t = _end(f, 1 << 20).strip(); t = (re.findall(TXT, t) or [t.replace("\n", "\\n")])[-1][-99:]
        if "nothing pending" in t.rsplit("\\n", 1)[-1].lower(): continue
        if (n := n - 1) < 0: break
        print(nm := "m-" + r[1][4:] if r[5:] else _stamp(r[2], r[0]), t[-60:])
        if "go" in a: subprocess.run(["tmux", "new-window", "-d", "-t", TMS + ":", "-n", nm, "-c", r[2], "bash", _hold(), "", (r[5:] or [RESUME["claude"] % r[1]])[0], "agent"])

def main(a):
    via = a[0] if a and a[0] in ("res", "resume", "snap") else ""
    if via: a = a[1:]
    cmd = a[0] if a else ("save" if via == "snap" else "")          # bare `a snap` = save (back-compat); res/resume = pick
    if cmd in ("save", "s"): save()
    elif cmd == "show": show(*a[1:2])
    elif cmd == "park": park(*a[1:2])
    elif cmd == "warm": warm(*a[1:])
    elif cmd == "review": print(json.dumps(review(a[1], a[2:] == ['resume'])))
    elif cmd == "grep": grep(a[1:])
    elif cmd == "watch": watch(a[1])
    elif cmd == "sweep": sweep(*a[1:])
    elif cmd == "revive": revive(*a[1:])
    elif cmd == "restore": restore("--dry" in a or "-n" in a)
    elif cmd in ("", "pick"): pick()
    elif os.path.exists(HOST % cmd): remote(cmd)
    else: print("usage: a res [ | save | show | restore [--dry] | <host> ]")


if __name__ == "__main__":
    main(sys.argv[1:])
