"""Draws the picture at the top of the profile: map.svg for computers, map-small.svg for phones.

To change the words or move the train to the next stop, edit the lines below and run:

    pip install fonttools uharfbuzz
    python assets/make_map.py
"""
import math
import pathlib
import tempfile
import urllib.request

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

NAME = ['Nitish', 'Kumar', 'Yadav']
ABOUT = ['Computer science student', 'at IIIT-Delhi.']
FOCUS = [('q_sim', 'A state-vector quantum simulator.'), ('AI infra', 'From a Unix shell to multi-GPU training.')]
NOTE = 'Entangled: 0000 or 1111, never a mix.'
STOPS = ['Systems', 'Deep learning', 'GPU programming', 'LLM inference', 'Distributed training', 'Open source']
NOW = 0    # the stop the AI infra train has reached, counted from 0
MEET = 2   # the stop where q_sim joins

BOARD, INK, MUTE, LABEL, UNLIT = '#14121a', '#f6f3ec', '#aba6b6', '#845600', '#575163'
QUBITS = ['#14b8b1', '#ffc91f', '#f5328a', '#4f84ff']

HERE = pathlib.Path(__file__).resolve().parent
FONT = pathlib.Path(tempfile.gettempdir()) / 'AnekLatin.ttf'  # free under the Open Font License
if not FONT.exists():
    urllib.request.urlretrieve('https://raw.githubusercontent.com/google/fonts/main/ofl/aneklatin/AnekLatin%5Bwdth,wght%5D.ttf', FONT)
face = hb.Face(hb.Blob.from_file_path(str(FONT)))


# ---------- tools ----------

def n(v, places=1):
    """A number, written as short as possible."""
    s = f'{v:.{places}f}'
    s = s.rstrip('0').rstrip('.') if '.' in s else s
    return '0' if s in ('-0', '') else s


def shape(words, size, weight, width, track):
    font = hb.Font(face)
    font.set_variations({'wght': weight, 'wdth': width})
    buf = hb.Buffer()
    buf.add_str(words)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    k = size / face.upem
    return font, buf, k, [p.x_advance * k + track * size for p in buf.glyph_positions]


def wide(words, size, weight=400, width=100, track=0):
    """How much room the words take."""
    return sum(shape(words, size, weight, width, track)[3]) - track * size


def text(words, x, y, size, weight=400, width=100, fill=INK, anchor=0, track=0):
    """Words as shapes, so they look the same everywhere. anchor: 0 left, .5 middle, 1 right."""
    font, buf, k, steps = shape(words, size, weight, width, track)
    x -= (sum(steps) - track * size) * anchor
    pen = SVGPathPen(None, ntos=n)
    for glyph, p, step in zip(buf.glyph_infos, buf.glyph_positions, steps):
        font.draw_glyph_with_pen(glyph.codepoint, TransformPen(pen, (k, 0, 0, -k, x + p.x_offset * k, y - p.y_offset * k)))
        x += step
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def rail(points, r):
    """A line through the points with rounded corners, and its length."""
    at = lambda p: f'{n(p[0], 2)} {n(p[1], 2)}'
    d, length, last = 'M' + at(points[0]), 0, points[0]
    for a, b, c in zip(points, points[1:], points[2:]):
        p, q = math.dist(a, b), math.dist(b, c)
        ux, uy, vx, vy = (b[0] - a[0]) / p, (b[1] - a[1]) / p, (c[0] - b[0]) / q, (c[1] - b[1]) / q
        turn = math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)
        t = r * math.tan(abs(turn) / 2)
        start, end = (b[0] - ux * t, b[1] - uy * t), (b[0] + vx * t, b[1] + vy * t)
        d += f'L{at(start)}A{n(r)} {n(r)} 0 0 {int(turn > 0)} {at(end)}'
        length += math.dist(last, start) + r * abs(turn)
        last = end
    return d + 'L' + at(points[-1]), length + math.dist(last, points[-1])


# ---------- the picture ----------

