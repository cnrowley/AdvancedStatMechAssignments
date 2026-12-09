"""Generate every figure used in the electronic-structure slide deck.

usage:  python make_figures.py            # all figures whose data exist
        python make_figures.py name ...   # selected figures

Figures are written to ../figures/*.png at 200 dpi, sized for the slide
regions they occupy (full width ~8.9 x 3.9 in, half width ~4.3 x 3.6 in).
"""
import json, os, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
FIG = os.path.join(HERE, '..', 'figures')
os.makedirs(FIG, exist_ok=True)

NAVY, TEAL, RED, ORANGE, GREY, PURPLE, GREEN = ('#2D2D8A', '#008080', '#C0392B', '#E08A00',
                                                '#808080', '#7B3294', '#4D9221')
CYC = [NAVY, RED, TEAL, ORANGE, PURPLE, GREY, GREEN, '#000000']
HK = 2625.4996          # kJ/mol per hartree
BOHR = 0.529177210903   # Angstrom

plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 13, 'axes.labelsize': 14,
    'axes.titlesize': 14, 'legend.fontsize': 11.5, 'xtick.labelsize': 12,
    'ytick.labelsize': 12, 'axes.spines.top': False, 'axes.spines.right': False,
    'axes.linewidth': 1.0, 'lines.linewidth': 2.2, 'savefig.dpi': 200,
    'axes.prop_cycle': matplotlib.cycler(color=CYC), 'mathtext.fontset': 'dejavusans',
    'legend.frameon': False,
})

REG = {}


def bname(b):
    """Conventional capitalisation of a basis-set name."""
    b = b.lower()
    if 'cc-pv' in b:
        pre, _, rest = b.partition('cc-pv')
        return pre + 'cc-pV' + rest.upper()
    if b.startswith('def2-'):
        return 'def2-' + b[5:].upper()
    return b.upper()


def fig(name):
    def deco(f):
        REG[name] = f
        return f
    return deco


def load(name):
    p = os.path.join(DATA, name)
    if not os.path.exists(p):
        raise FileNotFoundError(p)
    return json.load(open(p)) if p.endswith('.json') else np.load(p)


def save(f, name):
    f.savefig(os.path.join(FIG, name + '.png'), bbox_inches='tight', pad_inches=0.06,
              facecolor='white')
    plt.close(f)


# =============================================================== Lecture 1
@fig('h2p_geometry')
def h2p_geometry():
    f, ax = plt.subplots(figsize=(4.4, 3.0))
    A, B, e = np.array([0, 0]), np.array([3, 0]), np.array([1.2, 1.7])
    for p, lab in [(A, 'A'), (B, 'B')]:
        ax.add_patch(Circle(p, 0.22, color=RED, zorder=3))
        ax.text(p[0], p[1], '+', color='white', ha='center', va='center', fontsize=16,
                weight='bold', zorder=4)
        ax.text(p[0], p[1] - 0.48, f'proton {lab}\n$q=+1\\,e$', ha='center', va='top', fontsize=12)
    ax.add_patch(Circle(e, 0.14, color=NAVY, zorder=3))
    ax.text(e[0], e[1] + 0.3, 'electron, $q=-1\\,e$', ha='center', fontsize=12)
    for p, lab, off in [(A, '$r_A$', (-0.35, 0.05)), (B, '$r_B$', (0.3, 0.1))]:
        ax.plot([p[0], e[0]], [p[1], e[1]], '--', color=GREY, lw=1.5)
        m = (p + e) / 2
        ax.text(m[0] + off[0], m[1] + off[1], lab, fontsize=15, color=NAVY)
    ax.annotate('', xy=(B[0] - 0.25, -0.05), xytext=(A[0] + 0.25, -0.05),
                arrowprops=dict(arrowstyle='<->', color='black', lw=1.5))
    ax.text(1.5, 0.1, '$R$', fontsize=15, ha='center')
    ax.set_xlim(-0.8, 3.8); ax.set_ylim(-1.3, 2.3); ax.set_aspect('equal'); ax.axis('off')
    save(f, 'h2p_geometry')


@fig('h2p_exact_lcao')
def h2p_exact_lcao():
    d = load('h2plus.json')
    R = np.array(d['R_bohr'])
    ex = (np.array(d['hf_aug-cc-pv5z']) - d['Hatom_hf_aug-cc-pv5z'])
    f, ax = plt.subplots(figsize=(4.6, 3.6))
    ax.plot(R, ex, color='black', label='exact')
    ax.plot(R, np.array(d['lcao_plus']) + 0.5, color=NAVY, ls='--', label=r'LCAO $E_+$ (bonding)')
    ax.plot(R, np.array(d['lcao_minus']) + 0.5, color=RED, ls='--', label=r'LCAO $E_-$ (antibonding)')
    ax.axhline(0, color=GREY, lw=0.8)
    ax.set_xlim(0.8, 8); ax.set_ylim(-0.13, 0.25)
    ax.set_xlabel('$R$ / bohr'); ax.set_ylabel(r'$E - E_{\mathrm{H}}$ / $E_h$')
    i = np.argmin(ex)
    ax.annotate(f'exact: $R_e$ = 2.00 bohr\n$D_e$ = {-ex[i]:.4f} $E_h$', xy=(R[i], ex[i]),
                xytext=(3.6, -0.105), fontsize=11, arrowprops=dict(arrowstyle='->', color='black'))
    ax.legend(loc='upper right')
    save(f, 'h2p_exact_lcao')


@fig('pes_overview')
def pes_overview():
    d = load('h2plus.json')
    R = np.array(d['R_bohr']) * BOHR
    E = (np.array(d['hf_aug-cc-pv5z']) - d['Hatom_hf_aug-cc-pv5z']) * HK
    f, ax = plt.subplots(figsize=(4.5, 3.5))
    ax.plot(R, E, color=NAVY)
    ax.axhline(0, color=GREY, lw=0.8, ls=':')
    i = np.argmin(E)
    ax.annotate('', xy=(R[i], 0), xytext=(R[i], E[i]), arrowprops=dict(arrowstyle='<->', color=RED))
    ax.text(R[i] + 0.08, E[i] / 2, f'$D_e$ = {-E[i]:.0f} kJ/mol', color=RED, fontsize=12)
    ax.plot(R[i], E[i], 'o', color=RED)
    ax.text(R[i] + 0.25, E[i] - 5, '$r_e$ = 1.06 Å', fontsize=12, color=RED, va='center')
    ax.text(3.0, 18, r'H + H$^+$', fontsize=12)
    ax.text(0.72, 170, '← nuclear repulsion dominates', fontsize=10.5, color=GREY)
    ax.set_xlim(0.45, 4.2); ax.set_ylim(-300, 260)
    ax.set_xlabel('H–H distance / Å'); ax.set_ylabel('E / kJ mol$^{-1}$')
    ax.set_title(r'H$_2^+$ potential energy curve', fontsize=13)
    save(f, 'pes_overview')


def s1(x, y, z, cx):
    return np.exp(-np.sqrt((x - cx) ** 2 + y ** 2 + z ** 2)) / np.sqrt(np.pi)


@fig('lcao_1s')
def lcao_1s():
    R = 2.0
    x = np.linspace(-4, 6, 600)
    a, b = s1(x, 0, 0, 0), s1(x, 0, 0, R)
    S = np.exp(-R) * (1 + R + R * R / 3)
    p = (a + b) / np.sqrt(2 * (1 + S)); m = (a - b) / np.sqrt(2 * (1 - S))
    f, axs = plt.subplots(1, 2, figsize=(8.8, 3.6))
    ax = axs[0]
    ax.plot(x, a, color=TEAL, ls='--', label='$1s_A$'); ax.plot(x, b, color=ORANGE, ls='--', label='$1s_B$')
    ax.plot(x, p, color=NAVY, label=r'$\psi_+ \propto 1s_A + 1s_B$')
    ax.plot(x, m, color=RED, label=r'$\psi_- \propto 1s_A - 1s_B$')
    ax.axhline(0, color=GREY, lw=0.8)
    ax.set_title('wavefunctions along the bond axis'); ax.set_xlabel('$z$ / bohr')
    ax.set_ylim(-0.6, 0.85)
    ax.legend(loc='upper left', fontsize=9.5, ncol=2)
    ax = axs[1]
    ax.plot(x, p ** 2, color=NAVY, label=r'$|\psi_+|^2$')
    ax.plot(x, m ** 2, color=RED, label=r'$|\psi_-|^2$')
    ax.plot(x, (a ** 2 + b ** 2) / 2, color=GREY, ls=':', label='average of atoms')
    ax.set_title('probability density'); ax.set_xlabel('$z$ / bohr')
    ax.set_ylim(0, 0.42)
    ax.legend(loc='upper right', fontsize=9.5)
    for ax in axs:
        for c in (0, R):
            ax.axvline(c, color=GREY, lw=0.6, ls=':')
    axs[1].annotate('density builds up\nbetween nuclei', xy=(1.0, 0.075), xytext=(-3.9, 0.25),
                    fontsize=10.5, color=NAVY, arrowprops=dict(arrowstyle='->', color=NAVY))
    f.tight_layout()
    save(f, 'lcao_1s')


@fig('h2p_SJK')
def h2p_SJK():
    d = load('h2plus.json')
    R = np.array(d['R_bohr'])
    f, ax = plt.subplots(figsize=(4.5, 3.4))
    ax.plot(R, d['S'], label='$S(R)$ overlap', color=TEAL)
    ax.plot(R, d['J'], label='$J(R)$ Coulomb', color=NAVY)
    ax.plot(R, d['K'], label='$K(R)$ exchange', color=RED)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.set_xlim(0.8, 8); ax.set_xlabel('$R$ / bohr'); ax.set_ylabel('integral value (a.u.)')
    ax.legend(loc='lower right')
    save(f, 'h2p_SJK')


@fig('h2p_mo_contours')
def h2p_mo_contours():
    R = 2.0
    z = np.linspace(-4.5, 6.5, 500); y = np.linspace(-4, 4, 360)
    Z, Y = np.meshgrid(z, y)
    a, b = s1(Z, Y, 0, 0), s1(Z, Y, 0, R)
    S = np.exp(-R) * (1 + R + R * R / 3)
    f, axs = plt.subplots(1, 2, figsize=(8.8, 3.0))
    for ax, psi, lab in [(axs[0], (a + b) / np.sqrt(2 * (1 + S)), r'bonding $1\sigma_g$ ($\psi_+$)'),
                         (axs[1], (a - b) / np.sqrt(2 * (1 - S)), r'antibonding $1\sigma_u$ ($\psi_-$)')]:
        lv = np.array([0.03, 0.06, 0.1, 0.2, 0.3, 0.4])
        ax.contour(Z, Y, psi, levels=lv, colors=NAVY, linewidths=1.3)
        ax.contour(Z, Y, psi, levels=-lv[::-1], colors=RED, linewidths=1.3, linestyles='solid')
        ax.contourf(Z, Y, psi, levels=[0.03, 10], colors=[NAVY], alpha=0.12)
        ax.contourf(Z, Y, psi, levels=[-10, -0.03], colors=[RED], alpha=0.12)
        ax.plot([0, R], [0, 0], 'ko', ms=5)
        if 'anti' in lab:
            ax.axvline(R / 2, color='black', ls='--', lw=1)
            ax.text(R / 2 + 0.15, 3.2, 'nodal plane', fontsize=11)
        ax.set_title(lab); ax.set_aspect('equal'); ax.axis('off')
    save(f, 'h2p_mo_contours')


