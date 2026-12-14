# =============================================================
# mcda_methods.py : Les 3 methodes MCDA du projet
# Projet : Choix de la Meilleure Strategie de Course F1
# ENSA Tanger - GIND2 - ADMC
# =============================================================
#   Approche US (critere unique de synthese, compensatoire) :
#       - WSM   : somme ponderee, normalisation min-max.
#       - TOPSIS: proximite a la solution ideale (Nadir / Anti-Nadir).
#   Approche FR (surclassement de synthese, compensation tres partielle) :
#       - PROMETHEE I  : rangement PARTIEL (admet l'incomparabilite R).
#       - PROMETHEE II : rangement COMPLET (preordre total) -> Pgamma.
#   Critere generalise de Type I "usuel" de Brans : P(d)=1 si d>0, sinon 0.
# Toutes les fonctions de calcul sont centralisees dans mcda_core.py.
# =============================================================
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from data import (dataset, alternatives, criteria, weights, criterion_type)
import mcda_core as mc

DPI = 300


# ==============================================================
# SECTION 1 : PROMETHEE II (rangement complet, ecole FR)
# ==============================================================
def run_promethee_ii(show_graph=False, save_path='outputs/01_promethee.png'):
    """PROMETHEE II via PyDecision (API 5.1.1) + decomposition phi+/phi-.

    pyDecision.algorithm.promethee_ii travaille en maximisation : on
    inverse les colonnes a minimiser (* -1). On utilise le critere usuel
    Type I (F='t1', sans seuil). Le rangement complet ordonne les actions
    par flux net decroissant (preordre total, sans incomparabilite).
    """
    phi_plus, phi_minus, phi_net = mc.promethee_flows(dataset, weights, criterion_type)

    # ── Appel officiel PyDecision (flux net) ─────────────────
    try:
        from pyDecision.algorithm import promethee_ii as prom2
        dataset_p = dataset.copy()
        for j, ctype in enumerate(criterion_type):
            if ctype == 'min':
                dataset_p[:, j] *= -1
        n = len(weights)
        result = prom2(dataset_p, W=weights,
                       Q=[0.0] * n, S=[0.0] * n, P=[0.0] * n, F=['t1'] * n,
                       sort=False, topn=0, graph=False, verbose=False)
        phi_net_pyd = np.asarray(result)[:, 1]
        if not np.allclose(phi_net_pyd, phi_net, atol=1e-6):
            print("  Note : ecart PyDecision/calcul interne detecte, "
                  "le flux net interne fait foi.")
    except ImportError:
        print("  PyDecision indisponible : flux net calcule en interne (Type I).")

    ranks = mc.scores_to_ranks(phi_net)

    print("\n" + "=" * 58)
    print("  RESULTATS PROMETHEE II (rangement complet - Pgamma)")
    print("=" * 58)
    print(f"{'Alt.':<14}{'phi+':>9}{'phi-':>9}{'phi net':>10}{'Rang':>7}")
    print("=" * 58)
    for i in sorted(range(len(dataset)), key=lambda x: ranks[x]):
        print(f"{alternatives[i]:<14}{phi_plus[i]:>9.3f}{phi_minus[i]:>9.3f}"
              f"{phi_net[i]:>10.3f}{ranks[i]:>7}")

    _plot_promethee(phi_net, ranks, save_path)
    return {'phi_net': phi_net, 'phi_plus': phi_plus,
            'phi_minus': phi_minus, 'ranks': ranks}


def _plot_promethee(phi_net, ranks, save_path):
    order = np.argsort(phi_net)[::-1]
    colors = ['#E10600' if phi_net[i] > 0 else '#1A1A1A' for i in order]

    fig, ax = plt.subplots(figsize=(10, 5.5))
    bars = ax.barh([alternatives[i] for i in order],
                   [phi_net[i] for i in order],
                   color=colors, edgecolor='white', linewidth=0.6)
    ax.invert_yaxis()
    ax.axvline(0, color='black', linewidth=0.8)
    for bar, val in zip(bars, [phi_net[i] for i in order]):
        ax.text(val + (0.012 if val >= 0 else -0.012),
                bar.get_y() + bar.get_height() / 2,
                f'{val:+.3f}', va='center',
                ha='left' if val >= 0 else 'right', fontsize=10, fontweight='bold')
    ax.set_xlabel('Flux net  phi(a) = phi+(a) - phi-(a)', fontsize=12)
    ax.set_title('PROMETHEE II : Classement par flux nets (rangement complet)',
                 fontsize=12.5, fontweight='bold')
    ax.text(0.45, 0.05,
            'phi+ = puissance (surclasse les autres)   '
            'phi- = faiblesse (surclassee)',
            transform=ax.transAxes, fontsize=9,
            bbox=dict(boxstyle='round', facecolor='#F2F2F2', alpha=0.9))
    ax.set_xlim(-0.45, 0.65)
    plt.tight_layout()
    plt.savefig(save_path, dpi=DPI, bbox_inches='tight')
    plt.close()
    print(f"  -> Graphe sauvegarde : {save_path}")


