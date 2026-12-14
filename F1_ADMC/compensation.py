# =============================================================
# compensation.py : Analyse compensatoire vs non-compensatoire
# Projet : Choix de la Meilleure Strategie de Course F1
# ENSA Tanger - GIND2 - ADMC
# =============================================================
#   3 approches operationnelles :
#     US (critere unique de synthese) : score global, compensation
#        TOTALE, incomparabilite IGNOREE -> WSM, TOPSIS, AHP, MAUT.
#     FR (surclassement de synthese)   : comparaison par paires,
#        compensation TRES PARTIELLE, incomparabilite INTEGREE
#        -> ELECTRE, PROMETHEE.
#   Tableau de cours (DMC slide 44) : Score global = Totale / Ignoree /
#        Facile ; Comparaison par paire = Tres partielle / Integree /
#        Difficile.
#   4 problematiques de Roy (DMC slide 20) : Palpha choix, Pbeta tri,
#        Pgamma rangement, Pdelta description.
#   PROMETHEE II et AHP sont qualifies de methodes HYBRIDES (DMC slide 41).
# Pourquoi ELECTRE n'est pas retenu : notre objectif est Pgamma
#   (rangement complet). ELECTRE I/IS vise Palpha (choix d'un noyau)
#   et ELECTRE-Tri vise Pbeta (affectation) ; aucun ne produit
#   directement un rangement complet. PROMETHEE II le fournit.
# =============================================================
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from data import dataset, alternatives, weights, criterion_type
import mcda_core as mc

DPI = 300

# Tableau de synthese (lignes) x methodes (colonnes), d'apres Sedqui ADMC
COMP_ROWS = [
    ('Ecole (Roy 1985)',      'US (synthese)',      'US (synthese)',      'FR (surclassement)'),
    ('Type d\'agregation',    'Score additif',      'Distances a l\'ideal', 'Comparaison par paires'),
    ('Normalisation',         'Min-max',            'Vectorielle',        'Critere generalise (T1)'),
    ('Compensation',          'Totale',             'Totale',             'Tres partielle'),
    ('Incomparabilite',       'Ignoree',            'Ignoree',            'Integree (PROMETHEE I)'),
    ('Effet de masquage',     'Possible',           'Possible',           'Limite'),
    ('Mise en oeuvre',        'Facile',             'Facile',             'Difficile'),
]
METHODS = ['WSM', 'TOPSIS', 'PROMETHEE II']


def run_compensation_table(save_path='outputs/06_compensation_table.png'):
    """Tableau synthetique des 3 methodes sur le critere de compensation."""
    print("\n" + "=" * 74)
    print("  COMPENSATION : 3 METHODES DU PROJET (d'apres le cours, Roy 1985)")
    print("=" * 74)
    print(f"{'Aspect':<22}{'WSM':>16}{'TOPSIS':>16}{'PROMETHEE II':>18}")
    print("=" * 74)
    for label, a, b, c in COMP_ROWS:
        print(f"{label:<22}{a:>16}{b:>16}{c:>18}")

    # ── Rendu figure (table) ──────────────────────────────────
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.axis('off')
    col_labels = ['Aspect'] + METHODS
    cell_text = [[label, a, b, c] for (label, a, b, c) in COMP_ROWS]

    table = ax.table(cellText=cell_text, colLabels=col_labels,
                     cellLoc='center', loc='center')
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 1.9)

    # En-tetes
    for j in range(len(col_labels)):
        c = table[0, j]
        c.set_facecolor('#0B0B0D')
        c.set_text_props(color='white', fontweight='bold')
    # Colonne Aspect
    for i in range(1, len(COMP_ROWS) + 1):
        table[i, 0].set_text_props(fontweight='bold')
        table[i, 0].set_facecolor('#F2F2F2')
    # Mise en evidence des cellules de compensation
    comp_row = 4   # ligne "Compensation" (1-based avec l'en-tete)
    table[comp_row, 1].set_facecolor('#EDEDED')   # WSM Totale
    table[comp_row, 2].set_facecolor('#EDEDED')   # TOPSIS Totale
    table[comp_row, 3].set_facecolor('#FDE7E7')   # PROMETHEE Tres partielle

    ax.set_title('Compensatoire (US) vs partiellement non-compensatoire (FR)',
                 fontsize=13, fontweight='bold', pad=18)
    plt.tight_layout()
    plt.savefig(save_path, dpi=DPI, bbox_inches='tight')
    plt.close()
    print(f"  -> Tableau sauvegarde : {save_path}")