class Picture:
    """k scales the lines and the trains."""

    def __init__(self, W, H, k):
        self.W, self.H, self.k = W, H, k
        self.stroke, self.body, self.cap, self.rim = 12 * k, 54 * k, 10.5 * k, 5 * k
        self.css, self.defs, self.lines, self.trains, self.stops, self.words = [], [], [], [], [], []

    def move(self, name, secs, marks, timing='linear'):
        """Animates the element with this class. marks: (second, declarations) pairs."""
        steps = (f'{n(min(100, max(0, t / secs * 100)), 2)}%{{{css}}}' for t, css in sorted(marks, key=lambda m: m[0]))
        self.css.append(f'.{name}{{animation:{name} {n(secs, 2)}s {timing} infinite}}@keyframes {name}{{{"".join(steps)}}}')

    def pulse(self, name, t):
        self.move(name, self.run, [(0, 'transform:none'), (t - .1, 'transform:none'), (t + .1, 'transform:scale(1.14)'), (t + .45, 'transform:none'), (self.run, 'transform:none')], 'ease-in-out')

    def building(self, d):
        """The stretch of a line that is still being built."""
        self.lines.append(f'<path d="{d}" stroke="{BOARD}" stroke-width="{n(self.stroke * .5)}" stroke-dasharray="{n(self.stroke * 1.3)} {n(self.stroke * .9)}"/>')

    def train(self, name, d, tail, windows=''):
        """A dark body with a light rim and three windows, standing with its tail this far along the line."""
        k = self.k
        self.defs.append(f'<path id="{name}" d="{d}"/>')
        shell = f'{n(self.body)} 9999" stroke-linecap="round'
        panes = f'0 {n(k)} ' + f'{n(13 * k)} {n(6.5 * k)} ' * 2 + f'{n(13 * k)} 9999'
        coat = lambda color, width, dash, more='': f'<use href="#{name}" stroke="{color}" stroke-width="{n(width)}" stroke-dasharray="{dash}"{more}/>'
        self.trains.append(f'<g class="{name}" stroke-dashoffset="{n(-tail)}">' + coat(INK, 2 * self.cap, shell) + coat(BOARD, 2 * self.cap - self.rim, shell)
                           + coat(UNLIT, 8.4 * k, panes) + coat(INK, 8.4 * k, panes, windows) + '</g>')

    def circuit(self, points, h_at, ties, end, speed, gate, tile, digit):
        """q_sim: four qubits as four lines, an H gate on the first, then a CNOT from each line to the next.

        All four trains are always equally far from the end of their line, so they pass each gate
        side by side. Windows: unlit is 0, lit is 1, flickering is both. One run ends in 0000, the next in 1111.
        """
        body, rim = self.body, self.rim
        rails, wires = [rail(p, 34 * self.k) for p in points], [p[-1][1] for p in points]
        far = max(length for _, length in rails) + body + 2 * self.cap    # from the tail of the train to the end of its line, at the start
        when = lambda left: (far - left) / speed                          # the second at which the tail has this far left to go
        passing, arrived, home = [when(end - x + body / 2) for x in [h_at] + ties], far / speed, when(body / 2)
        run = self.run = arrived + .9

        for i, ((d, length), color) in enumerate(zip(rails, QUBITS)):
            self.lines.append(f'<path d="{d}H{self.W + 20}" stroke="{color}" stroke-width="{n(self.stroke)}"/>')
            self.building(f'M{n(end + tile * .5 + self.stroke * 1.1)} {n(wires[i])}H{self.W + 20}')
            self.train(f'q{i}', d, length - (end - points[i][1][0]) - 60 * self.k, f' class="w{i}" opacity="0"')
            self.move(f'q{i}', run, [(0, f'stroke-dashoffset:{n(far - length)}'), (arrived, f'stroke-dashoffset:{n(-length)}'), (run, f'stroke-dashoffset:{n(-length)}')])
            beat, lights = .38, [(0, 'opacity:0')]
            for began in (0, run):   # once entangled, a train flickers in step with the others
                j = math.ceil((passing[i] - passing[0]) / (2 * beat) - 1e-6) * 2
                lights.append((began + passing[0] + j * beat, 'opacity:0'))
                while passing[0] + (j + 1) * beat < arrived:
                    j += 1
                    lights.append((began + passing[0] + j * beat, f'opacity:{j % 2}'))
                lights += [(began + run - .02, f'opacity:{j % 2}'), (began + run - .01, 'opacity:0')]
            self.move(f'w{i}', 2 * run, lights, 'ease-in-out')

        g = gate / 2
        self.stops.append(f'<g transform="translate({n(h_at)} {n(wires[0])})"><g class="g0"><rect x="{n(-g)}" y="{n(-g)}" width="{n(gate)}" height="{n(gate)}" rx="{n(gate * .22)}" '
                          f'fill="{BOARD}" stroke="{INK}" stroke-width="{n(rim)}"/>{text("H", 0, gate * .22, gate * .62, 700, 104, INK, .5)}</g></g>')
        self.pulse('g0', passing[0])
        for i, x in enumerate(ties):
            gap, r, t = wires[i + 1] - wires[i], gate * .36, passing[i + 1]
            plus = f'M{n(-r * .56)} 0H{n(r * .56)}M0 {n(-r * .56)}V{n(r * .56)}'
            self.stops.append(f'<g transform="translate({n(x)} {n(wires[i])})" stroke-width="{n(rim)}"><path d="M0 0V{n(gap)}" stroke="{INK}"/>'
                              f'<path class="t{i}" d="M0 0V{n(gap)}" stroke="{QUBITS[i]}" stroke-dasharray="{n(gap)} 9999" stroke-dashoffset="{n(gap)}"/>'
                              f'<circle class="g{i + 1}" r="{n(10.5 * self.k)}" fill="{INK}"/>'
                              f'<g transform="translate(0 {n(gap)})"><g class="g{i + 1}" stroke="{INK}"><circle r="{n(r)}" fill="{BOARD}"/><path d="{plus}"/></g></g></g>')
            self.pulse(f'g{i + 1}', t)
            self.move(f't{i}', run, [(0, f'stroke-dashoffset:{n(gap)}'), (t - .3, f'stroke-dashoffset:{n(gap)}'), (t + .02, 'stroke-dashoffset:0'),
                                     (t + .34, f'stroke-dashoffset:{n(-gap)}'), (run, f'stroke-dashoffset:{n(-gap)}')])

        for c in '01':
            self.defs.append(f'<g id="n{c}">{text(c, 0, digit * .335, digit, 700, 104, BOARD, .5)}</g>')
        for i, y in enumerate(wires):
            t = home + .08 * i
            self.stops.append(f'<g transform="translate({n(end)} {n(y)})"><g class="f{i}"><rect x="{n(-tile / 2)}" y="{n(-tile / 2)}" width="{n(tile)}" height="{n(tile)}" rx="{n(tile * .17)}" fill="{INK}"/>'
                              f'<use class="z{i}" href="#n0"/><use class="o{i}" href="#n1" opacity="0"/></g></g>')
            self.move(f'f{i}', run, [(0, 'transform:none'), (t, 'transform:none'), (t + .13, 'transform:scaleY(.04)'), (t + .27, 'transform:none'), (run, 'transform:none')], 'ease-in-out')
            self.move(f'z{i}', 2 * run, [(0, 'opacity:0'), (t + .13, 'opacity:1'), (run + t + .13, 'opacity:0'), (2 * run, 'opacity:0')], 'step-end')
            self.move(f'o{i}', 2 * run, [(0, 'opacity:1'), (t + .13, 'opacity:0'), (run + t + .13, 'opacity:1'), (2 * run, 'opacity:1')], 'step-end')

    def plan(self, start, stops, beyond, ring, meet=None):
        """AI infra: one line with six stops. The train stands at the stop it has reached, the rest is still being built.

        start: the points before the first stop. meet: where the stop shared with q_sim reaches up to.
        """
        r, now = 34 * self.k, stops[NOW]
        d, _ = rail(start + [beyond], r)
        self.lines.append(f'<path d="{d}" stroke="{INK}" stroke-width="{n(self.stroke)}"/>')
        way = (beyond[0] - now[0], beyond[1] - now[1])
        skip = (self.body / 2 + self.cap + self.stroke * .7) / math.hypot(*way)
        self.building(f'M{n(now[0] + way[0] * skip)} {n(now[1] + way[1] * skip)}L{n(beyond[0])} {n(beyond[1])}')
        tail = rail(start + [now], r)[1] - self.body / 2
        self.train('a', d, tail)
        still = f'stroke-dashoffset:{n(-tail)}'
        self.move('a', self.run, [(0, f'stroke-dashoffset:{n(self.body + 2 * self.cap)};opacity:1;animation-timing-function:cubic-bezier(.3,.5,.3,1)'), (1.5, f'{still};opacity:1'),
                                  (self.run - .6, f'{still};opacity:1'), (self.run - .15, f'{still};opacity:0'), (self.run, f'{still};opacity:0')])
        for i, (x, y) in enumerate(stops):
            if i == MEET and meet:
                self.stops.append(f'<rect x="{n(x - ring * 1.1)}" y="{n(meet - ring * 1.25)}" width="{n(ring * 2.2)}" height="{n(y - meet + ring * 2.5)}" rx="{n(ring * 1.1)}" fill="{BOARD}" stroke="{INK}" stroke-width="{n(self.rim * 1.1)}"/>')
            elif i != NOW:
                self.stops.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(ring)}" fill="{BOARD}" stroke="{INK}" stroke-width="{n(self.rim)}"/>')

    def stop_name(self, i, x, y, size, anchor=0):
        """The stop's name. The one the train has reached is bright and marked "Now"."""
        if i != NOW:
            self.words.append(text(STOPS[i], x, y, size, 400, 100, MUTE, anchor))
            return
        w, tag = wide(STOPS[i], size, 700), wide('Now', size * .8, 600)
        x -= (w + size * .5 + tag + size * .7) * anchor
        self.words.append(text(STOPS[i], x, y, size, 700))
        left, high = x + w + size * .5, size * 1.12
        self.words.append(f'<rect x="{n(left)}" y="{n(y - size * .9)}" width="{n(tag + size * .7)}" height="{n(high)}" rx="{n(size * .24)}" fill="{INK}"/>' + text('Now', left + size * .35, y - size * .06, size * .8, 600, 100, BOARD))

    def save(self, file):
        said = f'{" ".join(NAME)}. {" ".join(ABOUT)} Now building ' + ' '.join(f'{name}: {what}' for name, what in FOCUS)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.W} {self.H}" width="{self.W}" height="{self.H}" fill="none" role="img" aria-labelledby="about"><title id="about">{said}</title>'
               f'<style>{"".join(self.css)}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
               f'<defs>{"".join(self.defs)}<clipPath id="edge"><rect width="{self.W}" height="{self.H}" rx="{n(26 * self.k)}"/></clipPath></defs>'
               f'<g clip-path="url(#edge)"><path fill="{BOARD}" d="M0 0H{self.W}V{self.H}H0z"/>{"".join(self.lines + self.trains + self.stops + self.words)}</g></svg>\n')
        (HERE / file).write_text(svg, encoding='utf-8')
        print(f'{file}: {len(svg.encode()) / 1000:.0f} KB')


