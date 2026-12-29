#!/usr/bin/env python3
"""Build a short vertical ad (1080x1920) from one ad.json.

  python build.py ad.json preview   -> build/preview.png  (contact sheet, about 15 s) + build/mix.mp3
  python build.py ad.json video     -> build/<name>.mp4  (if only the sound changed, the picture is reused: seconds)
  python build.py song.mp3 music    -> tempo, energy, and where the drop and the last hit are
Needs: ffmpeg, node + playwright (Chromium), python packages numpy scipy pillow.
Format of ad.json: references/config.md
"""
import difflib, hashlib, json, os, re, shutil, subprocess, sys, unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import url2pathname
try:
    import numpy as np, scipy.signal as ss
    from scipy.io import wavfile
    from PIL import Image
except ImportError as e:
    sys.exit(f'Missing python package ({e.name}). Run: pip install numpy scipy pillow')

HERE = Path(__file__).resolve().parent; FONTS = HERE.parent / 'assets' / 'fonts'; R = 48000
PATTERNS = ('none', 'stars', 'dots', 'grid', 'waves', 'lines')
SCENE_KEYS = {'say', 'text', 'pages', 'logo', 'badge', 'small', 'chips', 'media', 'items', 'popup', 'price', 'button', 'note', 'speed', 'take'}
MUSIC_KEYS = {'file', 'volume', 'start', 'drop', 'drop_scene', 'hit'}
TOP_KEYS = {'name', 'direction', 'colors', 'pattern', 'energy', 'fonts', 'logo', 'voice', 'music', 'sfx', 'end_hold', 'scenes'}

def die(m): sys.exit('ERROR: ' + m)
def need(p, what):
    p = Path(p)
    p = p if p.is_absolute() else BASE / p
    if not p.is_file(): die(f'{what}: file not found: {p}')
    return p.resolve()
def ff(*a):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', *map(str, a)], capture_output=True, text=True)
    if r.returncode: die('ffmpeg: ' + r.stderr[-600:])

# ---------- words ----------
def norm(s):
    s = ''.join(c for c in unicodedata.normalize('NFKD', s.lower()) if unicodedata.category(c) != 'Mn' and c.isalnum())
    return s.translate(str.maketrans('ىة', 'يه'))
def tokens(s): return [w for w in re.sub(r'\[[^\]]*\]', ' ', s).split() if norm(w)]

def load_words(p):
    """Accepts [{text,start,end}], or any JSON that holds such a list under "words" (ElevenLabs, Whisper...)."""
    found = []
    def walk(o):
        if isinstance(o, dict):
            if isinstance(o.get('words'), list): found.append(o['words'])
            else:
                for v in o.values(): walk(v)
        elif isinstance(o, list):
            if o and isinstance(o[0], dict) and 'start' in o[0] and ('text' in o[0] or 'word' in o[0]) and 'words' not in o[0]: found.append(o)
            else:
                for v in o: walk(v)
    walk(json.loads(p.read_text(encoding='utf-8')))
    out = []; tag = False
    for w in (x for f in found for x in f):
        s = (w.get('text') or w.get('word') or '').strip()
        if s.startswith('['): tag = True
        if not tag and norm(s) and w.get('type', 'word') == 'word': out.append((s, float(w['start'])))
        if s.endswith(']'): tag = False
    if not out: die(f'no timed words found in {p}')
    return out

def align(script, words, what):
    """Start time of every script word. Transcripts may split or misspell a word, so match, then interpolate."""
    a = [norm(s) for s in script]; b = [norm(s) for s, _ in words]; t = [x for _, x in words]
    if len(a) == len(b): return list(t)
    st = [None] * len(a); hit = 0
    for i, j, n in difflib.SequenceMatcher(None, a, b, False).get_matching_blocks():
        for k in range(n): st[i + k] = t[j + k]; hit += 1
    print(f'note: {what}: script has {len(a)} words, recording has {len(b)}; matched {hit}')
    if hit < .6 * len(a): die(f'{what}: the recording does not match the "say" text')
    k = [i for i, x in enumerate(st) if x is not None]
    return [float(np.interp(i, k, [st[j] for j in k])) for i in range(len(a))]