@fig('h2p_basis_ladder')
def h2p_basis_ladder():
    d = load('h2plus.json')
    R = np.array(d['R_bohr'])
    f, ax = plt.subplots(figsize=(4.6, 3.6))
    ax.plot(R, np.array(d['lcao_plus']) + 0.5, color=GREY, ls='--', label='LCAO, 1s ($\\zeta$=1): 2 functions')
    labs = {'sto-3g': 'STO-3G: 2 functions', 'cc-pvdz': 'cc-pVDZ: 10 functions',
            'cc-pvtz': 'cc-pVTZ: 28 functions', 'aug-cc-pv5z': 'aug-cc-pV5Z ≈ exact'}
    cols = {'sto-3g': ORANGE, 'cc-pvdz': TEAL, 'cc-pvtz': NAVY, 'aug-cc-pv5z': 'black'}
    for b in ['sto-3g', 'cc-pvdz', 'cc-pvtz', 'aug-cc-pv5z']:
        ax.plot(R, np.array(d['hf_' + b]) + 0.5, label=labs[b], color=cols[b],
                lw=2.6 if b == 'aug-cc-pv5z' else 2)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.set_xlim(1.0, 6); ax.set_ylim(-0.115, 0.125)
    ax.set_xlabel('$R$ / bohr'); ax.set_ylabel(r'$E - E_{\mathrm{H}}$(exact) / $E_h$')
    ax.legend(loc='upper right', fontsize=9.5)
    save(f, 'h2p_basis_ladder')


@fig('pople_diagram')
def pople_diagram():
    f, ax = plt.subplots(figsize=(4.6, 3.6))
    meth = ['HF', 'MP2', 'CCSD', 'CCSD(T)', 'Full CI']
    bas = ['minimal\n(STO-3G)', 'double-ζ\n(cc-pVDZ)', 'triple-ζ\n(cc-pVTZ)', 'quadruple-ζ\n(cc-pVQZ)', 'complete\nbasis']
    for i in range(5):
        for j in range(5):
            c = '#F2F2F7'
            ax.add_patch(FancyBboxPatch((j + 0.08, i + 0.08), 0.84, 0.84,
                                        boxstyle='round,pad=0,rounding_size=0.08', fc=c, ec='white'))
    ax.add_patch(FancyBboxPatch((4.08, 4.08), 0.84, 0.84, boxstyle='round,pad=0,rounding_size=0.08',
                                fc=NAVY, ec='white'))
    ax.text(4.5, 4.5, 'exact', color='white', ha='center', va='center', fontsize=12, weight='bold')
    ax.add_patch(FancyBboxPatch((0.08, 4.08), 0.84, 0.84, boxstyle='round,pad=0,rounding_size=0.08',
                                fc=TEAL, ec='white', alpha=0.85))
    ax.text(0.5, 4.5, 'HF\nlimit', color='white', ha='center', va='center', fontsize=10.5,
            weight='bold')
    ax.set_xticks(np.arange(5) + 0.5); ax.set_xticklabels(meth, fontsize=12)
    ax.set_yticks(np.arange(5) + 0.5); ax.set_yticklabels(bas, fontsize=11.5)
    ax.xaxis.set_ticks_position('bottom')
    ax.set_xlim(0, 5); ax.set_ylim(0, 5)
    ax.set_xlabel('method (electron correlation) →')
    ax.set_ylabel('basis set →')
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    ax.annotate('', xy=(4.3, 4.3), xytext=(0.7, 0.7),
                arrowprops=dict(arrowstyle='->', color=RED, lw=2.5))
    ax.text(2.55, 1.85, 'cost ↑\naccuracy ↑', color=RED, fontsize=12, weight='bold')
    save(f, 'pople_diagram')


# =============================================================== Lecture 2
@fig('scf_flowchart')
def scf_flowchart():
    f, ax = plt.subplots(figsize=(4.4, 3.9))
    steps = ['choose geometry + basis set\ncompute $S_{\\mu\\nu}$, $h_{\\mu\\nu}$, $(\\mu\\nu|\\lambda\\sigma)$',
             'initial guess for $\\mathbf{C}$ (density $\\mathbf{P}$)',
             'build Fock matrix $\\mathbf{F}(\\mathbf{P})$',
             'solve $\\mathbf{FC} = \\mathbf{SC}\\boldsymbol{\\varepsilon}$  → new $\\mathbf{C}$, $\\mathbf{P}$',
             'converged?  ($\\Delta E$, $\\Delta\\mathbf{P}$ small)']
    ys = [4.4, 3.4, 2.4, 1.4, 0.4]
    for s, y in zip(steps, ys):
        col = NAVY if y != 0.4 else TEAL
        ax.add_patch(FancyBboxPatch((0.2, y - 0.32), 4.0, 0.64, boxstyle='round,pad=0.02,rounding_size=0.12',
                                    fc='white', ec=col, lw=1.8))
        ax.text(2.2, y, s, ha='center', va='center', fontsize=10.5)
    for y1, y2 in zip(ys[:-1], ys[1:]):
        ax.annotate('', xy=(2.2, y2 + 0.33), xytext=(2.2, y1 - 0.33),
                    arrowprops=dict(arrowstyle='->', lw=1.5))
    ax.plot([4.2, 4.65, 4.65], [0.4, 0.4, 2.4], color=RED, lw=1.5)
    ax.annotate('', xy=(4.2, 2.4), xytext=(4.65, 2.4), arrowprops=dict(arrowstyle='->', lw=1.5, color=RED))
    ax.text(4.75, 1.4, 'no:\nupdate\nP', color=RED, fontsize=10.5, va='center')
    ax.annotate('', xy=(2.2, -0.45), xytext=(2.2, 0.07), arrowprops=dict(arrowstyle='->', color=TEAL, lw=1.5))
    ax.text(2.35, -0.3, 'yes → energy, orbitals', fontsize=10.5, color=TEAL, va='center')
    ax.set_xlim(0, 5.4); ax.set_ylim(-0.6, 4.9); ax.axis('off')
    save(f, 'scf_flowchart')


@fig('scf_convergence')
def scf_convergence():
    d = load('water.json')
    tr = d['scf_trace']; E = np.array([t['E'] for t in tr]); Ed = np.array(d['scf_trace_diis'])
    Ef = min(E.min(), Ed.min())
    f, ax = plt.subplots(figsize=(4.6, 3.5))
    n1 = np.arange(1, len(E) + 1); n2 = np.arange(1, len(Ed) + 1)
    ax.semilogy(n1, np.maximum(E - Ef, 1e-11), 'o-', ms=3.5, color=NAVY, label='simple iterations (damped)')
    ax.semilogy(n2, np.maximum(Ed - Ef, 1e-11), 's-', ms=3.5, color=RED, label='with DIIS acceleration')
    ax.axhline(1.6e-6, color=GREY, ls='--', lw=1)
    ax.text(n1[-1] * 0.98, 2.3e-6, '0.001 kcal/mol', ha='right', fontsize=10, color=GREY)
    ax.set_xlabel('SCF iteration'); ax.set_ylabel(r'$E - E_{\mathrm{final}}$ / $E_h$')
    ax.set_title(r'H$_2$O, HF/cc-pVTZ, core-Hamiltonian guess', fontsize=12)
    ax.legend(loc='upper right', fontsize=10)
    save(f, 'scf_convergence')


def _contour_panel(ax, X, Y, F, atoms, title, lv=None):
    m = np.abs(F).max()
    lv = lv if lv is not None else np.array([0.03, 0.06, 0.1, 0.16, 0.25, 0.4]) * (m / 0.6 if m < 0.6 else 1)
    ax.contour(X, Y, F, levels=lv, colors=NAVY, linewidths=1.0)
    ax.contour(X, Y, F, levels=-lv[::-1], colors=RED, linewidths=1.0)
    ax.contourf(X, Y, F, levels=[lv[0], 1e3], colors=[NAVY], alpha=0.13)
    ax.contourf(X, Y, F, levels=[-1e3, -lv[0]], colors=[RED], alpha=0.13)
    ax.plot(atoms[:, 0], atoms[:, 1], 'o', color='black', ms=4)
    ax.set_title(title, fontsize=11); ax.set_aspect('equal'); ax.axis('off')


WMO_NAMES = {'2a1': '2a$_1$', '1b2': '1b$_2$', '3a1': '3a$_1$', '1b1': '1b$_1$', '4a1': '4a$_1$',
             '2b2': '2b$_2$', '1a1': '1a$_1$'}
WMO_ROLE = {'2a1': 'O 2s + H 1s, bonding', '1b2': 'O 2p + H 1s, O–H bonding',
            '3a1': 'O 2p/2s + H 1s, lone pair', '1b1': 'O 2p$_\\perp$, nonbonding (HOMO)',
            '4a1': 'O–H antibonding (LUMO)', '2b2': 'O–H antibonding'}


def _render_mo(F, grid, yshift, atoms, iso, png):
    """Two-phase isosurface (navy +, orange −) of one MO with a ball-and-stick water."""
    import pyvista as pv
    n = len(grid); h = grid[1] - grid[0]
    img = pv.ImageData(dimensions=(n, n, n), spacing=(h, h, h), origin=(grid[0], grid[0] + yshift, grid[0]))
    img.point_data['f'] = F.ravel(order='F')
    p = pv.Plotter(off_screen=True, window_size=(900, 900))
    p.set_background('white')
    for sgn, col in ((1, NAVY), (-1, ORANGE)):
        s = img.contour([sgn * iso], scalars='f')
        if s.n_points:
            p.add_mesh(s, color=col, opacity=0.78, smooth_shading=True, specular=0.4,
                       specular_power=20, ambient=0.25)
    O, H1, H2 = atoms
    for a, r, c in ((O, 0.55, RED), (H1, 0.38, '#E6E6E6'), (H2, 0.38, '#E6E6E6')):
        p.add_mesh(pv.Sphere(radius=r, center=a, theta_resolution=40, phi_resolution=40),
                   color=c, smooth_shading=True, specular=0.5)
    for Hh in (H1, H2):
        p.add_mesh(pv.Tube(pointa=O, pointb=Hh, radius=0.14, n_sides=24), color='#666666',
                   smooth_shading=True)
    # oblique view: molecular plane (xy) tilted toward the viewer, C2 axis (y) up
    c = np.array([0.0, 0.5, 0.0])
    az, el = np.deg2rad(60), np.deg2rad(20)          # rotate 60° about C2, look 20° down
    v = np.array([np.sin(az) * np.cos(el), np.sin(el), np.cos(az) * np.cos(el)])
    p.camera.position = tuple(c + 24 * v)
    p.camera.focal_point = tuple(c); p.camera.up = (0, 1, 0)
    p.camera.view_angle = 30
    p.enable_anti_aliasing('ssaa')
    p.screenshot(png); p.close()


