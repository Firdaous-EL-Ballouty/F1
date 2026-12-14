# =============================================================
# sensitivity.py : Analyse de sensibilite et robustesse
# Projet : Choix de la Meilleure Strategie de Course F1
# ENSA Tanger - GIND2 - ADMC
# =============================================================
#   Les poids sont subjectifs : on eprouve la stabilite de la decision
#   en les faisant varier. Deux analyses complementaires :
#     1) Sensibilite univariee : w1 (temps) varie de 0.10 a 0.40, les
#        autres poids etant recalibres proportionnellement (somme = 1).
#     2) Robustesse Monte Carlo : 1000 vecteurs de poids valides tires
#        uniformement sur le simplexe (Dirichlet). Pour chaque tirage,
#        on releve la strategie classee 1re par chaque methode.
#   Les 3 methodes du projet sont rejouees a chaque configuration.
# =============================================================
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from data import dataset, alternatives, weights, criterion_type
import mcda_core as mc

DPI = 300
METHODS = ['PROMETHEE II', 'TOPSIS', 'WSM']
M_COLORS = {'PROMETHEE II': '#E10600', 'TOPSIS': '#1A1A1A', 'WSM': '#A1121F'}
S2_INDEX = 1


def _reweight(idx, new_val):
    """Fixe w[idx]=new_val, reponderise les autres (somme = 1)."""
    w = np.array(weights, dtype=float)
    w *= (1.0 - new_val) / (1.0 - w[idx])
    w[idx] = new_val
    return w


# ==============================================================
# 1 - SENSIBILITE UNIVARIEE DE w1 (Temps total, C1)
# ==============================================================
def sensitivity_w1(n_points=31, save_path='outputs/02_sensitivity_w1.png'):
    """w1 de 0.10 a 0.40 ; suit le rang de S2 pour les 3 methodes."""
    w1_range = np.linspace(0.10, 0.40, n_points)
    s2_rank = {m: np.zeros(n_points, dtype=int) for m in METHODS}

    for k, w1 in enumerate(w1_range):
        ranks = mc.all_three_ranks(dataset, _reweight(0, w1), criterion_type)
        for m in METHODS:
            s2_rank[m][k] = ranks[m][S2_INDEX]

    pct_first = {m: 100.0 * np.mean(s2_rank[m] == 1) for m in METHODS}

    print("\n" + "=" * 56)
    print("  SENSIBILITE w1 (Temps) de 0.10 a 0.40 - rang de S2")
    print("=" * 56)
    for m in METHODS:
        print(f"  {m:<14} : S2 est 1re dans {pct_first[m]:5.1f}% des configurations")

    # ── Graphique ─────────────────────────────────────────────
    fig, ax = plt.subplots(figsize=(12, 6))
    for m in METHODS:
        ax.plot(w1_range, s2_rank[m], marker='o', markersize=4, linewidth=2.4,
                color=M_COLORS[m], label=f'{m} (S2 1re : {pct_first[m]:.0f}%)')
    ax.axvline(0.25, color='gray', linestyle='--', alpha=0.6)
    ax.text(0.25, 6.3, 'reference (0.25)', fontsize=9, color='gray', ha='center')

    ax.invert_yaxis()
    ax.set_ylim(6.5, 0.5)
    ax.set_yticks(range(1, 7))
    ax.set_yticklabels([f'Rang {r}' for r in range(1, 7)], fontsize=10)
    ax.set_xlabel('Poids w1 (Temps total - C1)', fontsize=12)
    ax.set_title('Sensibilite : rang de S2 quand w1 varie de 0.10 a 0.40\n'
                 'Les 3 methodes, autres poids recalibres',
                 fontsize=12.5, fontweight='bold')
    overall = 100.0 * np.mean([np.all([s2_rank[m][k] == 1 for m in METHODS])
                               for k in range(n_points)])
    ax.text(0.015, 0.05,
            f'S2 reste 1re dans {overall:.0f}% des configurations pour les 3 methodes simultanement',
            transform=ax.transAxes, fontsize=10.5, fontweight='bold',
            bbox=dict(boxstyle='round', facecolor='#FDE7E7', alpha=0.9))
    ax.legend(loc='center right', fontsize=10)
    ax.grid(True, alpha=0.25)
    plt.tight_layout()
    plt.savefig(save_path, dpi=DPI, bbox_inches='tight')
    plt.close()
    print(f"  -> Graphe sauvegarde : {save_path}")
    return s2_rank, w1_range, pct_first