# ---------- sound ----------
def read(p, ch=1):
    tmp = OUT / 'in.wav'; ff('-i', p, '-ac', ch, '-ar', R, '-c:a', 'pcm_s16le', tmp)
    return wavfile.read(tmp)[1].astype(float) / 32768
def write(p, x): wavfile.write(p, R, (np.clip(x, -1, 1) * 32767).astype(np.int16))
def env(x): return np.sqrt(ss.sosfiltfilt(ss.butter(1, 25, fs=R, output='sos'), x ** 2).clip(1e-12))
def rms(x):
    y = x[abs(x) > .01]; return np.sqrt((y ** 2).mean()) if len(y) else 1
def fade(x, m=240):
    x = x.copy(); m = min(m, len(x) // 2)
    if m: x[:m] *= np.linspace(0, 1, m); x[-m:] *= np.linspace(1, 0, m)
    return x
def quiet(e, t):
    a, b = max(0, int((t - .2) * R)), max(1, int((t + .05) * R)); return a + int(e[a:b].argmin())

def voice(cfg, says):
    """-> samples, start time of each word (flat), using one recording, or per-scene retakes ("take")."""
    v = cfg['voice']; flat = [w for s in says for w in s]; x = read(need(v['file'], 'voice.file')); e = env(x)
    if v.get('words'): t = align(flat, load_words(need(v['words'], 'voice.words')), 'voice')
    else:
        print('note: no voice.words, word times are only estimated from word length'); on = np.flatnonzero(e > .01)
        L = np.cumsum([0] + [len(norm(w)) + 2 for w in flat]); t = list(on[0] / R + L[:-1] / L[-1] * (on[-1] - on[0]) / R)
    first = np.cumsum([0] + [len(s) for s in says]); cut = [0] + [quiet(e, t[i]) for i in first[1:-1]] + [len(x)]
    out = []; T = []; p = 0; marks = []
    for k, s in enumerate(cfg['scenes']):
        a, b = cut[k], cut[k + 1]; seg = x[a:b]; st = [q - a / R for q in t[first[k]:first[k + 1]]]
        if s.get('take'):
            y = read(need(s['take']['file'], 'take.file')); W = load_words(need(s['take']['words'], 'take.words')); n = len(says[k])
            m = max(range(max(1, len(W) - n + 1)), key=lambda i: sum(norm(c) == norm(d[0]) for c, d in zip(says[k], W[i:i + n])))
            if sum(norm(c) == norm(d[0]) for c, d in zip(says[k], W[m:m + n])) < .7 * n: die(f'scene {k+1}: its words were not found in take.file')
            f = env(y); a = quiet(f, W[m][1]); b = quiet(f, W[m + n][1]) if m + n < len(W) else len(y)
            old = rms(seg); seg = y[a:b]; seg = seg * old / rms(seg); st = [q[1] - a / R for q in W[m:m + n]]
        sp = float(v.get('speed', 1)) * float(s.get('speed', 1))
        if not .7 <= sp <= 1.5: die('speed must stay between 0.7 and 1.5, beyond that it sounds unnatural')
        if abs(sp - 1) > .004:
            write(OUT / 'seg.wav', seg); ff('-i', OUT / 'seg.wav', '-af', f'atempo={sp}', OUT / 'seg2.wav'); seg = wavfile.read(OUT / 'seg2.wav')[1] / 32768
        out.append(fade(seg)); T += [(p + max(0, q) / sp * R) / R for q in st]; p += len(seg); marks.append(p / R)
    write(OUT / 'joined.wav', np.concatenate(out))
    ff('-i', OUT / 'joined.wav', '-af', 'highpass=f=70,equalizer=f=130:t=q:w=1:g=2,equalizer=f=4200:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=3:attack=6:release=120,'
       'loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000', '-ac', 1, '-c:a', 'pcm_s16le', OUT / 'eq.wav')
    x = wavfile.read(OUT / 'eq.wav')[1] / 32768
    # even out pauses: one length between scenes, a shorter one inside them
    gs, gw = float(v.get('scene_pause', .3)), float(v.get('word_pause', .12)); q = env(x) < 10 ** (-42 / 20)
    d = np.flatnonzero(np.diff(np.r_[0, q, 0])); runs = [(a, b) for a, b in zip(d[::2], d[1::2]) if b - a > .05 * R]
    keep = []; pos = 0; end = len(x); starts = [T[i] for i in first[1:-1]]; used = set()
    for a, b in runs:
        if a < 100: pos = max(0, b - int(.03 * R)); continue
        if b >= len(x) - 10: end = min(len(x), a + int(.25 * R)); break
        near = [i for i, s in enumerate(starts) if i not in used and a / R - .15 < s < b / R + .15]
        g = gs if near else gw; used |= set(near)
        if b - a > g * R: keep.append((pos, a + int(g * .6 * R), 0)); pos = b - int(g * .4 * R)
        elif near: m = (a + b) // 2; keep.append((pos, m, int(g * R) - (b - a))); pos = m
    keep.append((pos, end, 0)); y = []; X = []; Y = []; p = 0
    for a, b, pad in keep:
        X += [a / R, b / R - 1e-4]; Y += [p / R, (p + b - a) / R - 1e-4]; y += [fade(x[a:b]), np.zeros(pad)]; p += b - a + pad
    return np.concatenate(y), [float(np.interp(q, X, Y)) for q in T]

def silent(says):
    T = []; t = 0
    for s in says:
        for w in s: T.append(t); t += .24 + .045 * len(norm(w))
        t += .55
    return np.zeros(int(t * R)), T

G = np.random.default_rng(3)
def bp(x, a, b): return ss.sosfilt(ss.butter(2, [a, b], 'band', fs=R, output='sos'), x)
def bell(f, d=2.0):
    t = np.arange(int(d * R)) / R
    return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * 4.2 / (q * d * .55)) for k, a, q in ((1, 1, 1), (2, .12, .6), (2.62, .1, .35), (2.76, .08, .3))) * np.minimum(1, t / .004)