@fig('water_mos')
def water_mos():
    import matplotlib.image as mpimg, tempfile
    d = np.load(os.path.join(DATA, 'water_mos3d.npz'))
    labs = list(d['labels']); eps = d['eps']
    show = ['2a1', '1b2', '3a1', '1b1', '4a1', '2b2']
    f, axs = plt.subplots(2, 3, figsize=(8.2, 4.2))
    tmp = tempfile.mkdtemp(); ims = {}
    for lab in show:
        png = os.path.join(tmp, lab + '.png')
        _render_mo(d['mo'][labs.index(lab)], d['grid'], float(d['yshift']), d['atoms'], 0.08, png)
        ims[lab] = mpimg.imread(png)[..., :3]
    ink = np.any([(im < 0.97).any(-1) for im in ims.values()], axis=0)   # common crop, same scale
    r, c = np.where(ink); r0, r1, c0, c1 = r.min() - 10, r.max() + 10, c.min() - 10, c.max() + 10
    for ax, lab in zip(axs.ravel(), show):
        k = labs.index(lab)
        ax.imshow(ims[lab][max(r0, 0):r1, max(c0, 0):c1]); ax.axis('off')
        tag = ' HOMO' if lab == '1b1' else ' LUMO' if lab == '4a1' else ''
        ax.set_title(f'{WMO_NAMES[lab]}{tag}   ε = {eps[k]:+.3f} $E_h$'.replace('-', '−'),
                     fontsize=12, color=NAVY if k <= 4 else GREY)
    f.text(0.5, 0.01, 'H$_2$O, HF/def2-SVP; isosurfaces ±0.08 a.u. (navy +, orange −); '
           '1a$_1$ (O 1s) not shown', ha='center', fontsize=13, color=GREY)
    f.tight_layout(rect=(0, 0.04, 1, 1), h_pad=0.4, w_pad=1.2)
    save(f, 'water_mos')


@fig('water_mo_diagram')
def water_mo_diagram():
    d = np.load(os.path.join(DATA, 'water_mos3d.npz'))
    labs = list(d['labels']); eps = dict(zip(labs, d['eps']))
    # broken energy axis: the empty ranges (−1.14…−0.80 and −0.40…+0.10 Eh) are squeezed 6×
    tb = np.array([-1.40, -1.14, -0.80, -0.40, 0.10, 0.35])
    fac = np.array([1, 1 / 6, 1, 1 / 6, 1])
    db = np.concatenate([[tb[0]], tb[0] + np.cumsum(np.diff(tb) * fac)])
    Y = lambda v: np.interp(v, tb, db)
    e2s, e2p, e1s = Y(float(d['O_2s'])), Y(float(d['O_2p'])), Y(float(d['H_1s']))
    E = {k: Y(v) for k, v in eps.items()}
    f, ax = plt.subplots(figsize=(5.6, 4.1))
    xO, xM, xH, hw = 0.0, 2.1, 4.1, 0.32
    def level(x, e, col='black', w=hw, lw=2.4):
        ax.plot([x - w, x + w], [e, e], color=col, lw=lw, solid_capstyle='butt', zorder=3)
    def elec(x, e, n=2):
        for dx, s in ((-0.09, 1), (0.09, -1))[:n]:
            ax.annotate('', xy=(x + dx, e + 0.03 * s), xytext=(x + dx, e - 0.03 * s), zorder=4,
                        arrowprops=dict(arrowstyle='-|>', lw=1.1, color='black', mutation_scale=7,
                                        shrinkA=0, shrinkB=0))
    level(xO, e2s); elec(xO, e2s)
    for dx in (-0.42, 0, 0.42):
        level(xO + dx, e2p, w=0.17)
    elec(xO - 0.42, e2p); elec(xO, e2p, 1); elec(xO + 0.42, e2p, 1)
    ax.text(xO - 0.85, e2s, 'O 2s', ha='right', va='center', fontsize=13)
    ax.text(xO - 0.85, e2p, 'O 2p', ha='right', va='center', fontsize=13)
    for dx in (-0.2, 0.2):
        level(xH + dx, e1s, w=0.15); elec(xH + dx, e1s, 1)
    ax.text(xH + 0.5, e1s, '2 H 1s', ha='left', va='center', fontsize=13)
    occ = ['2a1', '1b2', '3a1', '1b1']
    for lab in ['2a1', '1b2', '3a1', '1b1', '4a1', '2b2']:
        e = E[lab]; col = NAVY if lab in occ else GREY
        level(xM, e, col)
        if lab in occ:
            elec(xM, e)
        ax.text(xM + hw + 0.08, e, WMO_NAMES[lab], ha='left', va='center', fontsize=13, color=col,
                zorder=5, bbox=dict(boxstyle='square,pad=0.05', fc='white', ec='none'))
        if lab in ('1b1', '4a1'):
            ax.text(xM - hw - 0.08, e, 'HOMO' if lab == '1b1' else 'LUMO', ha='right', va='center',
                    fontsize=12, color=col, zorder=5, bbox=dict(boxstyle='square,pad=0.05', fc='white', ec='none'))
    links = {'2a1': 'sH', '1b2': 'pH', '3a1': 'pH', '1b1': 'p', '4a1': 'pH', '2b2': 'pH'}
    for lab, src in links.items():
        e = E[lab]
        for ch, (x0, e0) in (('s', (xO + hw, e2s)), ('p', (xO + 0.42 + 0.17, e2p)), ('H', (xH - 0.35, e1s))):
            if ch in src:
                xa, xb = (x0, xM - hw) if ch != 'H' else (xM + hw, x0)
                ea, eb = (e0, e) if ch != 'H' else (e, e0)
                ax.plot([xa, xb], [ea, eb], ls=(0, (3, 3)), lw=0.8, color=GREY, zorder=1)
    top = db[-1] + 0.02
    for x, lab in ((xO, 'O'), (xM, 'H$_2$O'), (xH, '2 H')):
        ax.text(x, top, lab, ha='center', va='bottom', fontsize=14, weight='bold')
    ticks = [-1.4, -1.3, -1.2, -0.8, -0.7, -0.6, -0.5, -0.4, 0.2, 0.3]
    ax.set_yticks(Y(np.array(ticks)))
    ax.set_yticklabels([f'{v:.1f}'.replace('-', '−') for v in ticks])
    for k in (1, 3):                                     # break marks on the axis
        ym = (db[k] + db[k + 1]) / 2
        for dy in (-0.012, 0.012):
            ax.plot([-0.06, 0.06], [ym + dy - 0.012, ym + dy + 0.012], transform=ax.get_yaxis_transform(),
                    color='black', lw=1, clip_on=False)
        ax.plot([0, 0], [ym - 0.012, ym + 0.012], transform=ax.get_yaxis_transform(), color='white',
                lw=2.5, clip_on=False, zorder=5)
    ax.set_xlim(-1.75, 5.75); ax.set_ylim(db[0], top + 0.1)
    ax.set_xticks([]); ax.set_ylabel('orbital energy / $E_h$', fontsize=13)
    ax.tick_params(labelsize=12)
    for s in ('top', 'right', 'bottom'):
        ax.spines[s].set_visible(False)
    f.tight_layout()
    save(f, 'water_mo_diagram')


@fig('correlation_ladder')
def correlation_ladder():
    d = load('water.json')
    sv = {r['basis']: r for r in d['survey']}
    lev = [('HF/cc-pVDZ', sv['cc-pvdz']['E_hf'], 'bottom'),
           ('HF/cc-pV5Z ≈ HF limit', sv['cc-pv5z']['E_hf'], 'top'), ('exact (non-relativistic)', -76.438, 'center')]
    f, ax = plt.subplots(figsize=(4.4, 3.6))
    for i, (lab, e, va) in enumerate(lev):
        col = 'black' if i == 2 else NAVY
        ax.plot([0, 1], [e, e], color=col, lw=3)
        off = {'bottom': 0.006, 'top': -0.006, 'center': 0}[va]
        ax.text(1.06, e + off, f'{lab}: {e:.3f} $E_h$'.replace('-', '−'), va=va, fontsize=10.5)
    hf, ex = lev[1][1], lev[2][1]
    ax.annotate('', xy=(0.5, ex), xytext=(0.5, hf), arrowprops=dict(arrowstyle='<->', color=RED, lw=1.8))
    ax.text(0.53, (hf + ex) / 2, f'$E_{{\\rm corr}}$ ≈ {ex - hf:.2f} $E_h$\n≈ {(ex - hf) * HK:.0f} kJ/mol'.replace('-', '−'),
            color=RED, fontsize=11, va='center')
    ax.set_xlim(-0.05, 2.6); ax.set_ylim(-76.47, -75.98)
    ax.set_ylabel('total energy of H$_2$O / $E_h$'); ax.set_xticks([])
    ax.spines['bottom'].set_visible(False)
    save(f, 'correlation_ladder')


# =============================================================== Lecture 3
def sto(r, z=1.0):
    return (z ** 3 / np.pi) ** 0.5 * np.exp(-z * r)


def gto_s(r, a):
    return (2 * a / np.pi) ** 0.75 * np.exp(-a * r * r)


STO3G_A = np.array([2.227660584, 0.405771156, 0.109818036])   # zeta = 1
STO3G_D = np.array([0.154328967, 0.535328142, 0.444634542])


def sto3g(r, z=1.0):
    a = STO3G_A * z * z
    return sum(d * gto_s(r, ai) for d, ai in zip(STO3G_D, a))


