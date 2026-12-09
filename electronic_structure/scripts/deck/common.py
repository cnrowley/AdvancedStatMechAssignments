"""Shared helpers for the lecture modules: data access and small numerics."""
import json, os
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
FIG = os.path.join(ROOT, 'figures')
HK = 2625.4996          # kJ/mol per hartree
EV = 27.211386          # eV per hartree
BOHR = 0.529177210903


def F(name):
    """Path of a generated figure."""
    p = os.path.join(FIG, name + '.png')
    if not os.path.exists(p):
        raise FileNotFoundError(p)
    return p


class Data:
    def __init__(self):
        self._c = {}

    def __getitem__(self, name):
        if name not in self._c:
            p = os.path.join(ROOT, 'data', name)
            self._c[name] = json.load(open(p)) if p.endswith('.json') else np.load(p)
        return self._c[name]


def curve_min(x, y):
    """Minimum of a sampled curve by a local parabola: (x_min, y_min)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    i = int(np.nanargmin(y))
    i = min(max(i, 1), len(x) - 2)
    c = np.polyfit(x[i - 1:i + 2], y[i - 1:i + 2], 2)
    xm = -c[1] / (2 * c[0])
    return xm, np.polyval(c, xm)


def bname(b):
    b = b.lower()
    if 'cc-pv' in b:
        pre, _, rest = b.partition('cc-pv')
        return pre + 'cc-pV' + rest.upper()
    if b.startswith('def2-'):
        return 'def2-' + b[5:].upper()
    return b.upper()