def computers():
    p = Picture(1280, 632, 1)
    p.words += [text(part, 58, 134 + i * 93, 109, 700, 115, INK, 0, -.03) for i, part in enumerate(NAME)]
    p.words += [text(part, 62, 372 + i * 35, 27.5) for i, part in enumerate(ABOUT)]

    x, y, w, h = 486, 34, 738, 168   # the departure board
    p.words += [f'<path d="M{x + 64} 0V{y + 9}M{x + w - 64} 0V{y + 9}" stroke="{INK}" stroke-width="5"/><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{INK}"/>',
                text('Now building', x + 32, y + 37, 23, 500, 100, LABEL)]
    column = x + 32 + max(wide(name, 50, 700, 110, -.015) for name, _ in FOCUS) + 30
    for i, (name, what) in enumerate(FOCUS):
        p.words += [text(name, x + 30.5, y + 88 + i * 55, 50, 700, 110, BOARD, 0, -.015), text(what, column, y + 86 + i * 55, 26.5, 400, 100, BOARD)]

    end, points = 1146, []
    for i in range(4):   # side by side along the bottom, then up and apart
        low, high, slope = 455 + 18 * i, 258 + 55 * i, 1000 + 62 * i
        points.append([(-20, low), (slope - low, low), (slope - high, high), (end, high)])
    p.circuit(points, 812, [892, 967, 1042], end, 185, 50, 47, 37)
    p.words.append(text(NOTE, 1224, 492, 24, 400, 100, MUTE, 1))

    line, stops = 554, [100, 312, 520, 745, 962, 1172]
    p.plan([(-20, line)], [(x, line) for x in stops], (1300, line), 13, 455)
    for i, x in enumerate(stops):
        p.stop_name(i, 62 if i == 0 else x, 602, 24, 0 if i == 0 else .5)
    p.save('map.svg')


