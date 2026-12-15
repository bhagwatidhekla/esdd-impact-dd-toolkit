"""Charts for the ESDD and impact due diligence toolkit. Run: python charts.py"""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np
import esdd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'outputs')
GREEN, GOLD, BLUE, RUST, GREY, PALE = '#1f6f4a', '#e0a21b', '#5b8fb9', '#b5523b', '#8c8c8c', '#e6e6e6'
RATE_COL = {'High': RUST, 'Medium': GOLD, 'Low': BLUE}
PS_NAMES = {1: 'PS1 E&S management', 2: 'PS2 Labour', 3: 'PS3 Pollution', 4: 'PS4 Community',
            5: 'PS5 Land', 6: 'PS6 Biodiversity', 7: 'PS7 Indigenous Peoples', 8: 'PS8 Cultural heritage',
            9: 'Impact and 2X'}

plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 11, 'axes.titlesize': 13, 'axes.titleweight': 'bold',
    'axes.spines.top': False, 'axes.spines.right': False, 'axes.edgecolor': GREY, 'axes.grid': True,
    'grid.color': '#e6e6e6', 'axes.axisbelow': True, 'figure.dpi': 160, 'savefig.bbox': 'tight',
    'legend.frameon': False,
})


def fig_heatmap(f):
    """Severity by likelihood, with each finding placed in its cell."""
    t = f[f.triggered]
    fig, ax = plt.subplots(figsize=(8.5, 6.4))
    for s in range(1, 5):
        for l in range(1, 5):
            sc = s * l
            col = RUST if sc >= esdd.HIGH else GOLD if sc >= esdd.MEDIUM else '#cfe0ee'
            ax.add_patch(plt.Rectangle((l - 0.5, s - 0.5), 1, 1, color=col, alpha=0.35, lw=0))
            ax.text(l + 0.42, s - 0.42, str(sc), ha='right', va='bottom', fontsize=8, color='#555555')
            ids = t[(t.severity == s) & (t.likelihood == l)]
            lines = [(r.finding_id + (' *' if r.red_flag else '')) for r in ids.itertuples()]
            for k in range(0, len(lines), 3):
                ax.text(l, s + 0.28 - 0.2 * (k // 3), '  '.join(lines[k:k + 3]), ha='center', va='center', fontsize=9.5,
                        fontweight='bold')
    ax.set_xlim(0.5, 4.5); ax.set_ylim(0.5, 4.5)
    ax.set_xticks(range(1, 5), ['1 Unlikely', '2 Possible', '3 Likely', '4 Happening now'])
    ax.set_yticks(range(1, 5), ['1 Minor', '2 Moderate', '3 Major', '4 Severe'])
    ax.grid(False)
    ax.set_xlabel('Likelihood'); ax.set_ylabel('Severity')
    ax.set_title('Risk heat map: 19 findings, Sukriti Fibre Products (fictional)')
    ax.legend(handles=[Patch(color=RUST, alpha=0.5), Patch(color=GOLD, alpha=0.5), Patch(color='#cfe0ee')],
              labels=['High (score 9 or more)', 'Medium (4 to 8)', 'Low'], loc='upper left', bbox_to_anchor=(1, 1), fontsize=9)
    fig.text(0.01, -0.02, '* red flag: must be fixed before money is disbursed. Score = severity x likelihood (assumption A1).',
             fontsize=8.5, color='#555555')
    return fig


def fig_by_ps(f):
    t = f[f.triggered]
    g = t.groupby(['scope_id', 'rating']).size().unstack(fill_value=0).reindex(range(1, 10), fill_value=0)
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    labels = [PS_NAMES[i] for i in g.index][::-1]
    left = np.zeros(len(g))
    for rt in ['High', 'Medium']:
        v = g.get(rt, 0)
        v = (v.values if hasattr(v, 'values') else np.zeros(len(g)))[::-1]
        ax.barh(labels, v, left=left, color=RATE_COL[rt], label=rt)
        left += v
    for y, v in enumerate(left):
        ax.text(v + 0.1, y, str(int(v)) if v else 'not triggered', va='center', fontsize=9.5,
                color='#222222' if v else '#777777')
    ax.set_xlim(0, max(left) + 1.6)
    ax.set_xlabel('Findings')
    ax.set_title('Findings by IFC Performance Standard')
    ax.grid(axis='y', visible=False)
    ax.legend(loc='lower right')
    fig.text(0.01, -0.03, 'PS5 to PS8 screened out: existing site on industrial land, no resettlement, no sensitive habitat, '
             'no Indigenous Peoples or heritage found.', fontsize=8.5, color='#555555')
    return fig


def fig_effluent(d):
    e = d['effluent_monitoring']; lim = d['consent_limits'].set_index('parameter')['limit']
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharex=True)
    for ax, col, name in [(axes[0], 'cod_mg_l', 'COD'), (axes[1], 'bod_mg_l', 'BOD')]:
        L = lim[col]
        cols = [RUST if v > L else GREEN for v in e[col]]
        ax.bar(e.month, e[col], color=cols)
        ax.axhline(L, color='#222222', lw=1.2, ls='--')
        ax.text(len(e) - 0.5, L, f' limit {L:g}', va='bottom', ha='right', fontsize=9)
        ax.set_title(f'{name}, mg/l')
        ax.tick_params(axis='x', rotation=60, labelsize=8.5)
        ax.grid(axis='x', visible=False)
    fig.suptitle('Treated effluent against consent limits, FY2025-26', fontweight='bold', y=1.02)
    fig.text(0.01, -0.06, 'Red bars break the limit. COD and BOD each broke it in 4 months, in July to September and December.',
             fontsize=8.5, color='#555555')
    return fig