@fig('sto_vs_gto')
def sto_vs_gto():
    r = np.linspace(0, 5, 800)
    a1 = 0.2829421   # best single Gaussian fit to STO (zeta=1)
    f, axs = plt.subplots(1, 2, figsize=(8.8, 3.3))
    ax = axs[0]
    ax.plot(r, sto(r), color='black', label=r'Slater 1s: $e^{-\zeta r}$')
    ax.plot(r, gto_s(r, a1), color=RED, ls='--', label=r'one Gaussian: $e^{-\alpha r^2}$')
    ax.plot(r, sto3g(r), color=NAVY, ls='-.', label='STO-3G (3 Gaussians)')
    ax.set_xlabel('$r$ / bohr'); ax.set_ylabel(r'$\phi(r)$'); ax.set_xlim(0, 4.5)
    ax.legend(fontsize=10.5)
    ax.set_title('H 1s orbital ($\\zeta$ = 1)')
    ax = axs[1]
    rr = np.linspace(0, 0.6, 300)
    ax.plot(rr, sto(rr), color='black'); ax.plot(rr, gto_s(rr, a1), color=RED, ls='--')
    ax.plot(rr, sto3g(rr), color=NAVY, ls='-.')
    ax.set_xlabel('$r$ / bohr'); ax.set_title('near the nucleus')
    ax.annotate('Slater: cusp\n(finite slope)', xy=(0.02, 0.555), xytext=(0.2, 0.5), fontsize=10.5,
                arrowprops=dict(arrowstyle='->'))
    ax.annotate('Gaussians: zero slope', xy=(0.03, 0.416), xytext=(0.2, 0.36), fontsize=10.5,
                color=RED, arrowprops=dict(arrowstyle='->', color=RED))
    f.tight_layout()
    save(f, 'sto_vs_gto')


@fig('contraction')
def contraction():
    r = np.linspace(0, 4, 600)
    z = 1.24
    a = STO3G_A * z * z
    f, ax = plt.subplots(figsize=(4.6, 3.5))
    for d, ai, c in zip(STO3G_D, a, [ORANGE, TEAL, PURPLE]):
        ax.plot(r, d * gto_s(r, ai), color=c, ls='--', lw=1.6, label=f'{d:.3f} × g(α = {ai:.3f})')
    ax.plot(r, sto3g(r, z), color=NAVY, label='contracted STO-3G function')
    ax.plot(r, sto(r, z), color='black', ls=':', label=r'Slater, $\zeta$ = 1.24')
    ax.set_xlim(0, 3.5); ax.set_xlabel('$r$ / bohr'); ax.set_ylabel(r'$\phi(r)$')
    ax.legend(fontsize=9.5)
    ax.set_title('H 1s in STO-3G', fontsize=12)
    save(f, 'contraction')


@fig('split_valence')
def split_valence():
    r = np.linspace(0, 6, 600)
    tight, diffuse = gto_s(r, 1.2), gto_s(r, 0.18)
    f, ax = plt.subplots(figsize=(4.6, 3.4))
    for c1, col, lab in [(0.9, NAVY, 'mostly inner: contracted orbital'),
                         (0.5, TEAL, 'balanced'),
                         (0.1, RED, 'mostly outer: expanded orbital')]:
        phi = c1 * tight + (1 - c1) * diffuse
        phi /= np.sqrt(np.trapezoid(4 * np.pi * r ** 2 * phi ** 2, r))
        ax.plot(r, 4 * np.pi * r ** 2 * phi ** 2, color=col, label=lab)
    ax.set_xlabel('$r$ / bohr'); ax.set_ylabel(r'radial density $4\pi r^2\phi^2$')
    ax.legend(fontsize=10)
    ax.set_title(r'$\phi = c_1\,\chi_{\rm inner} + c_2\,\chi_{\rm outer}$: SCF picks $c_1, c_2$', fontsize=11.5)
    save(f, 'split_valence')


@fig('polarization')
def polarization():
    x = np.linspace(-5, 5, 400); X, Y = np.meshgrid(x, x)
    rr = np.sqrt(X ** 2 + Y ** 2)
    s = np.exp(-rr); p = X * np.exp(-0.8 * rr)
    f, axs = plt.subplots(1, 3, figsize=(8.8, 2.9))
    for ax, F, t in [(axs[0], s, 's function'), (axs[1], p, 'p function (polarization)'),
                     (axs[2], s + 0.45 * p, 's + p mixture: density shifted\ntoward a bonding partner →')]:
        m = np.abs(F).max()
        lv = m * np.array([0.2, 0.35, 0.55, 0.8])
        ax.contour(X, Y, F, levels=lv, colors=NAVY, linewidths=1.3)
        ax.contour(X, Y, F, levels=-lv[::-1], colors=RED, linewidths=1.3, linestyles='solid')
        ax.contourf(X, Y, F, levels=[lv[0], 1e3], colors=[NAVY], alpha=0.12)
        ax.contourf(X, Y, F, levels=[-1e3, -lv[0]], colors=[RED], alpha=0.12)
        ax.plot(0, 0, 'ko', ms=4); ax.set_aspect('equal'); ax.axis('off'); ax.set_title(t, fontsize=11)
        ax.set_xlim(-4.6, 4.6); ax.set_ylim(-4.0, 4.0)
    save(f, 'polarization')


@fig('diffuse')
def diffuse():
    r = np.linspace(0, 12, 800)
    f, ax = plt.subplots(figsize=(4.5, 3.3))
    for a, col, lab in [(0.8, NAVY, 'valence s, α = 0.8'), (0.25, TEAL, 'valence s, α = 0.25'),
                        (0.03, RED, 'diffuse s, α = 0.03')]:
        g = gto_s(r, a)
        ax.plot(r, 4 * np.pi * r ** 2 * g ** 2, color=col, label=lab)
    ax.set_xlabel('$r$ / bohr'); ax.set_ylabel(r'radial density $4\pi r^2 g^2$')
    ax.set_title('small exponent = long tail', fontsize=12)
    ax.legend(fontsize=10.5)
    save(f, 'diffuse')


@fig('water_basis_energy')
def water_basis_energy():
    d = load('water.json')
    sv = {r['basis']: r for r in d['survey']}
    f, axs = plt.subplots(1, 2, figsize=(8.8, 3.4))
    fam = [('cc-pV$X$Z', ['cc-pvdz', 'cc-pvtz', 'cc-pvqz', 'cc-pv5z'], NAVY, 'o-'),
           ('def2', ['def2-svp', 'def2-tzvp', 'def2-qzvp'], TEAL, 's-'),
           ('Pople', ['sto-3g', '6-31g*', '6-311g**'], ORANGE, '^-')]
    for lab, bs, col, mk in fam:
        n = [sv[b]['nbasis'] for b in bs]
        axs[0].plot(n, [sv[b]['E_hf'] for b in bs], mk, color=col, label=lab, ms=6)
        axs[1].plot(n, [sv[b]['E_mp2corr'] * 1000 for b in bs], mk, color=col, label=lab, ms=6)
    for b in ['cc-pvdz', 'cc-pvtz', 'cc-pvqz', 'cc-pv5z']:
        axs[0].annotate(bname(b), (sv[b]['nbasis'], sv[b]['E_hf']),
                        textcoords='offset points', xytext=(4, 6), fontsize=9.5, color=NAVY)
    axs[0].set_ylim(-76.08, -75.98)
    axs[0].set_xlabel('number of basis functions $K$'); axs[0].set_ylabel(r'$E_{\rm HF}$ / $E_h$')
    axs[0].set_title('HF energy: converges quickly')
    axs[1].set_xlabel('number of basis functions $K$'); axs[1].set_ylabel(r'$E^{(2)}_{\rm corr}$ / m$E_h$')
    axs[1].set_title('MP2 correlation energy: converges slowly')
    axs[0].legend(loc='upper right'); axs[1].legend(loc='upper right')
    axs[0].text(0.03, 0.03, 'STO-3G: −74.96 (off scale)', transform=axs[0].transAxes, fontsize=9.5,
                color=ORANGE)
    f.tight_layout()
    save(f, 'water_basis_energy')


@fig('eri_scaling')
def eri_scaling():
    d = load('water.json')
    sv = [r for r in d['survey'] if r['basis'] in ('sto-3g', 'cc-pvdz', 'cc-pvtz', 'cc-pvqz', 'cc-pv5z')]
    sv.sort(key=lambda r: r['nbasis'])
    f, ax = plt.subplots(figsize=(4.5, 3.4))
    K = np.array([r['nbasis'] for r in sv]); n = K ** 4 / 8
    ax.loglog(K, n, 'o-', color=NAVY)
    for r, kk, nn in zip(sv, K, n):
        lab = bname(r['basis'])
        ax.annotate(f'{lab}\n{kk} fns', (kk, nn), textcoords='offset points', xytext=(-6, 8),
                    fontsize=9, ha='right')
    ax.set_xlabel('number of basis functions $K$')
    ax.set_ylabel(r'two-electron integrals ≈ $K^4/8$')
    ax.set_title(r'H$_2$O', fontsize=12)
    ax.set_xlim(4, 400); ax.set_ylim(100, 3e9)
    save(f, 'eri_scaling')


@fig('hydrogenation_basis')
def hydrogenation_basis():
    d = load('reaction.json')['hydrogenation']
    bases = ['cc-pvdz', 'cc-pvtz', 'cc-pvqz']
    f, ax = plt.subplots(figsize=(4.7, 3.6))
    for m, col, mk in [('HF', GREY, 'o'), ('PBE', ORANGE, 'v'), ('PBE0', TEAL, 's'),
                       ('MP2', RED, '^'), ('CCSD(T)', NAVY, 'D')]:
        y = [(d['C2H6'][b][m] - d['C2H4'][b][m] - d['H2'][b][m]) * HK if m in d['C2H6'][b] else np.nan
             for b in bases]
        ax.plot([2, 3, 4], y, mk + '-', color=col, label=m, ms=6)
        if m == 'CCSD(T)' and np.isnan(y[2]):
            mp2 = [(d['C2H6'][b]['MP2'] - d['C2H4'][b]['MP2'] - d['H2'][b]['MP2']) * HK for b in bases]
            est = y[1] + mp2[2] - mp2[1]
            ax.plot([3, 4], [y[1], est], ':', color=col)
            ax.plot(4, est, mk, mfc='white', color=col, ms=7)
    ax.set_xticks([2, 3, 4]); ax.set_xticklabels(['cc-pVDZ', 'cc-pVTZ', 'cc-pVQZ'])
    ax.set_ylabel(r'$\Delta E_{\rm el}$ / kJ mol$^{-1}$')
    ax.set_title(r'C$_2$H$_4$ + H$_2$ → C$_2$H$_6$', fontsize=12)
    ax.legend(ncol=2, fontsize=10, loc='lower right')
    save(f, 'hydrogenation_basis')