def whoosh(d=.7, lo=300, hi=3200):
    m = int(d * R); x = G.standard_normal(m); u = np.linspace(0, 1, m); y = 0
    for k in range(10): f = lo * (hi / lo) ** np.sin(np.pi * (k + .5) / 10); y = y + bp(x, f * .6, f * 1.5) * np.clip(1 - abs(u * 9 - k), 0, 1)
    y = y * np.sin(np.pi * u) ** 2; return y / abs(y).max()
def tap(f=210):
    t = np.arange(int(.18 * R)) / R; return np.sin(2 * np.pi * (f * t - .75 * np.exp(-t * 40))) * np.exp(-t * 32) * np.minimum(1, t / .002)

# ---------- music ----------
def beat_of(m):
    """Seconds per beat, from how the loudness jumps repeat."""
    f, t, S = ss.stft(m, R, nperseg=2048, noverlap=1536); o = np.maximum(np.diff(np.log1p(100 * abs(S)), axis=1), 0).sum(0); o -= ss.medfilt(o, 87); r = R / 512
    c = ss.correlate(o, o, 'full')[len(o) - 1:]; k = np.arange(len(c))
    return 60 / max(np.arange(80, 175, .1), key=lambda b: sum(np.interp(n * 60 / b * r, k, c) for n in (1, 2, 3, 4, 8, 16)))
