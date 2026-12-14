# =============================================================
# viz_heatmap.py - Heatmap de la matrice de performance normalisee
# Projet : Choix de la Meilleure Strategie de Course F1
# ENSA Tanger - GIND2 - ADMC
# =============================================================
#   Cardinalisation et mise a l'echelle : la normalisation min-max
#   ramene des criteres d'unites differentes (secondes, scores 0-10)
#   sur une echelle commune 0..1 orientee (0 = pire, 1 = meilleur).
#   C'est l'etape qui rend les criteres commensurables avant agregation.
# =============================================================
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from data import dataset, alternatives, criteria, criterion_type
from mcda_core import minmax_matrix

DPI = 300


def run_heatmap(save_path='outputs/05_heatmap.png'):
    """Heatmap min-max : lignes = strategies S1..S6, colonnes = criteres C1..C7."""
    norm = minmax_matrix(dataset, criterion_type)
    n_alt, n_crit = norm.shape

    fig, ax = plt.subplots(figsize=(11, 7))
    im = ax.imshow(norm, cmap='Reds', vmin=0, vmax=1, aspect='auto')

    ax.set_xticks(np.arange(n_crit))
    ax.set_yticks(np.arange(n_alt))
    ax.set_xticklabels(criteria, fontsize=10, fontweight='bold')
    ax.set_yticklabels(alternatives, fontsize=10, fontweight='bold')
    plt.setp(ax.get_xticklabels(), rotation=25, ha='right', rotation_mode='anchor')

    # Etiquettes de valeur (contraste : texte sombre/clair selon la cellule)
    for i in range(n_alt):
        for j in range(n_crit):
            val = norm[i, j]
            ax.text(j, i, f'{val:.2f}', ha='center', va='center',
                    color='black' if val < 0.6 else 'white',
                    fontsize=9, fontweight='bold')

    # Lignes de separation pour la lisibilite
    ax.set_xticks(np.arange(-0.5, n_crit, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, n_alt, 1), minor=True)
    ax.grid(which='minor', color='white', linewidth=1.5)
    ax.tick_params(which='minor', length=0)

    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
    cbar.set_label('Performance normalisee min-max (0 = pire, 1 = meilleur)',
                   fontsize=10)

    ax.set_title('Matrice de performance normalisee (min-max)\n'
                 'Cardinalisation et mise a l\'echelle',
                 fontsize=13, fontweight='bold', pad=14)
    plt.tight_layout()
    plt.savefig(save_path, dpi=DPI, bbox_inches='tight')
    plt.close()
    print(f"  -> Heatmap sauvegardee : {save_path}")
    return norm


if __name__ == '__main__':
    import os
    os.makedirs('outputs', exist_ok=True)
    run_heatmap()
