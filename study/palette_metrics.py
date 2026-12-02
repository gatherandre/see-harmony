"""Perceptual separation of See Harmony's chord-colour tables.

Reports, for each table, the number of distinct colours, the worst pair in OKLab
(dE x100, where roughly 20 is the threshold for two colours shown side by side being
reliably told apart) and how many pairs fall below that threshold.

Three tables are compared:

  DESIGNED      the original eleven-hue table, set from Palmer et al. (2013) for the
                mode axis and from musical tradition for the rest.
  INTERMEDIATE  the first listener-informed table, in which the elicited OKLab hue
                angles were written into the HSV hue field without conversion. It was
                never correct: the application showed colours no listener chose.
  LISTENER      the table as shipped. Eight colours rather than eleven, because chord
                types are grouped into families that share a hue (S5.4's own rule);
                three hues come from the elicitation and the rest are placed around
                them to keep the semantic layer's distinctions.

Run: python3 study/palette_metrics.py
"""
import itertools, math

def hsv2rgb(h, s, v):
    h = h % 360; c = v * s; x = c * (1 - abs((h / 60) % 2 - 1)); m = v - c
    r, g, b = [(c,x,0),(x,c,0),(0,c,x),(0,x,c),(x,0,c),(c,0,x)][int(h // 60) % 6]
    return (r + m, g + m, b + m)

def _lin(u): return u / 12.92 if u <= 0.04045 else ((u + 0.055) / 1.055) ** 2.4

def rgb2oklab(r, g, b):
    r, g, b = map(_lin, (r, g, b))
    l = 0.4122214708*r + 0.5363325363*g + 0.0514459929*b
    m = 0.2119034982*r + 0.6806995451*g + 0.1073969566*b
    s = 0.0883024619*r + 0.2817188376*g + 0.6299787005*b
    l, m, s = [math.copysign(abs(t) ** (1/3), t) for t in (l, m, s)]
    return (0.2104542553*l + 0.7936177850*m - 0.0040720468*s,
            1.9779984951*l - 2.4285922050*m + 0.4505937099*s,
            0.0259040371*l + 0.7827717662*m - 0.8086757660*s)

def dE(a, b):
    return 100 * math.dist(rgb2oklab(*hsv2rgb(*a)), rgb2oklab(*hsv2rgb(*b)))

DESIGNED = {'maj':(42,0.95,0.92), 'min':(235,0.88,0.65), 'dim':(348,0.72,0.40),
            'aug':(340,0.60,0.35), 'maj7':(288,0.78,0.82), 'min7':(200,0.82,0.72),
            'dom7':(14,1.00,0.88), 'dim7':(355,0.68,0.38), 'm7b5':(320,0.65,0.42),
            'minmaj7':(210,0.90,0.68), 'sus':(58,0.70,0.82)}

INTERMEDIATE = {'maj':(34,0.95,0.92), 'min':(249,0.88,0.65), 'dim':(274,0.72,0.40),
                'aug':(325,0.60,0.35), 'maj7':(60,0.78,0.82), 'min7':(200,0.82,0.72),
                'dom7':(8,1.00,0.88), 'dim7':(345,0.68,0.38), 'm7b5':(310,0.65,0.42),
                'minmaj7':(225,0.90,0.68), 'sus':(130,0.70,0.82)}

LISTENER = {'maj':(34,1.00,0.97), 'maj7':(33,1.00,0.67), 'dom7':(350,1.00,0.90),
            'sus':(148,1.00,0.80), 'min7':(209,0.61,0.98), 'min':(205,1.00,0.75),
            'minmaj7':(205,1.00,0.75), 'dim':(254,1.00,0.74), 'm7b5':(254,1.00,0.74),
            'dim7':(254,1.00,0.74), 'aug':(293,1.00,0.80)}

THRESHOLD = 22

def report(name, table):
    swatches = {}
    for k, v in table.items():
        swatches.setdefault(v, []).append(k)
    pairs = sorted((dE(a, b), swatches[a], swatches[b])
                   for a, b in itertools.combinations(swatches, 2))
    below = [p for p in pairs if p[0] < THRESHOLD]
    print(f"\n{name}: {len(swatches)} distinct colours, {len(pairs)} pairs")
    print(f"  worst pair {pairs[0][0]:.1f}  "
          f"({'/'.join(pairs[0][1])} vs {'/'.join(pairs[0][2])})")
    print(f"  {len(below)} of {len(pairs)} pairs below {THRESHOLD}")
    for d, a, b in pairs[:5]:
        print(f"    {d:5.1f}  {'/'.join(a):18s} vs {'/'.join(b)}")

if __name__ == '__main__':
    report('DESIGNED     (eleven hues, as specified in S5.4)', DESIGNED)
    report('INTERMEDIATE (eleven hues, unconverted)', INTERMEDIATE)
    report('LISTENER     (eight colours, as shipped)', LISTENER)
