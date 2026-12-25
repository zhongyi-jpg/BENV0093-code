"""Local journal figure defaults. No network calls or global configuration changes."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
try:
    import scienceplots
except ImportError:
    scienceplots = None

# Okabe-Ito: pair colors with labels/line styles; do not rely on color alone.
PALETTE = ['#0072B2', '#D55E00', '#009E73', '#CC79A7', '#E69F00', '#56B4E9', '#000000']

def configure(*, external_latex=False):
    plt.style.use(['science', 'no-latex'] if scienceplots else 'default')
    plt.rcParams.update({
        'text.usetex': external_latex, 'font.family': 'serif', 'font.size': 9,
        'axes.labelsize': 9, 'legend.fontsize': 8, 'axes.spines.top': False,
        'axes.spines.right': False, 'pdf.fonttype': 42, 'ps.fonttype': 42,
        'svg.fonttype': 'none', 'savefig.dpi': 600,
        'axes.prop_cycle': matplotlib.cycler(color=PALETTE),
    })

def save_figure(fig, stem):
    stem = Path(stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    for ext in ('pdf', 'svg', 'png'):
        fig.savefig(stem.with_suffix('.' + ext), dpi=600, bbox_inches='tight')
    return {ext: str(stem.with_suffix('.' + ext)) for ext in ('pdf', 'svg', 'png')}

def example(out_dir):
    """Synthetic demonstration; intervals are illustrative, not measured data."""
    import numpy as np
    configure()
    x = np.linspace(0, 24, 97)
    mean = 40 + 15 * np.sin((x - 6) * np.pi / 12)
    fig, ax = plt.subplots(figsize=(5, 2.8), layout='constrained')
    ax.plot(x, mean, label='Synthetic mean')
    ax.fill_between(x, mean - 4, mean + 4, alpha=.18, label='Illustrative interval')
    ax.set(xlabel='Hour', ylabel=r'Power $P$ (MW)', title='Synthetic demonstration')
    ax.legend()
    return save_figure(fig, Path(out_dir) / 'synthetic_power')

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', default='figures')
    example(parser.parse_args().out)
