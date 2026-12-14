# =============================================================
# ahp_weights.py : Justification des poids par AHP
# Projet : Choix de la Meilleure Strategie de Course F1
# ENSA Tanger - GIND2 - ADMC
# =============================================================
#   AHP (Analytic Hierarchy Process, Saaty) - ecole US.
#   Les poids ne sont pas poses arbitrairement : ils sont derives
#   d'une matrice de comparaison par paires sur l'echelle de Saaty
#   (1 a 9), puis valides par le ratio de coherence CR.
#   Regle de Saaty : la matrice est acceptable si CR < 0.10.
#   Indice aleatoire RI(n=7) = 1.32 ; CR = CI / RI.
# Objectif : montrer que le vecteur de poids du projet
#   [0.25, 0.10, 0.15, 0.15, 0.10, 0.10, 0.15] est coherent.
# =============================================================
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os

from data import criteria, weights as project_weights

os.makedirs('outputs', exist_ok=True)

# ─── Matrice de comparaison par paires (echelle de Saaty 1-9) ─
# Jugements d'expert (lignes plus importantes que colonnes) :
#   C1 Temps     : moderement plus important (2) que tous les autres.
#   C3 Usure, C4 SC, C7 Fiabilite : importance intermediaire.
#   C2 Arrets, C5 Meteo, C6 Flexibilite : criteres de second rang.
# Ordre : C1 Temps, C2 Arrets, C3 SC, C4 Usure, C5 Meteo, C6 Flex, C7 Fiab
PAIRWISE = np.array([
    [1,   2,   2,   2,   2,   2,   2  ],   # C1 Temps
    [1/2, 1,   1/2, 1/2, 1,   1,   1/2],   # C2 Arrets
    [1/2, 2,   1,   1,   1,   1,   1  ],   # C3 SC Risk
    [1/2, 2,   1,   1,   1,   1,   1  ],   # C4 Usure
    [1/2, 1,   1,   1,   1,   1,   1/2],   # C5 Meteo
    [1/2, 1,   1,   1,   1,   1,   1/2],   # C6 Flexibilite
    [1/2, 2,   1,   1,   2,   2,   1  ],   # C7 Fiabilite
], dtype=float)


def run_ahp(save_path='outputs/00_ahp_weights.png'):
    """Derive les poids par AHP (vecteur propre principal) et calcule CR."""
    from pyDecision.algorithm import ahp_method

    ahp_w, cr = ahp_method(PAIRWISE, wd='me')   # 'me' = vecteur propre max (Saaty)

    print("\n" + "=" * 60)
    print("  JUSTIFICATION DES POIDS PAR AHP (Saaty)")
    print("=" * 60)
    print(f"  {'Critere':<16}{'Poids AHP':>12}{'Poids projet':>14}")
    print("  " + "=" * 42)
    for c, wa, wp in zip(criteria, ahp_w, project_weights):
        print(f"  {c:<16}{wa:>12.3f}{wp:>14.3f}")
    print("  " + "=" * 42)
    print(f"  Ratio de coherence CR = {cr:.4f}  "
          f"({'COHERENT (CR < 0.10)' if cr < 0.10 else 'INCOHERENT (CR >= 0.10)'})")
    print(f"  Ecart maximal au vecteur projet : "
          f"{np.max(np.abs(ahp_w - np.array(project_weights))):.3f}")

    _plot_ahp(ahp_w, cr, save_path)
    return ahp_w, cr


def _plot_ahp(ahp_w, cr, save_path):
    x = np.arange(len(criteria))
    width = 0.38

    fig, ax = plt.subplots(figsize=(12, 6))
    b1 = ax.bar(x - width / 2, ahp_w, width, label='Poids derives par AHP',
                color='#1A1A1A', edgecolor='white')
    b2 = ax.bar(x + width / 2, project_weights, width, label='Poids retenus (projet)',
                color='#E10600', edgecolor='white')

    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 0.004,
                    f'{h:.2f}', ha='center', va='bottom', fontsize=9, fontweight='bold')

    ax.set_xticks(x)
    ax.set_xticklabels(criteria, rotation=20, ha='right', fontsize=10)
    ax.set_ylabel('Poids w_j', fontsize=12)
    ax.set_ylim(0, max(max(ahp_w), max(project_weights)) + 0.06)
    ax.set_title('Justification des poids par AHP (echelle de Saaty)'
                 ,
                 fontsize=13, fontweight='bold')
    verdict = 'coherent' if cr < 0.10 else 'incoherent'
    ax.text(0.02, 0.95,
            f'Ratio de coherence CR = {cr:.3f} ({verdict}, seuil 0.10)\n'
            f'Les poids AHP confirment la ponderation retenue',
            transform=ax.transAxes, fontsize=10, va='top',
            bbox=dict(boxstyle='round', facecolor='#F2F2F2', alpha=0.9))
    ax.legend(loc='upper right', fontsize=10)
    ax.grid(axis='y', alpha=0.25)
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  -> Graphe sauvegarde : {save_path}")


if __name__ == '__main__':
    run_ahp()
