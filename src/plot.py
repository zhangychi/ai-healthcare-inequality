"""Generate the README figure from aggregate results, using only the standard library."""
from pathlib import Path
import csv
from html import escape

folder = Path(__file__).resolve().parents[1] / 'results'
teal, orange, ink, muted = '#006e62', '#b14a24', '#142e43', '#465f70'
parts = []


def rect(x, y, w, h, color, r=0):
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>')


def text(x, y, label, size=17, color=ink, weight=400, align='start'):
    parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                 f'font-weight="{weight}" text-anchor="{align}">{escape(label)}</text>')


def dot(x, y, color, r=7):
    parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')


def header(category, title, subtitle):
    parts.append('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 478" width="960" height="478" '
                 'font-family="Arial, sans-serif" role="img"><title>' + escape(title) + '</title>')
    rect(0, 0, 960, 478, '#f5f8f8', 14)
    rect(34, 30, 16, 5, teal)
    text(61, 38, category, 15, teal, 700)
    text(34, 82, title, 30, ink, 700)
    text(35, 115, subtitle, 18, muted)


def save(caption, name="figure.svg"):
    rect(34, 414, 892, 1, '#c9d6d8')
    text(35, 452, caption, 16, muted)
    (folder / name).write_text('\n'.join(parts + ['</svg>']), encoding='utf8')


with (folder / 'simulation.csv').open() as f:
    rows = list(csv.DictReader(f))
header('SYNTHETIC DATA    /    METHOD CHECK', 'Can we recover a difference between stages?',
       'Education slopes in a simulation with partial carryover. The last row is a paired contrast.')
rect(23, 327, 910, 46, '#e1efeb', 7)
for i in range(6):
    x = 240 + 84 * i
    rect(x, 146, 1, 227, '#cedbdf')
    text(x, 399, f'{i/10:.1f}', 16, muted, align='middle')
for i, row in enumerate(rows[:5]):
    y = 162 + i * 47
    text(35, y + 6, row['measure'], 18, ink, 700 if i == 4 else 400)
    point, lo, hi, truth = [float(row[k]) for k in ['estimate', 'low', 'high', 'truth']]
    rect(240 + 840 * lo, y - 2, 840 * (hi - lo), 4, teal)
    dot(240 + 840 * point, y, teal)
    rect(239 + 840 * truth, y - 11, 3, 22, orange)
    text(925, y + 6, f'{point:.3f}   [{lo:.3f}, {hi:.3f}]', 17, ink, 400, 'end')
save('Teal: estimate and 95% HC3 interval     /     Rust: known simulation value     /     1,800 synthetic rows')

def load_csv(name):
    with (folder / name).open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def line(x1, y1, x2, y2, color, width=2):
    parts.append(f'<path d="M{x1} {y1} L{x2} {y2}" fill="none" stroke="{color}" stroke-width="{width}"/>')

parts.clear()
header('SYNTHETIC DATA    /    SITE ANALYSIS', 'A pooled estimate can hide variation',
       'Input minus reply slope by fictional site. Each site has a different imposed carryover.')
for i in range(7):
    x = 268 + i * 78
    line(x, 152, x, 359, muted if i == 1 else '#d4dfe3', 1)
    text(x, 390, f'{(i-1)/10:.1f}', 16, muted, align='middle')
for i, row in enumerate(load_csv('sites.csv')):
    y = 176 + 78 * i
    text(35, y+5, "Site " + row['site'], 19, ink, 700)
    text(112, y+5, "n = " + row['n'], 17, muted)
    value, lo, hi, truth = [float(row[k]) for k in ['estimate','low','high','truth']]
    line(346+780*lo, y, 346+780*hi, y, teal, 4)
    dot(346+780*value, y, teal)
    line(346+780*truth, y-12, 346+780*truth, y+12, orange, 3)
    text(920, y+6, f'{value:+.3f}', 21, ink, 700, 'end')
save('Teal: estimated contrast and 95% HC3 interval     /     Rust: imposed contrast', 'sites.svg')


def stress_plot(file, title, subtitle, label, field):
    parts.clear()
    header('SYNTHETIC DATA    /    200 REPLICATIONS', title, subtitle)
    for x, s in [(35, 'SCENARIO'), (681, 'MEAN'), (798, label), (921, 'COVERAGE')]:
        text(x, 158, s, 14, muted, 700, 'start' if x == 35 else 'end')
    for v in [-.1, 0, .1, .2, .3]:
        x = 327 + v*870
        line(x, 176, x, 362, muted if v == 0 else '#d8e2e6', 1)
        text(x, 391, f'{v:.1f}', 15, muted, align='middle')
    ref = 327 + .234*870
    line(ref, 176, ref, 362, orange, 2)
    for i, row in enumerate(load_csv(file+'.csv')):
        y = 194 + i*51
        value = float(row['mean'])
        x = 327 + 870*value
        line(ref, y, x, y, teal, 3)
        dot(x, y, teal)
        text(35, y+6, row['scenario'], 17, ink, 700)
        text(681, y+6, f'{value:.3f}', 18, ink, 700, 'end')
        fmt = '.1%' if field == 'retained' else '.3f'
        text(798, y+6, format(float(row[field]), fmt), 17, muted, 400, 'end')
        text(921, y+6, f"{float(row['coverage']):.1%}", 17, ink, 400, 'end')
    save('Rust line: true gap (0.234)    /    Coverage: share of intervals containing the true gap', file+'.svg')


stress_plot('rating_error', 'Random noise and systematic scoring error',
            'Mean estimated gap and its variability when only the reply score is perturbed.',
            'RUN SD', 'sd')
stress_plot('missing', 'Who is missing matters',
            'Complete-case estimates after changing which simulated records are retained.',
            'KEPT', 'retained')