def fig_water(d):
    w = d['water_meter'].copy(); w['kl_day'] = w.withdrawal_kl / w.days
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    ax.bar(w.month, w.kl_day, color=[RUST if v > 150 else GREEN for v in w.kl_day])
    ax.axhline(150, color='#222222', lw=1.2, ls='--')
    ax.text(len(w) - 0.5, 151, 'NOC limit 150 kL a day', ha='right', va='bottom', fontsize=9)
    ax.set_ylabel('kL a day'); ax.tick_params(axis='x', rotation=45)
    ax.set_title('Groundwater withdrawal against the NOC, FY2025-26')
    ax.grid(axis='x', visible=False)
    return fig


def fig_twox(t):
    t = t[t.value.notna()].copy()
    t['value'] = t.value.astype(float); t['threshold'] = t.threshold.astype(float)
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    y = np.arange(len(t))[::-1]
    ax.barh(y, t.value * 100, color=[GREEN if m else GREY for m in t.met], height=0.55)
    for yy, r in zip(y, t.itertuples()):
        ax.plot([r.threshold * 100] * 2, [yy - 0.38, yy + 0.38], color='#222222', lw=2)
        ax.text(max(r.value, r.threshold) * 100 + 1.5, yy, f'{r.value * 100:.1f}%  {"met" if r.met else "not met"}',
                va='center', fontsize=9.5)
    ax.set_yticks(y, [f'{r.criterion} {r.name.split(":")[1].strip()}' for r in t.itertuples()], fontsize=9)
    ax.set_xlim(0, 80); ax.set_xlabel('% (black line = 2X threshold)')
    ax.set_title('2X Criteria check: 1 of 5 criteria met, not aligned today')
    ax.grid(axis='y', visible=False)
    fig.text(0.01, -0.04, 'Criterion 3 passes on share but fails on quality. Basic 2X ESG and Governance also fail. '
             'Thresholds 2A, 2B and 3 use 30% (assumption A6).', fontsize=8.5, color='#555555')
    return fig


def fig_esap(e):
    order = ['Before disbursement', '3 months', '6 months', '12 months']
    g = e.groupby('deadline').agg(cost=('cost_lakh', 'sum'), n=('esap_id', 'count')).reindex(order).fillna(0)
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    ax.bar(order, g.cost, color=[RUST, GOLD, BLUE, GREEN])
    for x, r in enumerate(g.itertuples()):
        ax.text(x, r.cost + 2, f'Rs {r.cost:.2f} lakh\n{int(r.n)} actions', ha='center', fontsize=9.5)
    ax.set_ylim(0, g.cost.max() * 1.3); ax.set_ylabel('Rs lakh')
    ax.set_title(f'ESAP: 19 actions, Rs {e.cost_lakh.sum():.2f} lakh, by deadline')
    ax.grid(axis='x', visible=False)
    fig.text(0.01, -0.03, 'Costs are planning estimates (assumption A7). Wage arrears are calculated from the roster.',
             fontsize=8.5, color='#555555')
    return fig


def make_all(R=None):
    R = R or esdd.run(write=False)
    os.makedirs(OUT, exist_ok=True)
    figs = [('fig1_heatmap', fig_heatmap(R['findings'])), ('fig2_by_ps', fig_by_ps(R['findings'])),
            ('fig3_effluent', fig_effluent(R['d'])), ('fig4_water', fig_water(R['d'])),
            ('fig5_twox', fig_twox(R['twox'])), ('fig6_esap', fig_esap(R['esap']))]
    paths = []
    for n, f in figs:
        p = os.path.join(OUT, f'{n}.png'); f.savefig(p); plt.close(f); paths.append(p)
    return paths


if __name__ == '__main__':
    for p in make_all():
        print(p)