def phones():
    p = Picture(420, 898, .72)
    p.words += [text(part, 22, 70 + i * 52, 58.5, 700, 115, INK, 0, -.03) for i, part in enumerate([' '.join(NAME[:-1]), NAME[-1]])]
    p.words.append(text(' '.join(ABOUT), 24, 160, 20.5))

    x, y, w, h = 20, 186, 380, 176
    p.words += [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{INK}"/>', text('Now building', x + 20, y + 28, 17, 500, 100, LABEL)]
    for i, (name, what) in enumerate(FOCUS):
        p.words += [text(name, x + 19, y + 65 + i * 66, 40, 700, 110, BOARD, 0, -.015), text(what, x + 20, y + 90 + i * 66, 18.5, 400, 100, BOARD)]

    end, points = 346, []
    for i in range(4):   # out of the left edge together, then apart
        side = i - 1.5
        low, high = 470.5 + 13 * side, 470.5 + 43 * side
        points.append([(-12, low), (76 - 30 * abs(side), low), (76, high), (end, high)])
    p.circuit(points, 122, [180, 230, 280], end, 72, 37, 35, 27)
    p.words.append(text(NOTE, 24, 588, 18, 400, 100, MUTE))

    first, step = 660, 42
    stops = [(42, first + step * i) for i in range(len(STOPS))]
    p.plan([(-12, 620), (42, 620)], stops, (42, 930), 9.5)
    for i, (x, y) in enumerate(stops):
        p.stop_name(i, 74, y + 7, 20.5)
    after = 74 + wide(STOPS[MEET], 20.5) + 16
    p.words += [f'<circle cx="{n(after + 15 * i)}" cy="{n(stops[MEET][1])}" r="5" fill="{color}"/>' for i, color in enumerate(QUBITS)]
    p.save('map-small.svg')


computers()
phones()
