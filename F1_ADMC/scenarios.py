# =============================================================
# scenarios.py : Analyse par scenarios de course
# Projet : Choix de la Meilleure Strategie de Course F1
# ENSA Tanger - GIND2 - ADMC
# =============================================================
#   Les poids traduisent l'importance relative des criteres ; ils sont
#   subjectifs et dependent du contexte de decision. On teste ici la
#   robustesse de la decision face a trois contextes de course en
#   reponderant un critere et en recalibrant les autres (somme = 1).
#   Les 3 methodes du projet sont rejouees pour chaque scenario.
# =============================================================
#   Scenario 1 : Course seche  -> poids de reference.
#   Scenario 2 : Course humide -> w5 (meteo) = 0.30.
#   Scenario 3 : Safety Car    -> w3 (risque SC) = 0.30.
# =============================================================
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from data import dataset, alternatives, weights, criterion_type
import mcda_core as mc

DPI = 300
METHODS = ['PROMETHEE II', 'TOPSIS', 'WSM']
S2_INDEX = 1   # S2 est la 2e alternative


def build_scenario(idx_changed, new_val, base=None):
    """Fixe w[idx]=new_val et reponderise les autres (somme = 1)."""
    base = weights if base is None else base
    w = np.array(base, dtype=float)
    scale = (1.0 - new_val) / (1.0 - w[idx_changed])
    w *= scale
    w[idx_changed] = new_val
    return w.tolist()


SCENARIOS = {
    'Course seche (reference)': {
        'weights': list(weights),
        'note': 'Conditions normales, poids de reference (C1 temps = 0.25).',
    },
    'Course humide (w5 = 0.30)': {
        'weights': build_scenario(4, 0.30),
        'note': 'La meteo (C5) devient critique : w5 porte a 0.30.',
    },
    'Safety Car prevu (w3 = 0.30)': {
        'weights': build_scenario(2, 0.30),
        'note': 'Le risque Safety Car (C3) devient critique : w3 porte a 0.30.',
    },
}


def run_scenarios(save_path='outputs/04_scenarios.png'):
    """Rejoue les 3 methodes sous les 3 scenarios et compare les gagnants."""
    results = {}   # scenario -> {method -> ranks}
    winners = {}   # scenario -> {method -> winner_name}
    s2_ranks = {}  # scenario -> {method -> rang de S2}

    for name, cfg in SCENARIOS.items():
        ranks = mc.all_three_ranks(dataset, cfg['weights'], criterion_type)
        results[name] = ranks
        winners[name] = {m: alternatives[int(np.argmin(ranks[m]))] for m in METHODS}
        s2_ranks[name] = {m: int(ranks[m][S2_INDEX]) for m in METHODS}

    # ── Tableau texte ─────────────────────────────────────────
    print("\n" + "=" * 72)
    print("  ANALYSE PAR SCENARIO DE COURSE (3 methodes)")
    print("=" * 72)
    print(f"{'Scenario':<30}{'PROMETHEE II':>14}{'TOPSIS':>14}{'WSM':>14}")
    print("=" * 72)
    for name in SCENARIOS:
        row = f"{name:<30}"
        for m in METHODS:
            row += f"{winners[name][m].split(' ')[0]:>14}"
        print(row)

    print("\n  Rang de S2 par scenario et methode :")
    print(f"{'Scenario':<30}{'PROMETHEE II':>14}{'TOPSIS':>14}{'WSM':>14}")
    print("=" * 72)
    s2_loses = []
    for name in SCENARIOS:
        row = f"{name:<30}"
        for m in METHODS:
            r = s2_ranks[name][m]
            row += f"{r:>14}"
            if r != 1:
                s2_loses.append((name, m, r))
        print(row)

    if s2_loses:
        print("\n  S2 perd la 1re place dans :")
        for name, m, r in s2_loses:
            print(f"    {name} / {m} : S2 au rang {r}")
    else:
        print("\n  S2 reste 1re dans les 3 scenarios et pour les 3 methodes.")

    _plot_scenarios(winners, s2_ranks, save_path)
    return results, winners, s2_ranks


def _plot_scenarios(winners, s2_ranks, save_path):
    scen_names = list(SCENARIOS.keys())
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6),
                                   gridspec_kw={'width_ratios': [1.1, 1]})

    # ── Panneau 1 : strategie gagnante (cellule verte si S2) ──
    ax1.axis('off')
    n_row, n_col = len(scen_names), len(METHODS)
    for j, m in enumerate(METHODS):
        ax1.text(j + 0.5, n_row + 0.5, m, ha='center', va='center',
                 fontsize=11, fontweight='bold')
    for i, name in enumerate(scen_names):
        y = n_row - 1 - i
        ax1.text(-0.05, y + 0.5, name, ha='right', va='center',
                 fontsize=10, fontweight='bold')
        for j, m in enumerate(METHODS):
            w = winners[name][m]
            is_s2 = w.startswith('S2')
            ax1.add_patch(plt.Rectangle((j, y), 1, 1,
                          facecolor='#FDE7E7' if is_s2 else '#F2F2F2',
                          edgecolor='white', linewidth=2))
            ax1.text(j + 0.5, y + 0.5, w.split(' ')[0], ha='center', va='center',
                     fontsize=11, fontweight='bold',
                     color='#E10600' if is_s2 else '#7A7A7A')
    ax1.set_xlim(-3.2, n_col)
    ax1.set_ylim(0, n_row + 1)
    ax1.set_title('Strategie classee 1re par methode et par scenario\n'
                  '(rouge = S2 conserve la tete)', fontsize=12, fontweight='bold')

    # ── Panneau 2 : rang de S2 (barres groupees) ──────────────
    x = np.arange(len(scen_names))
    width = 0.26
    colors = {'PROMETHEE II': '#E10600', 'TOPSIS': '#1A1A1A', 'WSM': '#A1121F'}
    for k, m in enumerate(METHODS):
        vals = [s2_ranks[name][m] for name in scen_names]
        bars = ax2.bar(x + (k - 1) * width, vals, width, label=m, color=colors[m])
        for bar, v in zip(bars, vals):
            ax2.text(bar.get_x() + bar.get_width() / 2, v + 0.05, str(v),
                     ha='center', va='bottom', fontsize=9, fontweight='bold')
    ax2.axhline(1, color='#E10600', linestyle='--', alpha=0.6)
    ax2.set_xticks(x)
    ax2.set_xticklabels([s.split(' (')[0] for s in scen_names], fontsize=9)
    ax2.set_ylabel('Rang de S2 (1 = meilleure)', fontsize=11)
    ax2.set_ylim(0, 6.5)
    ax2.invert_yaxis()
    ax2.set_title('Rang de S2 selon le scenario et la methode', fontsize=12, fontweight='bold')
    ax2.legend(fontsize=9, loc='lower right')
    ax2.grid(axis='y', alpha=0.25)

    plt.suptitle('Scenarios de course : robustesse de la decision S2',
                 fontsize=14, fontweight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig(save_path, dpi=DPI, bbox_inches='tight')
    plt.close()
    print(f"  -> Graphe scenarios sauvegarde : {save_path}")


if __name__ == '__main__':
    import os
    os.makedirs('outputs', exist_ok=True)
    run_scenarios()