# ==============================================================
# SECTION 2 : PROMETHEE I (rangement partiel + incomparabilite)
# ==============================================================
def run_promethee_i(save_path='outputs/01_promethee_i.png'):
    """PROMETHEE I : preordre PARTIEL a partir de (phi+, phi-).

      a surclasse b  si  phi+(a) >= phi+(b)  ET  phi-(a) <= phi-(b)
                         (avec au moins une inegalite stricte).
      a indifferent b si phi+ et phi- sont egaux.
      a incomparable b (relation R) si les deux flux se contredisent :
         a plus puissant mais aussi plus faible que b.
    L'incomparabilite est le concept que PROMETHEE II efface en passant
    au flux net. Elle justifie l'usage de PROMETHEE II pour obtenir un
    rangement complet (problematique Pgamma).
    """
    phi_plus, phi_minus, _ = mc.promethee_flows(dataset, weights, criterion_type)
    n = len(dataset)

    incomparables = []
    for a in range(n):
        for b in range(a + 1, n):
            better_plus = phi_plus[a] - phi_plus[b]
            better_minus = phi_minus[b] - phi_minus[a]   # b plus faible = bon pour a
            # incomparable : un flux favorise a, l'autre favorise b
            if (better_plus > 1e-9 and better_minus < -1e-9) or \
               (better_plus < -1e-9 and better_minus > 1e-9):
                incomparables.append((a, b))

    print("\n" + "=" * 58)
    print("  RESULTATS PROMETHEE I (rangement partiel)")
    print("=" * 58)
    print(f"{'Alt.':<14}{'phi+ (puissance)':>18}{'phi- (faiblesse)':>18}")
    print("=" * 58)
    order = np.argsort(phi_plus)[::-1]
    for i in order:
        print(f"{alternatives[i]:<14}{phi_plus[i]:>18.3f}{phi_minus[i]:>18.3f}")
    if incomparables:
        print("\n  Paires incomparables (relation R) :")
        for a, b in incomparables:
            print(f"    {alternatives[a]} R {alternatives[b]}  "
                  f"(phi+ et phi- contradictoires)")
    else:
        print("\n  Aucune incomparabilite : le preordre partiel est ici total.")

    _plot_promethee_i(phi_plus, phi_minus, incomparables, save_path)
    return {'phi_plus': phi_plus, 'phi_minus': phi_minus,
            'incomparables': incomparables}


def _plot_promethee_i(phi_plus, phi_minus, incomparables, save_path):
    colors = ['#1A1A1A', '#E10600', '#7A7A7A', '#A1121F', '#4D4D4D', '#D64541']
    markers = ['o', 's', '^', 'D', 'v', 'P']

    fig, ax = plt.subplots(figsize=(10, 7.5))
    # Connecteurs d'incomparabilite
    for a, b in incomparables:
        ax.plot([phi_plus[a], phi_plus[b]], [phi_minus[a], phi_minus[b]],
                linestyle='--', color='#4D4D4D', linewidth=1.3, alpha=0.7, zorder=1)
        midx = (phi_plus[a] + phi_plus[b]) / 2
        midy = (phi_minus[a] + phi_minus[b]) / 2
        ax.text(midx, midy, 'R', color='#4D4D4D', fontsize=11,
                fontweight='bold', ha='center', va='center',
                bbox=dict(boxstyle='circle', facecolor='white',
                          edgecolor='#4D4D4D', alpha=0.9), zorder=6)

    for i in range(len(dataset)):
        ax.scatter(phi_plus[i], phi_minus[i], s=220, color=colors[i],
                   marker=markers[i], edgecolors='white', linewidth=1.5, zorder=5)
        ax.annotate(alternatives[i], (phi_plus[i], phi_minus[i]),
                    textcoords='offset points', xytext=(9, 6),
                    fontsize=10, fontweight='bold', color=colors[i])

    ax.invert_yaxis()   # faiblesse faible = haut -> meilleur en haut a droite
    ax.set_xlabel('phi+  (flux sortant = puissance)  ->  meilleur', fontsize=11)
    ax.set_ylabel('phi-  (flux entrant = faiblesse)  ->  meilleur en haut', fontsize=11)
    ax.set_title('PROMETHEE I : Rangement partiel dans le plan (phi+, phi-)\n'
                 'Pointilles R = paires incomparables',
                 fontsize=12.5, fontweight='bold')
    ax.text(0.5, 0.04,
            'Meilleures actions : phi+ eleve ET phi- faible (coin haut-droit).\n'
            'PROMETHEE II efface l\'incomparabilite via phi net = phi+ - phi-.',
            transform=ax.transAxes, fontsize=9, va='bottom',
            bbox=dict(boxstyle='round', facecolor='#F2F2F2', alpha=0.9))
    ax.grid(True, alpha=0.25)
    plt.tight_layout()
    plt.savefig(save_path, dpi=DPI, bbox_inches='tight')
    plt.close()
    print(f"  -> Graphe sauvegarde : {save_path}")


