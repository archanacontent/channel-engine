"""Shared helpers for Hindi festival videos (timing, captions, camera, tags, covers)."""
import json, math, os, sys
os.environ.setdefault('VFONT', 'Hind')
sys.path.insert(0, '/home/claude/lakshmi')
from chars2 import *
from draw import _f, FONT

XDEFS = ('<defs><radialGradient id="sunglow"><stop offset="0" stop-color="#FFE8A0" stop-opacity=".9"/><stop offset="1" stop-color="#FFB040" stop-opacity="0"/></radialGradient>'
         '<radialGradient id="blueaura"><stop offset="0" stop-color="#7FB8FF" stop-opacity=".6"/><stop offset="1" stop-color="#7FB8FF" stop-opacity="0"/></radialGradient>'
         '<radialGradient id="cursglow"><stop offset="0" stop-color="#FF6A3D" stop-opacity=".6"/><stop offset="1" stop-color="#FF6A3D" stop-opacity="0"/></radialGradient>'
         '<radialGradient id="fireglow"><stop offset="0" stop-color="#FFF3C4" stop-opacity=".95"/><stop offset=".5" stop-color="#FFB040" stop-opacity=".6"/><stop offset="1" stop-color="#FF6A2A" stop-opacity="0"/></radialGradient>'
         '<linearGradient id="river" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6FB8D8"/><stop offset="1" stop-color="#2F7598"/></linearGradient>'
         '<linearGradient id="dawnriver" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E8A07A"/><stop offset="1" stop-color="#3A4A7A"/></linearGradient></defs>')


class Story:
    def __init__(self, timing_path):
        self.TM = json.load(open(timing_path)); self.TM[0]['start'] = 0.0
        self.SC = {s['scene']: s for s in self.TM}
        self.ALL = [(s['scene'], c) for s in self.TM for c in s['caps']]
        self.END = self.TM[-1]['end']

    def when(self, word, scene=None):
        for sc, c in self.ALL:
            if (scene is None or sc == scene) and word in c['text'].replace('*', ''):
                return c['start']
        print('MISSING', word); return 1e9

    def captions(self, t, y=1640):
        cur = None
        for _, c in self.ALL:
            if c['start'] <= t: cur = c
        return caption(cur['text'], t, cur['start'], y=y) if cur else ''

    def cam(self, name, t, cx=540, cy=1000, pan=40):
        a, b = self.SC[name]['start'], self.SC[name]['end']
        u = (t - a) / (b - a)
        z = 1.0 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
        dx = pan * math.sin(u * math.pi - math.pi / 2)
        return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'

    def frame(self, name, t, world, over='', y=1640):
        a, b = self.SC[name]['start'], self.SC[name]['end']
        fl = 0.5 * (1 - clamp((t - a) / 0.25)) if a > 0.1 else 0
        flash = f'<rect width="{W}" height="{H}" fill="#FFF8E0" opacity="{fl:.2f}"/>' if fl > 0 else ''
        fi = f'<rect width="{W}" height="{H}" fill="#0E0820" opacity="{1-clamp(t/0.6):.2f}"/>' if t < 0.6 else ''
        fo = clamp((t - (self.END - 0.7)) / 0.7)
        fade = f'<rect width="{W}" height="{H}" fill="#0E0820" opacity="{fo:.2f}"/>' if fo > 0 else ''
        return svg(XDEFS + f'<g transform="{self.cam(name, t)}">{world}</g>{over}{flash}{self.captions(t, y)}{fi}{fade}')


def tag(text, x, y, k, size=48, col='#FFE7B0'):
    if k <= 0: return ''
    w = _f(size).getlength(text) + 56
    return (f'<g transform="translate({x},{y}) scale({k:.3f})"><rect x="{-w/2:.0f}" y="{-size*0.95:.0f}" width="{w:.0f}" height="{size*1.85:.0f}" rx="22" fill="#3C2668" stroke="#FFD54A" stroke-width="5"/>'
            f'<text x="0" y="{size*0.36:.0f}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{size}" fill="{col}">{text}</text></g>')


def source_card(text, k, y=560):
    if k <= 0: return ''
    return (f'<g opacity="{k:.2f}"><rect x="120" y="{y-80}" width="840" height="140" rx="26" fill="#F4E4C1" stroke="#7A5232" stroke-width="6"/>'
            f'<text x="540" y="{y+12}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="44" fill="#5A2A10">{text}</text></g>')


def cover(path, greeting, line1, line2, world, sub=None):
    T = lambda y, size, txt, col, sw: f'<text x="540" y="{y}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{size}" fill="{col}" stroke="#1A1030" stroke-width="{sw}" stroke-linejoin="round" paint-order="stroke">{txt}</text>'
    gs = 70
    while _f(gs).getlength(greeting) > 900: gs -= 2
    gw = min(1000, _f(gs).getlength(greeting) + 100)
    over = (f'<rect x="{540-gw/2:.0f}" y="150" width="{gw:.0f}" height="130" rx="40" fill="#FFD54A" stroke="#1A1030" stroke-width="6"/>'
            f'<text x="540" y="{215+gs*0.36:.0f}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{gs}" fill="#2B1055">{greeting}</text>')
    s1 = 124
    while _f(s1).getlength(line1) > 980: s1 -= 4
    s2 = 150
    while _f(s2).getlength(line2) > 990: s2 -= 4
    over += T(470, s1, line1, '#FFFFFF', 16) + T(620, s2, line2, '#FFD54A', 18)
    if sub: over += T(760, 72, sub, '#FFE7B0', 10)
    open(path + '.svg', 'w').write(svg(XDEFS + world + over))
    import subprocess
    subprocess.run(['rsvg-convert', path + '.svg', '-o', path + '.png'], check=True)
    subprocess.run(['convert', path + '.png', '-quality', '92', path + '.jpg'], check=True)