# =============================================================== Lecture 4
@fig('excitations')
def excitations():
    f, axs = plt.subplots(1, 4, figsize=(8.8, 3.0))
    occs = {'reference $\\Phi_0$': ([1, 1, 1], [0, 0]), 'single $\\Phi_i^a$': ([1, 1, 0.5], [0.5, 0]),
            'double $\\Phi_{ij}^{ab}$': ([1, 1, 0], [1, 0]), 'double $\\Phi_{ij}^{ab}$ (other)': ([1, 0.5, 0.5], [0.5, 0.5])}
    lev_occ = [0.5, 1.2, 1.9]; lev_vir = [3.0, 3.7]
    for ax, (t, (o, v)) in zip(axs, occs.items()):
        for y, n in zip(lev_occ + lev_vir, o + v):
            ax.plot([0.2, 1.0], [y, y], color='black', lw=2)
            if n >= 1:
                ax.annotate('', xy=(0.48, y + 0.3), xytext=(0.48, y - 0.05), arrowprops=dict(arrowstyle='-|>', color=NAVY, lw=1.6))
                ax.annotate('', xy=(0.72, y - 0.05), xytext=(0.72, y + 0.3), arrowprops=dict(arrowstyle='-|>', color=NAVY, lw=1.6))
            elif n == 0.5:
                ax.annotate('', xy=(0.6, y + 0.3), xytext=(0.6, y - 0.05), arrowprops=dict(arrowstyle='-|>', color=RED, lw=1.6))
        ax.axhline(2.45, color=GREY, ls=':', lw=1)
        ax.set_title(t, fontsize=11); ax.set_xlim(0, 1.2); ax.set_ylim(0.2, 4.2); ax.axis('off')
    axs[0].text(1.05, 1.2, 'occupied\n$i, j$', fontsize=10, va='center')
    axs[0].text(1.05, 3.35, 'virtual\n$a, b$', fontsize=10, va='center')
    save(f, 'excitations')


@fig('ar2_hf_post')
def ar2_hf_post():
    d = load('dispersion.json')['ar2']
    R = np.array(d['R'])
    f, ax = plt.subplots(figsize=(4.6, 3.5))
    for m, col, ls in [('HF', GREY, '-'), ('MP2', RED, '--'), ('CCSD(T)', NAVY, '-')]:
        ax.plot(R, d[m], color=col, ls=ls, label=m)
    ax.axhline(0, color='black', lw=0.7)
    ax.plot(3.76, -1.19, '*', color='black', ms=12, label='experiment')
    ax.set_xlim(3.2, 6.5); ax.set_ylim(-1.6, 1.5)
    ax.set_xlabel('Ar–Ar distance / Å'); ax.set_ylabel(r'$\Delta E_{\rm int}$ / kJ mol$^{-1}$')
    ax.set_title(r'Ar$_2$, aug-cc-pVTZ, counterpoise corrected', fontsize=11.5)
    ax.legend(loc='upper right')
    save(f, 'ar2_hf_post')


@fig('scaling')
def scaling():
    n = np.linspace(1, 8, 100)
    f, ax = plt.subplots(figsize=(4.6, 3.5))
    for p, lab, col in [(3, 'DFT (GGA, RI): $N^3$', ORANGE), (4, 'HF, hybrid DFT: $N^4$', TEAL),
                        (5, 'MP2: $N^5$', RED), (6, 'CCSD: $N^6$', PURPLE), (7, 'CCSD(T): $N^7$', NAVY)]:
        ax.semilogy(n, n ** p, color=col, label=lab)
    ax.set_xlabel('relative system size'); ax.set_ylabel('relative cost')
    ax.legend(fontsize=10, loc='upper left')
    ax.set_xlim(1, 8)
    save(f, 'scaling')


@fig('mp2_cbs')
def mp2_cbs():
    d = load('water.json')
    sv = {r['basis']: r for r in d['survey']}
    X = np.array([2, 3, 4, 5]); bs = ['cc-pvdz', 'cc-pvtz', 'cc-pvqz', 'cc-pv5z']
    Ec = np.array([sv[b]['E_mp2corr'] for b in bs]) * 1000
    cbs = (4 ** 3 * Ec[2] - 3 ** 3 * Ec[1]) / (4 ** 3 - 3 ** 3)
    cbs45 = (5 ** 3 * Ec[3] - 4 ** 3 * Ec[2]) / (5 ** 3 - 4 ** 3)
    f, ax = plt.subplots(figsize=(4.6, 3.5))
    ax.plot(X ** -3.0, Ec, 'o', color=NAVY, ms=7, label='MP2/cc-pV$X$Z')
    xx = np.linspace(0, 3 ** -3, 50)
    A = (Ec[1] - cbs) / 3 ** -3
    ax.plot(xx, cbs + A * xx, '--', color=RED, label='T/Q extrapolation')
    ax.plot(0, cbs, 's', color=RED, ms=8)
    for x, e, lab in zip(X, Ec, 'DTQ5'):
        ax.annotate(lab, (x ** -3.0, e), textcoords='offset points', xytext=(6, 3), fontsize=11)
    ax.annotate(f'CBS (TQ) ≈ {cbs:.1f} m$E_h$'.replace('-', '−'), (0, cbs), textcoords='offset points',
                xytext=(12, -5), fontsize=10.5, color=RED)
    ax.set_ylim(cbs - 14, None)
    ax.set_xlabel('$X^{-3}$'); ax.set_ylabel(r'$E^{(2)}_{\rm corr}$ / m$E_h$')
    ax.set_title(r'H$_2$O MP2 correlation energy', fontsize=12)
    ax.legend(loc='center right')
    save(f, 'mp2_cbs')


@fig('n2_dissociation')
def n2_dissociation():
    d = load('n2.json')
    R = np.array(d['R'])
    f, ax = plt.subplots(figsize=(4.8, 3.6))
    for k, lab, col, ls in [('RHF', 'RHF', GREY, '-'), ('UHF', 'UHF', GREY, '--'), ('MP2', 'MP2', RED, '-'),
                            ('CCSDT', 'CCSD(T)', ORANGE, '-'), ('PBE', 'PBE (restricted)', TEAL, '-'),
                            ('CASSCF', 'CASSCF(6,6)', NAVY, '-')]:
        y = np.array([np.nan if v is None else v for v in d[k]], float)
        ax.plot(R, y, color=col, ls=ls, label=lab, lw=2.4 if k == 'CASSCF' else 2)
    ax.axhline(0, color='black', lw=0.7)
    ax.axhline(-d['exptl_De_Eh'], color='black', lw=0.8, ls=':')
    ax.text(3.45, -d['exptl_De_Eh'] + 0.015, 'exptl. $-D_e$', ha='right', fontsize=10)
    ax.text(3.45, 0.015, '2 N atoms', ha='right', fontsize=10)
    ax.set_xlim(0.85, 3.5); ax.set_ylim(-0.6, 0.6)
    ax.set_xlabel('N–N distance / Å'); ax.set_ylabel(r'$E - 2E_{\rm N}$ / $E_h$')
    ax.set_title(r'N$_2$ dissociation, cc-pVDZ', fontsize=12)
    ax.legend(fontsize=9.5, loc='upper left', ncol=2)
    save(f, 'n2_dissociation')


@fig('method_ladder')
def method_ladder():
    f, ax = plt.subplots(figsize=(4.5, 3.6))
    rows = [('HF', '$N^4$', 'no correlation'), ('MP2', '$N^5$', '2nd-order doubles'),
            ('CCSD', '$N^6$', 'singles + doubles (iterative)'),
            ('CCSD(T)', '$N^7$', '+ perturbative triples\n"gold standard"'),
            ('Full CI', '$N!$', 'exact within the basis')]
    for i, (m, sc, desc) in enumerate(rows):
        y = i * 0.9
        col = [GREY, RED, PURPLE, NAVY, 'black'][i]
        ax.add_patch(FancyBboxPatch((0, y), 1.5, 0.7, boxstyle='round,pad=0,rounding_size=0.1', fc=col, ec='none'))
        ax.text(0.75, y + 0.35, m, color='white', ha='center', va='center', fontsize=12, weight='bold')
        ax.text(1.7, y + 0.35, sc, fontsize=12, va='center', color=col)
        ax.text(2.75, y + 0.35, desc, fontsize=10.5, va='center')
    ax.annotate('', xy=(-0.25, 4.3), xytext=(-0.25, 0.1), arrowprops=dict(arrowstyle='->', lw=2, color=RED))
    ax.text(-0.38, 2.2, 'accuracy and cost', rotation=90, va='center', ha='center', color=RED, fontsize=11)
    ax.set_xlim(-0.5, 5.6); ax.set_ylim(-0.1, 4.5); ax.axis('off')
    save(f, 'method_ladder')


# =============================================================== Lecture 5
@fig('jacobs_ladder')
def jacobs_ladder():
    f, ax = plt.subplots(figsize=(4.6, 3.8))
    rungs = [('LDA', r'$\rho$', 'SVWN'), ('GGA', r'$\rho, \nabla\rho$', 'PBE, BLYP'),
             ('meta-GGA', r'$\rho, \nabla\rho, \tau$', 'TPSS, SCAN, r²SCAN'),
             ('hybrid', '+ exact (HF) exchange', 'PBE0, B3LYP, ωB97X'),
             ('double hybrid', '+ MP2-like correlation', 'B2PLYP, DSD-PBEP86')]
    for i, (n, ing, ex) in enumerate(rungs):
        y = i * 0.85
        ax.plot([0.15, 1.35], [y, y], color=NAVY, lw=4, solid_capstyle='round')
        ax.text(1.55, y + 0.08, n, fontsize=12, weight='bold', color=NAVY, va='bottom')
        ax.text(1.55, y + 0.03, f'{ing};  e.g. {ex}', fontsize=9.5, va='top')
    ax.plot([0.15, 0.15], [-0.3, 3.9], color=NAVY, lw=4); ax.plot([1.35, 1.35], [-0.3, 3.9], color=NAVY, lw=4)
    ax.text(0.75, 4.15, '"chemical heaven"\n(exact)', ha='center', fontsize=10.5, color=RED)
    ax.text(0.75, -0.65, 'Hartree world', ha='center', fontsize=10.5, color=GREY)
    ax.set_xlim(0, 5.4); ax.set_ylim(-0.9, 4.75); ax.axis('off')
    save(f, 'jacobs_ladder')


@fig('h2p_delocalization')
def h2p_delocalization():
    d = load('h2plus.json')
    R = np.array(d['R_bohr'])
    f, ax = plt.subplots(figsize=(4.6, 3.5))
    ex = np.array(d['hf_aug-cc-pv5z']) - d['Hatom_hf_aug-cc-pv5z']
    ax.plot(R, ex * HK, color='black', label='exact (HF is exact for 1 e$^-$)')
    for xc, col, lab in [('pbe', RED, 'PBE (GGA)'), ('b3lyp', ORANGE, 'B3LYP (20% HF exch.)'),
                         ('pbe0', TEAL, 'PBE0 (25% HF exch.)')]:
        ax.plot(R, (np.array(d['dft_' + xc]) - d['Hatom_' + xc]) * HK, color=col, label=lab)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.set_xlim(1, 10); ax.set_ylim(-320, 250)
    ax.set_xlabel('$R$ / bohr'); ax.set_ylabel(r'$E - E($H$)$ / kJ mol$^{-1}$')
    ax.set_title(r'H$_2^+$ → H + H$^+$: one electron, no correlation', fontsize=11)
    ax.legend(fontsize=9.5, loc='upper right')
    save(f, 'h2p_delocalization')