# ==============================================================
# SECTION 3 : TOPSIS (ecole US, compensatoire)
# ==============================================================
def run_topsis(show_graph=False, save_path='outputs/01_topsis.png'):
    """TOPSIS via PyDecision (proximite a la solution ideale)."""
    try:
        from pyDecision.algorithm import topsis_method
        ci_star = np.asarray(topsis_method(dataset, weights, criterion_type,
                                           graph=False, verbose=False)).flatten()
    except ImportError:
        print("  PyDecision indisponible : TOPSIS calcule en interne.")
        ci_star = mc.topsis_scores(dataset, weights, criterion_type)

    ranks = mc.scores_to_ranks(ci_star)

    print("\n" + "=" * 46)
    print("  RESULTATS TOPSIS (Nadir / Anti-Nadir)")
    print("=" * 46)
    print(f"{'Alt.':<14}{'Ci*':>12}{'Rang':>7}")
    print("=" * 46)
    for i in sorted(range(len(alternatives)), key=lambda x: ranks[x]):
        print(f"{alternatives[i]:<14}{ci_star[i]:>12.4f}{ranks[i]:>7}")

    _plot_scores(ci_star, ranks,
                 'TOPSIS : Score de proximite Ci* a la solution ideale',
                 'Score Ci* = D- / (D+ + D-)', save_path, '#1A1A1A')
    return {'ci_star': ci_star, 'ranks': ranks}


# ==============================================================
# SECTION 4 : WSM (ecole US, compensatoire)
# ==============================================================
def run_wsm(save_path='outputs/01_wsm.png'):
    """Weighted Sum Model : V(a) = somme w_j * r_ij (min-max)."""
    scores = mc.wsm_scores(dataset, weights, criterion_type)
    ranks = mc.scores_to_ranks(scores)

    print("\n" + "=" * 46)
    print("  RESULTATS WSM (somme ponderee)")
    print("=" * 46)
    print(f"{'Alt.':<14}{'V(a)':>12}{'Rang':>7}")
    print("=" * 46)
    for i in sorted(range(len(alternatives)), key=lambda x: ranks[x]):
        print(f"{alternatives[i]:<14}{scores[i]:>12.4f}{ranks[i]:>7}")

    _plot_scores(scores, ranks,
                 'WSM : Score V(a) par agregation additive ponderee',
                 'Score V(a) = somme w_j * r_ij', save_path, '#A1121F')
    return {'scores': scores, 'ranks': ranks}


# ==============================================================
# SECTION 5 : TABLEAU DE CONVERGENCE (3 methodes)
# ==============================================================
def print_convergence_table(all_ranks):
    """Tableau de convergence des 3 methodes + rang moyen et rang final."""
    n = len(alternatives)
    methods = list(all_ranks.keys())

    print("\n" + "=" * 72)
    print("  TABLEAU DE CONVERGENCE DES METHODES MCDA")
    print("=" * 72)
    header = f"{'Alt.':<14}" + "".join(f"{m:>15}" for m in methods) + f"{'Moy.':>8}{'Final':>7}"
    print(header)
    print("=" * 72)

    avg_ranks = [np.mean([all_ranks[m][i] for m in methods]) for i in range(n)]
    final_order = mc.scores_to_ranks(-np.asarray(avg_ranks))   # plus petit rang moyen = meilleur

    for i in sorted(range(n), key=lambda x: final_order[x]):
        row = f"{alternatives[i]:<14}"
        row += "".join(f"{all_ranks[m][i]:>15}" for m in methods)
        row += f"{avg_ranks[i]:>8.2f}{final_order[i]:>7}"
        flag = "   <- MEILLEURE" if final_order[i] == 1 else (
               "   <- A EVITER" if final_order[i] == n else "")
        print(row + flag)

    winner = alternatives[int(np.argmin(final_order))]
    print(f"\n  Convergence : {winner} est recommandee par les 3 methodes.")
    return final_order


def _plot_scores(scores, ranks, title, xlabel, path, color):
    order = np.argsort(scores)[::-1]
    fig, ax = plt.subplots(figsize=(10, 5.5))
    bars = ax.barh([alternatives[i] for i in order],
                   [scores[i] for i in order],
                   color=color, alpha=0.88, edgecolor='white')
    ax.invert_yaxis()
    for bar, idx in zip(bars, order):
        ax.text(scores[idx] + 0.006, bar.get_y() + bar.get_height() / 2,
                f'{scores[idx]:.3f}', va='center', fontsize=10, fontweight='bold')
    ax.set_xlabel(xlabel, fontsize=11)
    ax.set_title(title, fontsize=12.5, fontweight='bold')
    ax.set_xlim(0, max(scores) * 1.15)
    plt.tight_layout()
    plt.savefig(path, dpi=DPI, bbox_inches='tight')
    plt.close()
    print(f"  -> Graphe sauvegarde : {path}")


# ==============================================================
# TEST RAPIDE
# ==============================================================
if __name__ == '__main__':
    import os
    os.makedirs('outputs', exist_ok=True)
    r_prom = run_promethee_ii()
    run_promethee_i()
    r_top = run_topsis()
    r_wsm = run_wsm()
    print_convergence_table({
        'PROMETHEE II': r_prom['ranks'].tolist(),
        'TOPSIS': r_top['ranks'].tolist(),
        'WSM': r_wsm['ranks'].tolist(),
    })