def run_divergence(save_path='outputs/06_divergence_4_6.png'):
    """Divergence de classement WSM vs PROMETHEE II (preuve de compensation).

    L'effet compensatoire se lit sur les rangs 4 a 6 : WSM (compensation
    totale) et PROMETHEE II (paires) intervertissent S4 et S5.
    """
    wsm = mc.scores_to_ranks(mc.wsm_scores(dataset, weights, criterion_type))
    _, _, phi = mc.promethee_flows(dataset, weights, criterion_type)
    prom = mc.scores_to_ranks(phi)

    print("\n" + "=" * 56)
    print("  DIVERGENCE DE CLASSEMENT WSM vs PROMETHEE II")
    print("=" * 56)
    print(f"{'Strategie':<14}{'Rang WSM':>10}{'Rang PROMETHEE II':>20}")
    print("=" * 56)
    for i in range(len(alternatives)):
        tag = '   <- divergence' if wsm[i] != prom[i] else ''
        print(f"{alternatives[i]:<14}{wsm[i]:>10}{prom[i]:>20}{tag}")

    # ── Slopegraph ────────────────────────────────────────────
    colors = ['#1A1A1A', '#E10600', '#7A7A7A', '#A1121F', '#4D4D4D', '#D64541']
    fig, ax = plt.subplots(figsize=(9, 8))
    x_wsm, x_prom = 0, 1
    for i in range(len(alternatives)):
        diverge = wsm[i] != prom[i]
        ax.plot([x_wsm, x_prom], [wsm[i], prom[i]],
                color=colors[i], linewidth=3.2 if diverge else 1.6,
                linestyle='-' if diverge else '--',
                marker='o', markersize=10, alpha=0.95 if diverge else 0.6, zorder=3)
        ax.text(x_wsm - 0.05, wsm[i], f'{alternatives[i]}',
                ha='right', va='center', fontsize=10, fontweight='bold', color=colors[i])
        ax.text(x_prom + 0.05, prom[i], f'{alternatives[i]}',
                ha='left', va='center', fontsize=10, fontweight='bold', color=colors[i])

    # Bande des rangs 4 a 6
    ax.axhspan(3.5, 6.5, color='#F5F5F5', alpha=0.7, zorder=0)
    ax.text(0.5, 6.64, 'Zone de divergence compensatoire (rangs 4 a 6)',
            ha='center', fontsize=10, fontweight='bold', color='#7A7A7A')

    ax.set_xlim(-0.6, 1.6)
    ax.set_ylim(6.7, 0.3)
    ax.set_yticks(range(1, 7))
    ax.set_yticklabels([f'Rang {r}' for r in range(1, 7)], fontsize=10)
    ax.set_xticks([x_wsm, x_prom])
    ax.set_xticklabels(['WSM',
                        'PROMETHEE II'],
                       fontsize=11, fontweight='bold')
    ax.set_title('Effet compensatoire : divergence de classement WSM vs PROMETHEE II\n'
                 'S4 et S5 s\'intervertissent aux rangs 4 a 6',
                 fontsize=12.5, fontweight='bold')
    ax.grid(axis='y', alpha=0.25)
    plt.tight_layout()
    plt.savefig(save_path, dpi=DPI, bbox_inches='tight')
    plt.close()
    print(f"  -> Graphe de divergence sauvegarde : {save_path}")