@fig('ar2_dft')
def ar2_dft():
    d = load('dispersion.json')['ar2']
    R = np.array(d['R'])
    f, axs = plt.subplots(1, 2, figsize=(8.8, 3.4), sharey=True)
    for m, col, ls in [('CCSD(T)', NAVY, '-'), ('HF', GREY, '-'), ('PBE', RED, '--'),
                       ('PBE0', TEAL, '--'), ('B3LYP', ORANGE, '--')]:
        axs[0].plot(R, d[m], color=col, ls=ls, label=m)
    for m, col, ls in [('CCSD(T)', NAVY, '-'), ('PBE0-D3BJ', TEAL, '-'), ('B3LYP-D3BJ', ORANGE, '-'),
                       ('PBE0', TEAL, ':'), ('B3LYP', ORANGE, ':')]:
        axs[1].plot(R, d[m], color=col, ls=ls, label=m.replace('D3BJ', 'D3(BJ)'))
    for ax, t in zip(axs, ['uncorrected functionals', 'with D3(BJ) dispersion correction']):
        ax.axhline(0, color='black', lw=0.7)
        ax.plot(3.76, -1.19, '*', color='black', ms=12)
        ax.set_xlim(3.2, 6.5); ax.set_ylim(-1.6, 1.6); ax.set_title(t, fontsize=12)
        ax.set_xlabel('Ar–Ar distance / Å'); ax.legend(fontsize=9.5, loc='upper right')
    axs[0].set_ylabel(r'$\Delta E_{\rm int}$ / kJ mol$^{-1}$')
    axs[0].text(3.85, -1.3, 'experiment', fontsize=10)
    f.tight_layout()
    save(f, 'ar2_dft')


@fig('damping')
def damping():
    R = np.linspace(1.0, 8, 400)       # Angstrom
    C6 = 64.3 * HK * BOHR ** 6         # Ar C6 in kJ/mol A^6
    r0 = 3.0
    f, ax = plt.subplots(figsize=(4.5, 3.4))
    ax.plot(R, -C6 / R ** 6, color=RED, ls='--', label=r'$-C_6/R^6$ (undamped)')
    ax.plot(R, -C6 / (R ** 6 + r0 ** 6), color=NAVY, label=r'$-C_6/(R^6 + R_0^6)$ (BJ damping)')
    ax.set_ylim(-6, 0.3); ax.set_xlim(1, 8)
    ax.set_xlabel('$R$ / Å'); ax.set_ylabel(r'$E_{\rm disp}$ / kJ mol$^{-1}$')
    ax.set_title('Ar···Ar, $C_6$ = 64.3 a.u.', fontsize=12)
    ax.legend(fontsize=10, loc='lower right')
    save(f, 'damping')


# =============================================================== Lecture 6
@fig('water_pes2d')
def water_pes2d():
    d = load('pes.json')['water']
    r, a, E = np.array(d['r']), np.array(d['angle']), np.array(d['E'])
    E = (E - E.min()) * HK
    f, ax = plt.subplots(figsize=(4.6, 3.6))
    A, Rr = np.meshgrid(a, r)
    cs = ax.contourf(A, Rr, E, levels=np.arange(0, 301, 20), cmap='viridis_r')
    ax.contour(A, Rr, E, levels=np.arange(0, 301, 20), colors='white', linewidths=0.5)
    i, j = np.unravel_index(np.argmin(E), E.shape)
    ax.plot(a[j], r[i], 'r*', ms=14)
    ax.text(a[j] + 3, r[i] + 0.03, 'minimum', color=RED, fontsize=11, weight='bold')
    cb = f.colorbar(cs, ax=ax); cb.set_label('E / kJ mol$^{-1}$')
    ax.set_xlabel('H–O–H angle / °'); ax.set_ylabel('O–H distance / Å')
    ax.set_title(r'H$_2$O, PBE0/def2-SVP (both O–H equal)', fontsize=11)
    save(f, 'water_pes2d')


@fig('opt_paths')
def opt_paths():
    # model surface: narrow curved valley
    def E(p):
        x, y = p
        return 0.5 * (x - 1) ** 2 + 5 * (y - 0.3 * x ** 2) ** 2
    def g(p):
        x, y = p
        return np.array([(x - 1) - 6 * x * (y - 0.3 * x ** 2), 10 * (y - 0.3 * x ** 2)])
    p = np.array([-1.6, 1.6]); sd = [p.copy()]
    for _ in range(5000):
        p = p - 0.09 * g(p); sd.append(p.copy())
        if np.linalg.norm(g(p)) < 1e-5:
            break
    nsd = len(sd) - 1
    from scipy.optimize import minimize
    bf = [np.array([-1.6, 1.6])]
    minimize(E, bf[0], jac=g, method='BFGS', callback=lambda xk: bf.append(xk.copy()),
             options=dict(gtol=1e-6))
    x = np.linspace(-2, 2, 300); y = np.linspace(-1.4, 2.0, 300); X, Y = np.meshgrid(x, y)
    Z = E((X, Y))
    f, ax = plt.subplots(figsize=(4.6, 3.5))
    ax.contour(X, Y, Z, levels=np.geomspace(0.01, 12, 14), colors=GREY, linewidths=0.8)
    sd = np.array(sd); bf = np.array(bf)
    ax.plot(sd[:, 0], sd[:, 1], 'o-', ms=3, color=RED, lw=1.4, label=f'steepest descent ({nsd} steps)')
    ax.plot(bf[:, 0], bf[:, 1], 's-', ms=4, color=NAVY, lw=1.8, label=f'quasi-Newton BFGS ({len(bf) - 1} steps)')
    ax.plot(1, 0.3, '*', color='black', ms=13)
    ax.set_xlabel('coordinate 1'); ax.set_ylabel('coordinate 2')
    ax.legend(fontsize=9, loc='lower left'); ax.set_title('model PES with a curved valley', fontsize=11.5)
    save(f, 'opt_paths')


@fig('butane_torsion')
def butane_torsion():
    d = load('pes.json')['butane']
    phi = np.array([p['phi'] for p in d]); E = np.array([p['E'] for p in d])
    E = (E - E.min()) * HK
    s = np.argsort(phi); phi, E = phi[s], E[s]
    phi_full = np.concatenate([phi, 360 - phi[::-1][1:]]); E_full = np.concatenate([E, E[::-1][1:]])
    o = np.argsort(phi_full)
    f, ax = plt.subplots(figsize=(4.6, 3.4))
    ax.plot(phi_full[o], E_full[o], 'o-', color=NAVY, ms=4)
    ax.set_xlabel('C–C–C–C dihedral / °'); ax.set_ylabel(r'$\Delta E$ / kJ mol$^{-1}$')
    ax.set_xticks([0, 60, 120, 180, 240, 300, 360])
    ianti = np.argmin(np.abs(phi - 180)); ig = np.argmin(np.abs(phi - 60))
    ax.annotate('anti\n(global min.)', (180, E[ianti]), textcoords='offset points', xytext=(0, -30), ha='center', va='top',
                fontsize=10, arrowprops=dict(arrowstyle='->'))
    gm = phi[np.argmin(np.where((phi > 30) & (phi < 100), E, 1e9))]
    ax.annotate('gauche\n(local min.)', (gm, E[np.argmin(np.where((phi > 30) & (phi < 100), E, 1e9))]),
                textcoords='offset points', xytext=(0, -30), ha='center', va='top', fontsize=10,
                arrowprops=dict(arrowstyle='->'))
    ax.set_ylim(-9, None); ax.set_yticks(np.arange(0, E.max() + 1, 5)); ax.spines['left'].set_bounds(0, E.max())
    ax.set_title('n-butane, PBE0-D3(BJ)/def2-SVP relaxed scan', fontsize=11)
    save(f, 'butane_torsion')


@fig('harmonic')
def harmonic():
    d = load('h2plus.json')
    R = np.array(d['R_bohr']); E = np.array(d['hf_aug-cc-pv5z']) - d['Hatom_hf_aug-cc-pv5z']
    i = np.argmin(E)
    c = np.polyfit(R[i - 2:i + 3], E[i - 2:i + 3], 2)
    k = 2 * c[0]; Re = -c[1] / (2 * c[0]); Emin = np.polyval(c, Re)
    f, ax = plt.subplots(figsize=(4.5, 3.4))
    ax.plot(R, E * HK, color='black', label=r'H$_2^+$ PES')
    rr = np.linspace(1.0, 3.6, 200)
    ax.plot(rr, (Emin + 0.5 * k * (rr - Re) ** 2) * HK, '--', color=RED,
            label=r'harmonic: $E_e + \frac{1}{2}k(R-R_e)^2$')
    ax.set_xlim(0.9, 6); ax.set_ylim(-300, 100)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.set_xlabel('$R$ / bohr'); ax.set_ylabel('E / kJ mol$^{-1}$')
    ax.set_ylim(-300, 190)
    ax.legend(fontsize=10, loc='upper right')
    ax.text(3.0, -230, f'$k$ = {k:.3f} $E_h$/bohr$^2$', fontsize=11, color=RED)
    save(f, 'harmonic')


# =============================================================== Lecture 7
def leps(rab, rbc):
    # LEPS H + H2 (collinear), Sato parameters as in standard textbook examples
    De, b, re, S = 4.746, 1.942, 0.742, 0.18     # eV, 1/A, A
    def Q(r):
        m = De * (np.exp(-2 * b * (r - re)) - 2 * np.exp(-b * (r - re)))
        a = 0.5 * De * (np.exp(-2 * b * (r - re)) + 2 * np.exp(-b * (r - re)))
        return ((1 + S) * m + (1 - S) * a) / 2, ((1 + S) * m - (1 - S) * a) / 2
    rac = rab + rbc
    QA, JA = Q(rab); QB, JB = Q(rbc); QC, JC = Q(rac)
    return (QA + QB + QC - np.sqrt(0.5 * ((JA - JB) ** 2 + (JB - JC) ** 2 + (JC - JA) ** 2))) / (1 + S)


@fig('leps_pes')
def leps_pes():
    r = np.linspace(0.5, 3.0, 400); A, B = np.meshgrid(r, r)
    V = leps(A, B) * 96.485
    V -= V.min()
    f, ax = plt.subplots(figsize=(4.6, 3.8))
    ax.contourf(A, B, V, levels=np.arange(0, 480, 20), cmap='viridis_r')
    ax.contour(A, B, V, levels=np.arange(0, 480, 20), colors='white', linewidths=0.4)
    # saddle point on the symmetric line
    rs = np.linspace(0.7, 1.3, 2000); vs = leps(rs, rs)
    ts = rs[np.argmin(vs)]          # saddle = minimum along the symmetric line
    ax.plot(ts, ts, 'r*', ms=15)
    ax.text(ts + 0.08, ts + 0.08, 'transition state\n(saddle point)', color='black', fontsize=10.5, weight='bold')
    ax.text(2.2, 0.62, 'H + H$_2$', color='black', fontsize=11, weight='bold')
    ax.text(0.58, 2.6, 'H$_2$ + H', color='black', fontsize=11, weight='bold')
    ax.set_xlabel('$r_{AB}$ / Å'); ax.set_ylabel('$r_{BC}$ / Å'); ax.set_aspect('equal')
    ax.set_title('collinear H$_A$–H$_B$–H$_C$ (LEPS model)', fontsize=11)
    save(f, 'leps_pes')