# ==============================================================
# 2 - ROBUSTESSE MONTE CARLO (1000 tirages de poids)
# ==============================================================
def sensitivity_monte_carlo(n_simulations=1000, save_path='outputs/02_montecarlo.png'):
    """1000 vecteurs de poids valides (Dirichlet) ; % S2 1re par methode."""
    rng = np.random.default_rng(42)
    n_crit = len(weights)
    n_alt = len(alternatives)
    samples = rng.dirichlet(np.ones(n_crit), size=n_simulations)

    win_counts = {m: np.zeros(n_alt, dtype=int) for m in METHODS}
    for w in samples:
        ranks = mc.all_three_ranks(dataset, w, criterion_type)
        for m in METHODS:
            win_counts[m][int(np.argmin(ranks[m]))] += 1

    s2_pct = {m: 100.0 * win_counts[m][S2_INDEX] / n_simulations for m in METHODS}

    print("\n" + "=" * 56)
    print(f"  MONTE CARLO - {n_simulations} tirages de poids valides")
    print("=" * 56)
    for m in METHODS:
        print(f"  {m:<14} : S2 est 1re dans {s2_pct[m]:5.1f}% des tirages")

    # ── Graphique : 2 panneaux ────────────────────────────────
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6),
                                   gridspec_kw={'width_ratios': [1, 1.25]})

    # Panneau 1 : % S2 1re par methode
    bars = ax1.bar(METHODS, [s2_pct[m] for m in METHODS],
                   color=[M_COLORS[m] for m in METHODS], edgecolor='white', width=0.6)
    for bar, m in zip(bars, METHODS):
        ax1.text(bar.get_x() + bar.get_width() / 2, s2_pct[m] + 1,
                 f'{s2_pct[m]:.1f}%', ha='center', va='bottom',
                 fontsize=12, fontweight='bold')
    ax1.set_ylabel('% de tirages ou S2 est 1re', fontsize=11)
    ax1.set_ylim(0, 105)
    ax1.set_title(f'Robustesse de S2 sur {n_simulations} tirages Monte Carlo',
                  fontsize=12, fontweight='bold')
    ax1.grid(axis='y', alpha=0.25)

    # Panneau 2 : distribution des gagnants par methode (barres empilees)
    codes = [a.split(' ')[0] for a in alternatives]
    colors_alt = ['#1A1A1A', '#E10600', '#7A7A7A', '#A1121F', '#4D4D4D', '#D64541']
    bottom = np.zeros(len(METHODS))
    for i in range(n_alt):
        vals = [100.0 * win_counts[m][i] / n_simulations for m in METHODS]
        ax2.bar(METHODS, vals, bottom=bottom, color=colors_alt[i],
                edgecolor='white', label=codes[i])
        for k, v in enumerate(vals):
            if v > 4:
                ax2.text(k, bottom[k] + v / 2, f'{codes[i]}\n{v:.0f}%',
                         ha='center', va='center', fontsize=8.5,
                         fontweight='bold', color='white')
        bottom += vals
    ax2.set_ylabel('% de tirages (gagnant)', fontsize=11)
    ax2.set_ylim(0, 100)
    ax2.set_title('Distribution de la strategie gagnante par methode', fontsize=12, fontweight='bold')
    ax2.legend(title='Strategie', bbox_to_anchor=(1.02, 1), loc='upper left', fontsize=9)

    plt.suptitle('Analyse de robustesse Monte Carlo : preuve statistique',
                 fontsize=14, fontweight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig(save_path, dpi=DPI, bbox_inches='tight')
    plt.close()
    print(f"  -> Graphe sauvegarde : {save_path}")
    return s2_pct, win_counts


if __name__ == '__main__':
    import os
    os.makedirs('outputs', exist_ok=True)
    sensitivity_w1()
    sensitivity_monte_carlo()