def kicks(m):
    """Rise of the low drum, every 5 ms."""
    lo = ss.sosfiltfilt(ss.butter(2, [40, 150], 'band', fs=R, output='sos'), m); h = R // 200
    e = np.sqrt((lo[:len(lo) // h * h].reshape(-1, h) ** 2).mean(1)); e = np.convolve(e, [.5, .5], 'same'); return np.maximum(np.r_[np.zeros(4), e[4:] - e[:-4]], 0)
def snap(k, t):
    a = max(0, int((t - .25) * 200)); w = k[a:int((t + .25) * 200)]
    return (a + int(w.argmax()) - 2) / 200 if len(w) and w.max() > 0 else t

def listen(p):
    x = read(p); n = len(x) / R; b = beat_of(x); k = kicks(x); db = lambda y: 20 * np.log10(np.sqrt((y ** 2).mean()) + 1e-6)
    lo = ss.sosfilt(ss.butter(4, 120, 'low', fs=R, output='sos'), x); sec = lambda y, a, c: db(y[int(a * R):int(c * R)])
    print(f'length {n:.1f} s, about {60 / b:.0f} beats per minute\nloudness, one line for 4 seconds:')
    for i in range(0, int(n), 4): z = sec(x, i, min(n, i + 4)); print(f'{i:5d} s ' + '#' * int(np.clip(z + 45, 0, 40)))
    c = sorted(((sec(lo, t, t + 4) - sec(lo, t - 4, t) + sec(x, t, t + 4) - sec(x, t - 4, t), t) for t in np.arange(4, n - 4, .25)), reverse=True); pick = []
    for g, t in c:
        if g > 6 and all(abs(t - q) > 6 for q in pick) and len(pick) < 4: pick.append(t)
    print('possible drops (strongest first):', ', '.join(f'{snap(k, t):.2f}' for t in pick) or 'none, the energy is even; use "start"')
    h = np.flatnonzero(k > .45 * np.percentile(k, 99.5)); print(f'last hit: {(h[-1] / 200 if len(h) else n):.2f}' + ('' if len(h) and sec(x, n - 1, n) < sec(x, 0, n) - 10 else ' (the song seems to stop suddenly, so check it)'))
    print('This cannot tell singing from instruments. Ask, or avoid parts with a singer.')

def bed(M, D, first, end):
    """The song cut to the ad: its drop lands on a scene, its real last hit lands right after the last word."""
    for k in set(M) - MUSIC_KEYS: die(f'music: unknown setting "{k}"')
    z = read(need(M['file'], 'music.file'), 2); n = int(D * R); drop, hit = M.get('drop'), M.get('hit'); s0 = float(M.get('start', 0)); td = 0.; fx = []
    if drop is not None or hit is not None: k = kicks(z.mean(1))
    if drop is not None:
        c = int(M.get('drop_scene', 2)); 1 <= c <= len(first) or die(f'music.drop_scene must be 1 to {len(first)}'); td = first[c - 1]; drop = snap(k, float(drop))
    else: drop = s0
    if hit is not None:
        b = beat_of(z.mean(1)); hit = snap(k, float(hit)); th = end + .1; m = (th - td) / b
        nb = next((c for c in (4 * round(m / 4), 2 * round(m / 2), round(m)) if c and abs(c / m - 1) < .04), 0); nb >= 12 or die('music: there is no room for both the drop and the hit; use only one of them')
        q = nb * b / (th - td); a, e, j = drop - td * q, drop + (nb - 8) * b, hit - 8 * b; f = int(.012 * R)
        e * R <= len(z) and j > 0 or die('music: the song is too short after the drop; choose an earlier drop'); u = np.linspace(0, 1, f)[:, None]
        E = z[int(j * R) - f:int((hit + 4) * R)]; A = z[max(0, int(a * R)):int(e * R)]; z = np.concatenate([np.zeros((max(0, int(-a * R)), 2)), A[:-f], A[-f:] * (1 - u) + E[:f] * u, E[f:]]); fx = [f'atempo={q:.5f}']
    else:
        a = drop - td; z = np.concatenate([np.zeros((max(0, int(-a * R)), 2)), z[max(0, int(a * R)):]])
        len(z) or die('music.start is after the end of the song'); z = np.tile(z, (n // len(z) + 1, 1))[:n + R]
    write(OUT / 'cut.wav', z); ff('-i', OUT / 'cut.wav', '-af', ','.join(fx + ['equalizer=f=2200:t=o:w=1.6:g=-4']), '-ar', R, '-c:a', 'pcm_s16le', OUT / 'bed.wav')  # a dip where speech lives
    z = wavfile.read(OUT / 'bed.wav')[1][:n] / 32768; z = np.concatenate([z, np.zeros((n - len(z), 2))]); return z / max(rms(z), 1e-3) * .1 * float(M.get('volume', .45))

def mix(cfg, v, ev, D, off, first, end):
    n = int(D * R); fx = np.zeros((n + 5 * R, 2)); lv = float(cfg.get('sfx', 1))
    for y, t, g, p in ev:
        i = max(0, int(t * R)); y = y * g * lv
        if i < n: fx[i:i + len(y), 0] += y * np.cos((p + 1) * np.pi / 4) * 1.2; fx[i:i + len(y), 1] += y * np.sin((p + 1) * np.pi / 4) * 1.2
    L = int(1.8 * R); ir = G.standard_normal((L, 2)) * np.exp(-np.arange(L) / R * 3.6)[:, None]
    ir = ss.sosfilt(ss.butter(1, [250, 6000], 'band', fs=R, output='sos'), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
    fx = fx[:n] + .32 * np.stack([ss.fftconvolve(fx[:, c], ir[:, c])[:n] for c in (0, 1)], 1)
    V = np.zeros(n); i = int(off * R); w = v[:n - i]; V[i:i + len(w)] = w; duck = np.clip(ss.sosfiltfilt(ss.butter(1, 4, fs=R, output='sos'), abs(V)) / .06, 0, 1)[:, None]
    m = V[:, None] + fx * (1 - .4 * duck); t = np.arange(n) / R
    if cfg.get('music'):
        z = bed(cfg['music'], D, first, end) * (1 - .55 * duck); m += z; on = duck[:, 0] > .9
        if on.any():
            gap = 20 * np.log10(np.sqrt((V[on] ** 2).mean()) / max(np.sqrt((z[on] ** 2).mean()), 1e-6)); print(f'music is {gap:.0f} dB under the voice')
            if gap < 14: print(f'PROBLEM music: it covers the voice; lower music.volume to about {float(cfg["music"].get("volume", .45)) * 10 ** ((gap - 18) / 20):.2f}')
    m *= np.clip((D - t) / .5, 0, 1)[:, None]; k = abs(m).max(); write(OUT / 'mix.wav', m * (.89 / k if k > .89 or not v.any() and k > 0 else 1))
    ff('-i', OUT / 'mix.wav', '-b:a', '192k', OUT / 'mix.mp3')

# ---------- look ----------
def trim(paths):
    """Cut-out pictures: drop the see-through margin, so the product fills its space (one box for a whole set)."""
    im = [Image.open(p) for p in paths]
    if any(i.mode not in ('RGBA', 'LA', 'P') or i.size != im[0].size for i in im): return [p.as_uri() for p in paths]
    im = [i.convert('RGBA') for i in im]; b = [i.getchannel('A').point(lambda v: 255 * (v > 8)).getbbox() for i in im]; b = [x for x in b if x]
    if not b: return [p.as_uri() for p in paths]
    box = (min(x[0] for x in b), min(x[1] for x in b), max(x[2] for x in b), max(x[3] for x in b)); d = OUT / 'pics'; d.mkdir(exist_ok=True); out = []
    for i, p in zip(im, paths): o = d / f'{len(list(d.iterdir()))}.png'; i.crop(box).save(o); out.append(o.as_uri())
    return out
def rgb(h):
    if not re.fullmatch(r'#[0-9a-fA-F]{6}', h or ''): die(f'colour must look like #1A2B3C, got {h!r}')
    return [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
def lum(h): return sum(a * (c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4) for a, c in zip((.2126, .7152, .0722), rgb(h)))
def contrast(a, b): x, y = sorted((lum(a), lum(b))); return (y + .05) / (x + .05)
def theme(c):
    c = dict(c or {}); bg = c.setdefault('background', '#14213D'); dark = lum(bg) < .3; c.setdefault('accent', '#FCA311' if dark else '#C2410C')
    c.setdefault('text', '#FFFFFF' if dark else '#1B1B1B'); c.setdefault('glow', '#%02x%02x%02x' % tuple(int(255 * (v + (.17 if dark else .5) * (1 - v))) for v in rgb(bg)))
    c.setdefault('on_accent', max(('#111111', '#FFFFFF'), key=lambda h: contrast(h, c['accent'])))
    for a, b, m in (('text', 'background', 4.5), ('text', 'glow', 3), ('accent', 'background', 3), ('accent', 'glow', 2.2), ('on_accent', 'accent', 4)):
        k = contrast(c[a], c[b])
        if k < m: print(f'PROBLEM colours: {a} on {b} is hard to read (contrast {k:.1f}, wants {m})')
    return c | {'shadow': '#0007' if dark else '#0000'}

def plan(cfg):
    S = cfg.get('scenes') or die('"scenes" is empty'); says = []
    for k in set(cfg) - TOP_KEYS: die(f'unknown setting "{k}"')
    for n, s in enumerate(S, 1):
        for k in set(s) - SCENE_KEYS: die(f'scene {n}: unknown setting "{k}"')
        if s.get('items') and (s.get('media') or s.get('text') or s.get('pages')): die(f'scene {n}: "items" already brings its own titles and pictures; remove text/pages/media')
        pg = s.get('pages') or ([s['text']] if s.get('text') else []); s['pages_'] = [[l] if isinstance(l, str) else l for l in pg]
        spoken = s.get('say') or ' '.join(l for p in s['pages_'] for l in p).replace('*', '')
        w = tokens(spoken); s['at_'] = []
        for i in s.get('items', []): s['at_'].append(len(w)); w += tokens(i.get('say') or i['title'])
        if not w: die(f'scene {n}: needs "say" (or text)')
        says.append(w)
    off = .4; v, T = voice(cfg, says) if cfg.get('voice') else silent(says); T = [t + off for t in T]; end = off + len(v) / R; D = round(end + float(cfg.get('end_hold', 1.9)), 1)
    ev = []; out = []; i0 = 0; ts = []; A = [0.] + [T[i] - .3 for i in np.cumsum([len(s) for s in says])[:-1]] + [D]; ab = lambda p, w: need(p, w).as_uri()
    for n, (s, w) in enumerate(zip(S, says)):
        t = T[i0:i0 + len(w)]; i0 += len(w); a, b = A[n], A[n + 1]; stop = b if n < len(S) - 1 else end; o = {'a': a, 'b': b, 'small': s.get('small'), 'badge': s.get('badge'), 'note': s.get('note')}
        at = lambda k, d: d if k is None else t[k] if 0 <= k < len(t) else die(f'scene {n+1}: "word" {k} is out of range (0 to {len(t)-1})')
        if n: ev.append((whoosh(), t[0] - .45, .05, G.uniform(-.4, .4)))
        if s.get('logo'):
            g = s['logo']; g = {} if g is True else {'src': g} if isinstance(g, str) else g; src = g.get('src') or cfg.get('logo') or die('scene has a logo but "logo" is not set'); o['logo'] = {'src': ab(src, 'logo'), 'h': g.get('height', 260)}
        if s.get('badge'): ev += [(bell(2642, 2.4), a + .3, .085, 0), (bell(1760), a + .45, .05, 0)]
        if s.get('chips'):
            c = s['chips']; step = min(.4, (stop - t[0] - .5) / len(c)); o['chips'] = []
            for i, x in enumerate(c): x = {'label': x} if isinstance(x, str) else x; q = t[0] + .35 + i * step; o['chips'].append(x | {'t': q} | ({'image': ab(x['image'], 'chip image')} if x.get('image') else {})); ev.append((bell((1174.7, 1318.5, 1480, 1760, 1975.5)[i % 5], 1.3), q, .05, .5 - .25 * i))
        P = s['pages_']; m = sum(len(l.split()) for p in P for l in p); j = 0; o['pages'] = []
        for k, p in enumerate(P):
            L = []; gold = False; f = None
            for l in p:
                Q = []
                for x in l.split():
                    if x.startswith('*'): gold = True
                    q = float(np.interp(j * (len(t) / m), range(len(t)), t)); nx = float(np.interp((j + 1) * (len(t) / m), range(len(t)), t)) if (j + 1) * (len(t) / m) <= len(t) - 1 else q + .5
                    if k and f is None: q += .14
                    f = q if f is None else f; Q.append({'w': x.replace('*', ''), 'g': gold, 't': q - .06, 'd': max(.2, min(.5, (nx - q) * .95))}); j += 1
                    if x.rstrip('.,!?:;،؛؟').endswith('*'): gold = False
                L.append(Q)
            if k: o['pages'][-1]['erase'] = f - .28
            o['pages'].append({'lines': L})
        if s.get('items'):
            q = [t[i] for i in s['at_']]; o['items'] = [{'title': [[{'w': z, 't': 0, 'd': .1, 'g': True} for z in x['title'].split()]], 'image': trim([need(x['image'], 'item image')])[0] if x.get('frame') == 'none' else ab(x['image'], 'item image'), 'frame': x.get('frame', 'card'), 't': q[i], 'out': (q[i + 1] if i + 1 < len(q) else 1e4) - .08} for i, x in enumerate(s['items'])]
            ev += [(tap(240), z - .08, .22, 0) for z in q]; ts += [z + .3 for z in q]
        if s.get('media'):
            M = s['media']; im = M.get('images') or [M['image']]; fr = M.get('frame', 'card'); fr in ('phone', 'card', 'none') or die('frame must be phone, card or none')
            st = t[0] + .25; o['media'] = {'images': trim([need(x, 'media image') for x in im]) if fr == 'none' else [ab(x, 'media image') for x in im], 'frame': fr, 'wide': bool(M.get('wide')), 'tap': M.get('tap'), 'times': [a] + [st + (k + 1) * (stop - .3 - st) / len(im) for k in range(len(im) - 1)]}
            ev += [(tap() if M.get('tap') else bell(1480 + 120 * k, 1.1), z, .2 if M.get('tap') else .035, 0) for k, z in enumerate(o['media']['times'][1:])]
        if s.get('popup'):
            q = at(s['popup'].get('word'), (t[0] + stop) / 2); u = s['popup'].get('until'); o['popup'] = {k: s['popup'].get(k) for k in ('title', 'body', 'top')} | {'t': q, 'out': at(u, 0) if u is not None else None}
            if s['popup'].get('image'): o['popup']['image'] = ab(s['popup']['image'], 'popup image')
            ev += [(bell(1174.7, 1.6), q + .05, .06, 0), (bell(1760, 1.8), q + .22, .06, 0)]; ts.append(q + .5)
        if s.get('price'):
            x = s['price']; x = {'now': x} if isinstance(x, str) else x; q = at(x.get('word'), t[len(t) // 2]); o['price'] = {'now': x['now'], 'was': x.get('was'), 't': q}; ev.append((bell(2642, 1.8), q, .06, 0))
        if s.get('button'):
            x = s['button']; x = {'text': x} if isinstance(x, str) else dict(x); q = at(x.get('word'), t[len(t) // 2]); o['button'] = x | {'t': q}
            if x.get('image'): o['button']['image'] = ab(x['image'], 'button image')
            ev += [(tap(), q, .2, 0), (bell(1760, 1.6), q + .05, .05, 0)]
        if not s.get('items'): ts += [a + (b - a) * k for k in ((.35, .6, .9) if len(o['pages']) < 2 else (.25, .45, .65, .9))]
        out.append(o)
    ev.append((bell(2642, 2.4), end + .15, .06, 0)); mix(cfg, v, ev, D, off, [T[i] for i in np.cumsum([0] + [len(s) for s in says])[:-1]], end)
    c = theme(cfg.get('colors')); pat = cfg.get('pattern', 'none'); pat in PATTERNS or die(f'pattern must be one of {PATTERNS}'); F = cfg.get('fonts') or {}
    body = need(F['body'], 'fonts.body') if F.get('body') else FONTS / 'plex_arabic_medium.ttf'; bold = need(F['body_bold'], 'fonts.body_bold') if F.get('body_bold') else body if F.get('body') else FONTS / 'plex_arabic_bold.ttf'
    disp = need(F['headline'], 'fonts.headline') if F.get('headline') else bold
    dr = cfg.get('direction') or ('rtl' if re.search('[\u0590-\u08ff]', ' '.join(w for s in says for w in s)) else 'ltr'); data = {'dir': dr, 'pattern': pat, 'energy': float(cfg.get('energy', 1)), 'end': end, 'scenes': out}
    h = (HERE / 'template.html').read_text(encoding='utf-8')
    for k, x in {'BODY': body.as_uri(), 'BODYB': bold.as_uri(), 'DISP': disp.as_uri(), 'bg': c['background'], **c}.items(): h = h.replace(f'@{k}@', str(x))
    (OUT / 'ad.html').write_text(h.replace('/*DATA*/', json.dumps(data, ensure_ascii=False).replace('</', '<\\/')), encoding='utf-8')
    print(f'length {D} s, voice ends at {end:.1f} s, {len(S)} scenes start at', [round(x, 1) for x in A[:-1]])
    return D, sorted({round(min(t, D - .1), 2) for t in ts})

def node(*a):
    r = subprocess.run(['node', HERE / 'render.js', OUT / 'ad.html', *map(str, a)], capture_output=True, text=True, encoding='utf-8')
    if r.returncode: die('NO BROWSER: run "npm install playwright && npx playwright install chromium", or set CHROME_PATH' if r.returncode == 3 else r.stderr[-800:])
    print(r.stdout, end='')

if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[2] not in ('preview', 'video', 'music'): sys.exit(__doc__)
    for x in ('ffmpeg', 'node'): shutil.which(x) or die(f'{x} is not installed')
    f = Path(sys.argv[1]).resolve(); BASE = f.parent; OUT = BASE / 'build'; f.is_file() or die(f'file not found: {f}'); OUT.mkdir(exist_ok=True)
    if sys.argv[2] == 'music': listen(f); sys.exit()
    shutil.rmtree(OUT / 'pics', ignore_errors=True)
    try: cfg = json.loads(f.read_text(encoding='utf-8'))
    except ValueError as e: die(f'{f.name} is not valid JSON: {e}')
    D, ts = plan(cfg)
    fr = OUT / 'frames'; shutil.rmtree(fr, ignore_errors=True); fr.mkdir()
    if sys.argv[2] == 'preview':
        node(fr, 'still', .5, ','.join(map(str, ts))); n = len(ts); c = min(7, n); sheet = Image.new('RGB', (c * 366, -(-n // c) * 646), '#000')
        for i in range(n): sheet.paste(Image.open(fr / f's{i}.jpg'), (i % c * 366, i // c * 646))
        sheet.save(OUT / 'preview.png'); print('preview:', OUT / 'preview.png', '| sound:', OUT / 'mix.mp3')
    else:
        N = round(D * 30); pic = OUT / 'picture.mp4'; key = OUT / 'picture.key'; h = (OUT / 'ad.html').read_text(encoding='utf-8')
        now = hashlib.sha256(b''.join([re.sub(r'build/pics/\d+', 'pics', h).encode(), str(N).encode(), (HERE / 'render.js').read_bytes()] + [Path(url2pathname(u)).read_bytes() for u in re.findall(r'file://([^"\')]+)', h)])).hexdigest()
        if pic.is_file() and key.is_file() and key.read_text() == now: print('picture unchanged, only the sound is replaced')
        else:
            key.unlink(missing_ok=True); k = min(os.cpu_count() or 2, 6); cut = [N * i // k for i in range(k + 1)]
            with ThreadPoolExecutor(k) as ex: list(ex.map(lambda i: node(fr, 'video', 1.5, cut[i], cut[i + 1], 30), range(k)))
            have = len(list(fr.glob('*.jpg'))); have == N or die(f'only {have} of {N} frames were drawn')
            ff('-framerate', 30, '-i', fr / '%05d.jpg', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', 19, '-pix_fmt', 'yuv420p', pic); key.write_text(now)
        o = OUT / (re.sub(r'[^\w-]+', '-', cfg.get('name', 'ad')) + '.mp4')
        ff('-i', pic, '-i', OUT / 'mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', o)
        shutil.rmtree(fr); print('video:', o, f'{o.stat().st_size / 1e6:.1f} MB')