@fig('eyring')
def eyring():
    kB, h, R, T = 1.380649e-23, 6.62607015e-34, 8.314462618e-3, 298.15
    G = np.linspace(40, 130, 300)
    k = kB * T / h * np.exp(-G / (R * T))
    f, ax = plt.subplots(figsize=(4.6, 3.5))
    ax.semilogy(G, k, color=NAVY)
    for t, lab in [(1, '1 s'), (3600, '1 h'), (86400 * 365, '1 year')]:
        kk = np.log(2) / t
        ax.axhline(kk, color=GREY, ls=':', lw=1)
        ax.text(41, kk * 2.0, f'$t_{{1/2}}$ = {lab}', ha='left', fontsize=10, color=GREY)
    ax.set_xlabel(r'$\Delta G^\ddagger$ / kJ mol$^{-1}$'); ax.set_ylabel('$k$ / s$^{-1}$ (298 K)')
    ax.annotate('', xy=(85.7, kB * T / h * np.exp(-85.7 / (R * T))), xytext=(80, kB * T / h * np.exp(-80 / (R * T))),
                arrowprops=dict(arrowstyle='->', color=RED, lw=2))
    ax.text(90, 3e-3, '+5.7 kJ/mol\n= 10× slower', color=RED, fontsize=10.5)
    save(f, 'eyring')


DA_C = '#444444'


def _da_geom(s):
    """[(symbol, xyz)] from a stored xyz block."""
    return [(l.split()[0], np.array(l.split()[1:], float)) for l in s.strip().splitlines()]


def _da_frame(at):
    """Orthonormal frame: x along C1->C4 of butadiene, z from butadiene towards ethene."""
    P = np.array([a[1] for a in at])
    x = P[3] - P[0]; x /= np.linalg.norm(x)
    z = 0.5 * (P[10] + P[11]) - 0.5 * (P[0] + P[3]); z -= (z @ x) * x; z /= np.linalg.norm(z)
    return x, np.cross(z, x), z, P.mean(0)


def _render_da(xyz, png, forming):
    """Ball-and-stick picture of a Diels-Alder geometry viewed side-on; forming bonds dashed."""
    import pyvista as pv
    at = _da_geom(xyz); P = np.array([a[1] for a in at]); sym = [a[0] for a in at]
    x, y, z, c = _da_frame(at)
    p = pv.Plotter(off_screen=True, window_size=(900, 760)); p.set_background('white')
    col = {'C': DA_C, 'H': '#EEEEEE'}; rad = {'C': 0.36, 'H': 0.22}
    for s_, q in zip(sym, P):
        p.add_mesh(pv.Sphere(radius=rad[s_], center=q, theta_resolution=36, phi_resolution=36),
                   color=col[s_], smooth_shading=True, specular=0.5)
    n = len(P)
    for i in range(n):
        for j in range(i + 1, n):
            d = np.linalg.norm(P[i] - P[j])
            if (sym[i] == 'C' and sym[j] == 'C' and d < 1.75) or ('H' in (sym[i], sym[j]) and d < 1.2
                                                                   and not (sym[i] == sym[j] == 'H')):
                p.add_mesh(pv.Tube(P[i], P[j], radius=0.09, n_sides=20), color='#777777', smooth_shading=True)
    for i, j in forming:                         # dashed forming bonds
        d = np.linalg.norm(P[i] - P[j])
        if d > 1.75:
            u = (P[j] - P[i]) / d
            for k in np.arange(0.12, 0.92, 0.12):
                a, b = P[i] + u * d * k, P[i] + u * d * (k + 0.06)
                p.add_mesh(pv.Tube(a, b, radius=0.07, n_sides=12), color=ORANGE)
    cen = P.mean(0)
    v = 0.35 * x - 1.0 * y + 0.38 * z; v /= np.linalg.norm(v)
    p.camera.position = tuple(cen + 22 * v); p.camera.focal_point = tuple(cen)
    p.camera.up = tuple(z); p.camera.view_angle = 24
    p.enable_anti_aliasing('ssaa'); p.screenshot(png); p.close()


@fig('da_path')
def da_path():
    import matplotlib.image as mpimg, tempfile
    d = load('da.json'); sc = {round(s['r'], 2): s for s in d['scan']}
    ts_xyz = d['geom']['TS']
    stages = [(sc[3.0]['xyz'], 'reactants', r'$r_{\mathrm{C\cdots C}}$ = 3.0 Å'),
              (ts_xyz, 'transition state', r'$r_{\mathrm{C\cdots C}}$ = %.2f Å' % d['ts_dist']['rA']),
              (sc[1.5]['xyz'], 'product', r'$r_{\mathrm{C-C}}$ = 1.5 Å')]
    tmp = tempfile.mkdtemp(); ims = []
    for k, (xyz, _, _) in enumerate(stages):
        png = os.path.join(tmp, f'{k}.png')
        _render_da(xyz, png, [(0, 10), (3, 11)]); ims.append(mpimg.imread(png)[..., :3])
    ink = np.any([(im < 0.97).any(-1) for im in ims], axis=0)
    r, c = np.where(ink); r0, r1, c0, c1 = max(r.min() - 8, 0), r.max() + 8, max(c.min() - 8, 0), c.max() + 8
    f, axs = plt.subplots(1, 3, figsize=(8.4, 2.9))
    for ax, im, (_, name, lab) in zip(axs, ims, stages):
        ax.imshow(im[r0:r1, c0:c1]); ax.axis('off'); ax.set_title(f'{name}\n{lab}', fontsize=12)
    for ax in axs[:2]:
        pass
    f.tight_layout(w_pad=0.3)
    save(f, 'da_path')


@fig('da_scan')
def da_scan():
    d = load('da.json'); E = d['sp']['pbe0-d3/def2-tzvp']
    ref = E['butadiene'] + E['ethene']
    sc = d['scan']
    if 'scan_tzvp' in d:
        rr = np.array([s['r'] for s in sc]); ee = np.array([(d['scan_tzvp'][str(s['r'])] - ref) * HK for s in sc])
        lab = 'PBE0-D3(BJ)/def2-TZVP // def2-SVP'
    else:
        rr = np.array([s['r'] for s in sc]); ee = np.array([(s['E'] - (d['thermo']['butadiene']['E'] + d['thermo']['ethene']['E'])) * HK for s in sc])
        lab = 'PBE0-D3(BJ)/def2-SVP'
    f, ax = plt.subplots(figsize=(4.6, 3.5))
    ax.plot(rr, ee, 'o-', color=NAVY, ms=4, lw=1.6)
    imax = int(np.argmax(ee))
    ax.plot(rr[imax], ee[imax], '*', color=RED, ms=14, zorder=5)
    ax.annotate(f'maximum: r = {rr[imax]:.1f} Å\n→ initial TS guess', (rr[imax], ee[imax]), xytext=(1.88, ee[imax] - 8),
                fontsize=10, color=RED, va='top', arrowprops=dict(arrowstyle='-', color=RED, lw=0.8))
    ax.axhline(0, color=GREY, lw=0.8, ls=':')
    ax.text(3.0, -4, 'separated reactants', fontsize=9, color=GREY, ha='left', va='top')
    ax.set_xlim(3.08, 1.45)
    ax.set_xlabel(r'$r$(C$\cdots$C), both forming bonds / Å'); ax.set_ylabel(r'$\Delta E$ / kJ mol$^{-1}$')
    ax.set_title('relaxed scan, butadiene + ethene', fontsize=11.5)
    ax.text(0.02, 0.03, lab, transform=ax.transAxes, fontsize=8.5, color=GREY)
    save(f, 'da_scan')


@fig('da_methods')
def da_methods():
    d = load('da.json')['sp']
    rows = [('HF', 'hf/def2-tzvp', GREY), ('MP2', 'mp2/def2-tzvp', GREY), ('PBE', 'pbe/def2-tzvp', NAVY),
            ('PBE-D3(BJ)', 'pbe-d3/def2-tzvp', NAVY), ('PBE0', 'pbe0/def2-tzvp', NAVY),
            ('PBE0-D3(BJ)', 'pbe0-d3/def2-tzvp', NAVY), ('B3LYP', 'b3lyp/def2-tzvp', NAVY),
            ('B3LYP-D3(BJ)', 'b3lyp-d3/def2-tzvp', NAVY),
            ('ωB97M-V', 'wb97m-v/def2-tzvp', NAVY),
            ('CCSD(T)', 'ccsd(t)/def2-tzvp', TEAL)]
    rows = [r for r in rows if r[1] in d]
    bar = {n: (d[k]['TS'] - d[k]['butadiene'] - d[k]['ethene']) * HK for n, k, _ in rows}
    rxn = {n: (d[k]['cyclohexene'] - d[k]['butadiene'] - d[k]['ethene']) * HK for n, k, _ in rows}
    f, axs = plt.subplots(1, 2, figsize=(8.4, 3.5), sharey=True)
    y = np.arange(len(rows))[::-1]
    for ax, vals, ttl in ((axs[0], bar, r'barrier $\Delta E^\ddagger$ / kJ mol$^{-1}$'),
                          (axs[1], rxn, r'reaction energy $\Delta E$ / kJ mol$^{-1}$')):
        v = np.array([vals[n] for n, _, _ in rows])
        ax.barh(y, v, color=[c for _, _, c in rows], height=0.65)
        ref = vals['CCSD(T)']; ax.axvline(ref, color=TEAL, ls='--', lw=1.2)
        for yi, vi in zip(y, v):
            ax.text(vi + (4 if vi >= 0 else -4), yi, f'{vi:.0f}'.replace('-', '−'), va='center',
                    ha='left' if vi >= 0 else 'right', fontsize=9.5)
        ax.set_xlabel(ttl); ax.axvline(0, color='black', lw=0.8)
        for s in ('top', 'right'):
            ax.spines[s].set_visible(False)
    axs[0].set_yticks(y); axs[0].set_yticklabels([n for n, _, _ in rows], fontsize=11)
    axs[0].set_xlim(0, 235); axs[1].set_xlim(-262, 20)
    f.suptitle('Diels–Alder, butadiene + ethene, def2-TZVP at PBE0-D3(BJ)/def2-SVP geometries   (dashed: CCSD(T))',
               fontsize=10, color=GREY, y=0.995)
    f.tight_layout(rect=(0, 0, 1, 0.96))
    save(f, 'da_methods')


