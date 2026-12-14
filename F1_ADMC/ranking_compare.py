# =============================================================
# ranking_compare.py : Comparatif des classements (deliverable 8)
# Projet : Choix de la Meilleure Strategie de Course F1
# ENSA Tanger - GIND2 - ADMC
# =============================================================
#   Comparaison cote a cote des rangements produits par les 3 methodes.
#   Utilise la visualisation integree de PyDecision (plot_rank_freq) :
#   pour chaque action, frequence de chaque rang sur les 3 methodes.
#   Un consensus apparait quand une action recoit le meme rang partout.
# =============================================================
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from data import dataset, alternatives, weights, criterion_type
import mcda_core as mc

DPI = 300
METHODS = ['PROMETHEE II', 'TOPSIS', 'WSM']


def _ranks_matrix():
    """Matrice (n_methodes x n_alternatives) des rangs."""
    ranks = mc.all_three_ranks(dataset, weights, criterion_type)
    return np.array([ranks[m] for m in METHODS]), ranks


def run_rank_frequency(save_path='outputs/08_rank_frequency.png'):
    """Visualisation integree PyDecision : frequence des rangs par action."""
    rank_mat, _ = _ranks_matrix()
    try:
        from pyDecision.algorithm import plot_rank_freq
        plot_rank_freq(rank_mat, size_x=9, size_y=7)
        fig = plt.gcf()
        ax = plt.gca()
        ax.set_yticks(range(len(alternatives)))
        ax.set_yticklabels(alternatives, fontweight='bold')
        ax.set_xlabel('Frequence (nombre de methodes)', fontsize=11)
        ax.set_ylabel('Strategie', fontsize=11)
        ax.set_title('Frequence de rang par strategie (PyDecision)\n'
                     '3 methodes : PROMETHEE II, TOPSIS, WSM',
                     fontsize=12.5, fontweight='bold')
        fig.savefig(save_path, dpi=DPI, bbox_inches='tight')
        plt.close(fig)
        print(f"  -> Frequence des rangs (PyDecision) sauvegardee : {save_path}")
    except Exception as e:
        print(f"  plot_rank_freq indisponible ({type(e).__name__}).")


def run_side_by_side(save_path='outputs/08_rankings_side_by_side.png'):
    """Classements cote a cote : une colonne par methode, du 1er au dernier."""
    _, ranks = _ranks_matrix()
    colors = {'S1': '#1A1A1A', 'S2': '#E10600', 'S3': '#7A7A7A',
              'S4': '#A1121F', 'S5': '#4D4D4D', 'S6': '#D64541'}
    n = len(alternatives)

    fig, ax = plt.subplots(figsize=(11, 7))
    ax.axis('off')
    for j, m in enumerate(METHODS):
        ax.text(j, n + 0.4, m, ha='center', va='center', fontsize=12, fontweight='bold')
        order = sorted(range(n), key=lambda i: ranks[m][i])   # rang 1 en haut
        for pos, i in enumerate(order):
            y = n - 1 - pos
            code = alternatives[i].split(' ')[0]
            ax.add_patch(plt.Rectangle((j - 0.42, y - 0.4), 0.84, 0.8,
                         facecolor=colors[code], alpha=0.88, edgecolor='white', linewidth=2))
            ax.text(j, y, f'{pos + 1}. {alternatives[i]}', ha='center', va='center',
                    fontsize=9.5, fontweight='bold', color='white')
    ax.set_xlim(-0.7, len(METHODS) - 0.3)
    ax.set_ylim(-0.7, n + 0.9)
    ax.set_title('Classements cote a cote des 3 methodes MCDA',
                 fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(save_path, dpi=DPI, bbox_inches='tight')
    plt.close()
    print(f"  -> Classements cote a cote sauvegardes : {save_path}")


def run_all_rankings():
    run_rank_frequency()
    run_side_by_side()


if __name__ == '__main__':
    import os
    os.makedirs('outputs', exist_ok=True)
    run_all_rankings()