def run_concept_map(save_path='outputs/06_concept_map.png'):
    """Carte conceptuelle : ecoles US/FR + problematiques de Roy.

    Situe les 3 methodes du projet sur l'axe de compensation et rappelle
    la problematique visee (Pgamma rangement complet).
    """
    fig, ax = plt.subplots(figsize=(13, 7.5))
    ax.axis('off')

    # Axe de compensation horizontal
    ax.annotate('', xy=(11.5, 5), xytext=(0.5, 5),
                arrowprops=dict(arrowstyle='->', color='black', lw=2))
    ax.text(6, 5.35, 'Axe de compensation', ha='center', fontsize=12, fontweight='bold')
    ax.text(0.5, 4.6, 'Non-compensatoire', ha='left', fontsize=12, color='#E10600')
    ax.text(11.5, 4.6, 'Compensation totale', ha='right', fontsize=12, color='#4D4D4D')

    # Ecole FR (gauche)
    ax.add_patch(plt.Rectangle((0.4, 5.7), 5.2, 2.6, facecolor='#FDECEC',
                               edgecolor='#E10600', linewidth=2))
    ax.text(3.0, 8.0, 'Approche FR : surclassement de synthese', ha='center',
            fontsize=13, fontweight='bold', color='#E10600')
    ax.text(3.0, 7.5, 'Comparaison par paires\nCompensation tres partielle\n'
            'Incomparabilite integree', ha='center', fontsize=16, va='top')
    ax.text(3.0, 6.15, 'ELECTRE (I-IV, Tri)   PROMETHEE (I, II)', ha='center',
            fontsize=12, fontweight='bold', color='#E10600')

    # Ecole US (droite)
    ax.add_patch(plt.Rectangle((6.4, 5.7), 5.2, 2.6, facecolor='#F2F2F2',
                               edgecolor='#4D4D4D', linewidth=2))
    ax.text(9.0, 8.0, 'Approche US : critere unique de synthese', ha='center',
            fontsize=13, fontweight='bold', color='#4D4D4D')
    ax.text(9.0, 7.5, 'Score global\nCompensation totale\n'
            'Incomparabilite ignoree', ha='center', fontsize=16, va='top')
    ax.text(9.0, 6.15, 'WSM   TOPSIS   AHP   MAUT', ha='center',
            fontsize=12, fontweight='bold', color='#4D4D4D')

    # Placement des methodes du projet sur l'axe
    placements = [('PROMETHEE II\n(hybride)', 3.3, '#E10600'),
                  ('TOPSIS', 8.4, '#1A1A1A'),
                  ('WSM', 10.2, '#A1121F')]
    for label, x, color in placements:
        ax.plot([x], [5], marker='v', markersize=14, color=color, zorder=5)
        ax.text(x, 4.0, label, ha='center', fontsize=9.5, fontweight='bold', color=color)

    # Problematiques de Roy
    ax.add_patch(plt.Rectangle((0.4, 0.6), 11.2, 2.6, facecolor='#F2F2F2',
                               edgecolor='#1A1A1A', linewidth=2))
    ax.text(6.0, 2.88, '4 problematiques de Roy',
            ha='center', fontsize=13, fontweight='bold', color='#0B0B0D')
    probs = ('Palpha : choix (sous-ensemble) -> ELECTRE I/IS        '
             'Pbeta : tri (affectation) -> ELECTRE-Tri\n'
             'Pgamma : rangement complet -> PROMETHEE II  [objectif du projet]        '
             'Pdelta : description')
    ax.text(6.0, 1.9, probs, ha='center', fontsize=16, va='center')
    ax.text(6.0, 0.95, 'Notre objectif Pgamma (rangement complet) justifie '
            'PROMETHEE II plutot qu\'ELECTRE.', ha='center', fontsize=14,
            fontweight='bold', color='#0B0B0D')

    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8.6)
    ax.set_title('Carte conceptuelle des methodes MCDA : Approches US / FR et problematiques'
                 ,
                 fontsize=13, fontweight='bold')
    plt.tight_layout()
    plt.savefig(save_path, dpi=DPI, bbox_inches='tight')
    plt.close()
    print(f"  -> Carte conceptuelle sauvegardee : {save_path}")


def run_all_compensation():
    run_compensation_table()
    run_divergence()
    run_concept_map()


if __name__ == '__main__':
    import os
    os.makedirs('outputs', exist_ok=True)
    run_all_compensation()