@fig('da_barrier_terms')
def da_barrier_terms():
    d = load('da.json'); t = d['thermo']; E = d['sp']['ccsd(t)/def2-tzvp']
    dE = (E['TS'] - E['butadiene'] - E['ethene']) * HK
    f_ = lambda k: (t['TS'][k] - t['butadiene'][k] - t['ethene'][k]) * HK
    dz = f_('ZPE'); thermal = f_('H') - f_('E') - dz         # thermal energy + pV beyond ZPE
    tds = f_('G') - f_('H')                                  # = -T dS
    c1m = 8.314462618e-3 * 298.15 * np.log(24.465)           # 1 atm -> 1 M for A + B -> TS
    steps = [('$\\Delta E^\\ddagger$\nCCSD(T)', dE, TEAL), ('ZPE', dz, NAVY), ('thermal', thermal, NAVY),
             ('$-T\\Delta S^\\ddagger$', tds, RED), ('1 atm\n→ 1 M', c1m, GREY)]
    f, ax = plt.subplots(figsize=(5.2, 3.6)); run = 0; tops = []
    for i, (lab, v, c) in enumerate(steps):
        ax.bar(i, v, bottom=0 if i == 0 else run, color=c, width=0.62)
        top = max(run, run + v) if i else v
        ax.text(i, top + 4, (f'{v:+.0f}' if i else f'{v:.0f}').replace('-', '−'), ha='center', fontsize=10.5)
        run = v if i == 0 else run + v; tops.append(top)
    ax.bar(len(steps), run, color='#444444', width=0.62)
    ax.text(len(steps), run + 4, f'{run:.0f}', ha='center', fontsize=11, weight='bold')
    ax.set_xticks(range(len(steps) + 1))
    ax.set_xticklabels([s[0] for s in steps] + ['$\\Delta G^\\ddagger$\n(1 M)'], fontsize=10)
    ax.set_ylabel('kJ mol$^{-1}$'); ax.set_ylim(0, max(tops + [run]) + 22)
    for s_ in ('top', 'right'):
        ax.spines[s_].set_visible(False)
    ax.set_title('from electronic barrier to free-energy barrier', fontsize=11, pad=8)
    save(f, 'da_barrier_terms')


def _pi_panel(name, title, out, labels):
    """Orbital contours in a plane above the molecule. Phases: navy / orange; O atoms red."""
    d = load('orbitals.npz')
    X, Y, F, at, Z = d[name + '_X'], d[name + '_Y'], d[name + '_orb'], d[name + '_atoms'], d[name + '_Z']
    f, ax = plt.subplots(figsize=(4.6, 3.6))
    m = np.abs(F).max(); lv = m * np.array([0.12, 0.3, 0.55, 0.8])
    ax.contourf(X, Y, F, levels=[lv[0], 1e3], colors=[NAVY], alpha=0.22)
    ax.contourf(X, Y, F, levels=[-1e3, -lv[0]], colors=[ORANGE], alpha=0.25)
    ax.contour(X, Y, F, levels=lv, colors=NAVY, linewidths=0.9)
    ax.contour(X, Y, F, levels=-lv[::-1], colors=ORANGE, linewidths=0.9, linestyles='solid')
    bonds = _bonds(at, Z)
    for i, j in bonds:
        ax.plot([at[i, 0], at[j, 0]], [at[i, 1], at[j, 1]], color='black', lw=1.5, zorder=3)
    cols = {1: '#BBBBBB', 6: '#333333', 8: RED}
    for (x, y, _), z in zip(at, Z):
        ax.add_patch(Circle((x, y), 0.17 if z > 1 else 0.11, color=cols.get(int(z), GREY), zorder=4))
    for k, (lab, dx, dy) in labels(at, Z, bonds).items():
        ax.text(at[k, 0] + dx, at[k, 1] + dy, lab, fontsize=11, weight='bold', color='black', zorder=5,
                ha='center', va='center',
                bbox=dict(boxstyle='round,pad=0.12', fc='white', ec='none', alpha=0.8))
    ax.set_aspect('equal'); ax.axis('off'); ax.set_title(title, fontsize=11.5)
    save(f, out)


def _nbrs(k, bonds):
    return [j if i == k else i for i, j in bonds if k in (i, j)]


def _push(at, k, bonds, dist=0.45):
    """Offset that pushes a label away from the bonded neighbours of atom k."""
    v = sum(at[k, :2] - at[j, :2] for j in _nbrs(k, bonds))
    v = v / (np.linalg.norm(v) + 1e-9) * dist
    return v[0], v[1]


def _acrolein_labels(at, Z, bonds):
    heavy = [i for i in range(len(Z)) if Z[i] > 1]
    O = [i for i in heavy if Z[i] == 8][0]
    C1 = _nbrs(O, bonds)[0]                         # carbonyl C
    C2 = [j for j in _nbrs(C1, bonds) if Z[j] == 6][0]
    C3 = [j for j in _nbrs(C2, bonds) if Z[j] == 6 and j != C1][0]
    out = {}
    for k, lab in [(O, 'O'), (C1, 'C1'), (C2, 'C2 (α)'), (C3, 'C3 (β)')]:
        dx, dy = _push(at, k, [b for b in bonds if Z[b[0]] > 1 and Z[b[1]] > 1], 0.55)
        out[k] = (lab, dx, dy)
    return out


def _anisole_labels(at, Z, bonds):
    O = [i for i in range(len(Z)) if Z[i] == 8][0]
    ipso = [j for j in _nbrs(O, bonds) if Z[j] == 6 and
            sum(Z[n] == 6 for n in _nbrs(j, bonds)) == 2][0]
    hb = [b for b in bonds if Z[b[0]] > 1 and Z[b[1]] > 1]
    dist = {ipso: 0}; front = [ipso]
    while front:
        nxt = []
        for k in front:
            for n in _nbrs(k, hb):
                if Z[n] == 6 and n not in dist and n != O:
                    dist[n] = dist[k] + 1; nxt.append(n)
        front = nxt
    names = {1: 'o', 2: 'm', 3: 'p'}
    out = {}
    for k, dd in dist.items():
        if dd in names and len([n for n in _nbrs(k, hb)]) >= 2:
            dx, dy = _push(at, k, hb, 0.55)
            out[k] = (names[dd], dx, dy)
    return out


@fig('acrolein_lumo')
def acrolein_lumo():
    _pi_panel('acrolein', 'acrolein LUMO (π*), 0.7 Å above the plane', 'acrolein_lumo', _acrolein_labels)


@fig('anisole_homo')
def anisole_homo():
    _pi_panel('anisole', 'anisole HOMO (π), 0.7 Å above the plane', 'anisole_homo', _anisole_labels)


@fig('acetone_esp')
def acetone_esp():
    d = load('orbitals.npz')
    X, Y, V, rho, at, Z = d['ac_X'], d['ac_Y'], d['ac_V'], d['ac_rho'], d['ac_atoms'], d['ac_Z']
    Vk = V * HK         # kJ/mol per unit charge
    f, ax = plt.subplots(figsize=(4.8, 3.6))
    Vm = np.ma.masked_where(rho > 0.002, Vk)
    cs = ax.contourf(X, Y, Vm, levels=np.linspace(-150, 150, 31), cmap='RdBu', extend='both')
    ax.contour(X, Y, rho, levels=[0.002], colors='black', linewidths=1.2)
    for (x, y, _), z in zip(at, Z):
        ax.add_patch(Circle((x, y), 0.15 if z > 1 else 0.09,
                            color={1: '#999999', 6: '#333333', 8: RED}[int(z)], zorder=4))
    cb = f.colorbar(cs, ax=ax, ticks=[-150, -75, 0, 75, 150]); cb.set_label('ESP / kJ mol$^{-1}$ e$^{-1}$')
    ax.set_aspect('equal'); ax.axis('off')
    ax.set_title('acetone ESP in the molecular plane', fontsize=11.5)
    save(f, 'acetone_esp')


@fig('bsse_schematic')
def bsse_schematic():
    f, axs = plt.subplots(1, 2, figsize=(8.6, 2.7))
    for ax, ghost, t in [(axs[0], False, 'monomer A in its own basis'),
                         (axs[1], True, 'monomer A in the dimer basis (B = ghost)')]:
        ax.add_patch(Circle((1, 1), 0.35, color=NAVY))
        ax.text(1, 1, 'A', color='white', ha='center', va='center', fontsize=14, weight='bold')
        for rr in (0.6, 0.85):
            ax.add_patch(Circle((1, 1), rr, fill=False, ec=NAVY, lw=1, ls='--'))
        if ghost:
            ax.add_patch(Circle((2.6, 1), 0.35, fill=False, ec=GREY, lw=1.5, ls=':'))
            ax.text(2.6, 1, 'B', color=GREY, ha='center', va='center', fontsize=14)
            for rr in (0.6, 0.85):
                ax.add_patch(Circle((2.6, 1), rr, fill=False, ec=RED, lw=1.2, ls='--'))
            ax.text(2.6, 0.0, 'basis functions only\n(no nucleus, no electrons)', ha='center', fontsize=10, color=RED)
        ax.set_xlim(0, 3.6); ax.set_ylim(-0.4, 2.1); ax.set_aspect('equal'); ax.axis('off')
        ax.set_title(t, fontsize=11.5)
    save(f, 'bsse_schematic')


@fig('water_dimer_bsse')
def water_dimer_bsse():
    d = load('dispersion.json')['water_dimer']
    rows = d['mp2']
    lab = [bname(r['basis']) for r in rows]
    x = np.arange(len(rows))
    f, ax = plt.subplots(figsize=(4.9, 3.5))
    ax.bar(x - 0.2, [r['raw'] for r in rows], 0.38, color=GREY, label='no correction')
    ax.bar(x + 0.2, [r['cp'] for r in rows], 0.38, color=NAVY, label='counterpoise corrected')
    ax.axhline(d['ccsdt_avtz_cp'], color=RED, ls='--', lw=1.5, label='CCSD(T)/aug-cc-pVTZ (CP)')
    ax.set_xticks(x); ax.set_xticklabels(lab, rotation=30, ha='right', fontsize=10)
    ax.set_ylabel(r'$\Delta E_{\rm int}$ / kJ mol$^{-1}$'); ax.set_ylim(-34, 12)
    ax.set_title(r'(H$_2$O)$_2$, MP2', fontsize=12)
    ax.legend(fontsize=10, loc='upper right', ncol=1)
    ax.axhline(0, color='black', lw=0.8)
    save(f, 'water_dimer_bsse')


if __name__ == '__main__':
    names = sys.argv[1:] or list(REG)
    for n in names:
        try:
            REG[n]()
            print('ok  ', n)
        except FileNotFoundError as e:
            print('skip', n, '(missing', os.path.basename(str(e)) + ')')
