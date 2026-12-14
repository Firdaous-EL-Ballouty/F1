# =============================================================
# uml_diagrams.py : Diagrammes UML du projet (activite, cas
# d'utilisation, composants). Palette Asphalte Cyan, 300 dpi.
# Projet : Choix de la Meilleure Strategie de Course F1
# =============================================================
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Ellipse, FancyArrowPatch, Circle
import os

os.makedirs('outputs', exist_ok=True)
DPI = 300

NAVY = '#0B0B0D'    # H1
CYAN = '#E10600'    # H2
BLUEG = '#1A1A1A'   # H3
LIGHT = '#FDECEC'   # fond clair
GREEN = '#E10600'
GREENBG = '#FDE7E7'
GRAY = '#4D4D4D'


def _box(ax, x, y, w, h, text, fc=LIGHT, ec=CYAN, tc=NAVY, fs=11, bold=True, rounded=True):
    style = 'round,pad=0.02,rounding_size=0.12' if rounded else 'square,pad=0.02'
    box = FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle=style,
                         facecolor=fc, edgecolor=ec, linewidth=2, zorder=3)
    ax.add_patch(box)
    ax.text(x, y, text, ha='center', va='center', fontsize=fs,
            fontweight='bold' if bold else 'normal', color=tc, zorder=4)


def _arrow(ax, p1, p2, color=NAVY, style='-|>', dashed=False, lw=2):
    ar = FancyArrowPatch(p1, p2, arrowstyle=style, mutation_scale=16,
                         color=color, lw=lw, zorder=2,
                         linestyle='--' if dashed else '-',
                         shrinkA=2, shrinkB=2)
    ax.add_patch(ar)


# ==============================================================
# 1 - DIAGRAMME D'ACTIVITE
# ==============================================================
def diagramme_activite(save_path='outputs/07_uml_activite.png'):
    fig, ax = plt.subplots(figsize=(9.5, 13))
    ax.set_xlim(0, 10); ax.set_ylim(0, 14.2); ax.axis('off')

    # Noeud initial
    ax.add_patch(Circle((5, 13.7), 0.18, color=NAVY, zorder=4))

    _box(ax, 5, 12.8, 5.6, 0.8, 'Donnees du probleme\n(matrice 6 x 7, poids, sens des criteres)', fs=10.5)
    _box(ax, 5, 11.7, 5.6, 0.8, 'Normalisation\n(min-max et vectorielle)', fs=10.5)
    _box(ax, 5, 10.6, 5.6, 0.8, 'Ponderation par AHP\n(ratio de coherence CR < 0,10)', fs=10.5)

    # Barre de fork
    ax.add_patch(Rectangle((1.6, 9.75), 6.8, 0.12, color=NAVY, zorder=4))
    ax.text(8.7, 9.8, 'fork', ha='left', va='center', fontsize=9, color=GRAY, style='italic')

    # 3 methodes en parallele
    _box(ax, 2.2, 8.7, 2.5, 0.95, 'PROMETHEE II\n(flux nets phi)', fc=GREENBG, ec=GREEN, tc=GREEN, fs=10)
    _box(ax, 5.0, 8.7, 2.5, 0.95, 'TOPSIS\n(scores Ci*)', fc=LIGHT, ec=CYAN, fs=10)
    _box(ax, 7.8, 8.7, 2.5, 0.95, 'WSM\n(scores V(a))', fc=LIGHT, ec=BLUEG, tc=BLUEG, fs=10)

    # Barre de join
    ax.add_patch(Rectangle((1.6, 7.55), 6.8, 0.12, color=NAVY, zorder=4))
    ax.text(8.7, 7.6, 'join', ha='left', va='center', fontsize=9, color=GRAY, style='italic')

    _box(ax, 5, 6.6, 6.0, 0.8, 'Convergence et analyse compensatoire\n(tableau de convergence, divergence)', fs=10.5)

    # Decision
    dia = plt.Polygon([(5, 5.9), (6.7, 5.1), (5, 4.3), (3.3, 5.1)],
                      closed=True, facecolor='#F5F5F5', edgecolor=CYAN, linewidth=2, zorder=3)
    ax.add_patch(dia)
    ax.text(5, 5.1, 'Convergence\nconfirmee ?', ha='center', va='center', fontsize=10, fontweight='bold', color=NAVY, zorder=4)

    _box(ax, 5, 3.4, 6.0, 0.85, "Analyse de robustesse\n(sensibilite w1, Monte Carlo, scenarios)", fs=10.5)

    # Decision robustesse
    dia2 = plt.Polygon([(5, 2.75), (6.7, 2.0), (5, 1.25), (3.3, 2.0)],
                       closed=True, facecolor='#F5F5F5', edgecolor=CYAN, linewidth=2, zorder=3)
    ax.add_patch(dia2)
    ax.text(5, 2.0, 'S2 robuste ?', ha='center', va='center', fontsize=10, fontweight='bold', color=NAVY, zorder=4)

    _box(ax, 5, 0.75, 4.4, 0.7, 'Recommander S2', fc=GREENBG, ec=GREEN, tc=GREEN, fs=11)
    _box(ax, 8.7, 2.0, 2.2, 0.7, 'Reexaminer\n(scenario)', fc='#FDECEA', ec='#C0392B', tc='#C0392B', fs=9)

    # Noeud final
    ax.add_patch(Circle((5, 0.2), 0.17, fill=False, edgecolor=NAVY, linewidth=2, zorder=4))
    ax.add_patch(Circle((5, 0.2), 0.09, color=NAVY, zorder=5))

    # Fleches verticales
    _arrow(ax, (5, 13.52), (5, 13.2))
    _arrow(ax, (5, 12.4), (5, 12.1))
    _arrow(ax, (5, 11.3), (5, 11.0))
    _arrow(ax, (5, 10.2), (5, 9.87))
    for xm in (2.2, 5.0, 7.8):
        _arrow(ax, (xm, 9.75), (xm, 9.18))
        _arrow(ax, (xm, 8.22), (xm, 7.67))
    _arrow(ax, (5, 7.55), (5, 7.0))
    _arrow(ax, (5, 6.2), (5, 5.9))
    _arrow(ax, (5, 4.3), (5, 3.83))
    ax.text(5.15, 4.1, 'oui', fontsize=9, color=GREEN, fontweight='bold')
    _arrow(ax, (5, 2.95), (5, 2.75))
    _arrow(ax, (5, 1.25), (5, 1.1))
    ax.text(5.15, 1.2, 'oui', fontsize=9, color=GREEN, fontweight='bold')
    _arrow(ax, (6.7, 2.0), (7.6, 2.0), color='#C0392B')
    ax.text(6.85, 2.18, 'non', fontsize=9, color='#C0392B', fontweight='bold')
    _arrow(ax, (5, 0.4), (5, 0.4))
    _arrow(ax, (5, 0.55), (5, 0.37))

    ax.set_title("Diagramme d'activite : demarche d'aide a la decision multicritere",
                 fontsize=14, fontweight='bold', color=NAVY, pad=14)
    plt.tight_layout()
    plt.savefig(save_path, dpi=DPI, bbox_inches='tight', facecolor='white')
    plt.close()
    print('  -> sauvegarde :', save_path)


# ==============================================================
# 2 - DIAGRAMME DE CAS D'UTILISATION
# ==============================================================
def _actor(ax, x, y, label):
    ax.add_patch(Circle((x, y + 0.45), 0.16, fill=False, edgecolor=NAVY, linewidth=2, zorder=4))
    ax.plot([x, x], [y + 0.29, y - 0.25], color=NAVY, lw=2, zorder=4)
    ax.plot([x - 0.28, x + 0.28], [y + 0.12, y + 0.12], color=NAVY, lw=2, zorder=4)
    ax.plot([x, x - 0.24], [y - 0.25, y - 0.65], color=NAVY, lw=2, zorder=4)
    ax.plot([x, x + 0.24], [y - 0.25, y - 0.65], color=NAVY, lw=2, zorder=4)
    ax.text(x, y - 1.0, label, ha='center', va='center', fontsize=10.5, fontweight='bold', color=NAVY)


def _usecase(ax, x, y, label, w=3.0, h=0.95, fc=LIGHT, ec=CYAN, tc=NAVY):
    ax.add_patch(Ellipse((x, y), w, h, facecolor=fc, edgecolor=ec, linewidth=2, zorder=3))
    ax.text(x, y, label, ha='center', va='center', fontsize=9.5, fontweight='bold', color=tc, zorder=4)


def diagramme_cas_utilisation(save_path='outputs/07_uml_cas_utilisation.png'):
    fig, ax = plt.subplots(figsize=(13, 8.5))
    ax.set_xlim(0, 14); ax.set_ylim(0, 9.5); ax.axis('off')

    # Frontiere du systeme
    ax.add_patch(Rectangle((3.4, 0.7), 7.2, 8.0, fill=False, edgecolor=NAVY, linewidth=2.2, zorder=1))
    ax.text(7.0, 8.35, "Outil d'aide a la decision F1 (MCDA)", ha='center', va='center',
            fontsize=12, fontweight='bold', color=NAVY)

    ucs = [
        (7.0, 7.4, "Lancer l'analyse complete"),
        (7.0, 6.1, "Modifier les poids / le scenario"),
        (7.0, 4.8, "Consulter le tableau de bord"),
        (7.0, 3.5, "Lancer l'interface web"),
        (7.0, 2.2, "Exporter les resultats et figures"),
    ]
    for x, y, lbl in ucs:
        _usecase(ax, x, y, lbl, w=4.4)
    # cas inclus
    _usecase(ax, 9.6, 7.9, "Calculer les\n3 methodes", w=2.6, h=0.95, fc=GREENBG, ec=GREEN, tc=GREEN)
    _arrow(ax, (8.7, 7.5), (8.6, 7.85), color=GREEN, dashed=True)
    ax.text(8.5, 8.05, '<<include>>', fontsize=8, color=GREEN, style='italic')

    # Acteurs
    _actor(ax, 1.4, 6.2, 'Stratege /\ningenieur de piste')
    _actor(ax, 12.6, 4.0, 'Decideur')

    # Associations acteur - cas
    for y in (7.4, 6.1, 2.2):
        _arrow(ax, (1.9, 6.0), (4.8, y), color=GRAY, style='-', lw=1.5)
    for y in (6.1, 4.8, 3.5):
        _arrow(ax, (12.1, 4.0), (9.2, y), color=GRAY, style='-', lw=1.5)

    ax.set_title("Diagramme de cas d'utilisation de l'outil d'aide a la decision",
                 fontsize=14, fontweight='bold', color=NAVY, pad=14)
    plt.tight_layout()
    plt.savefig(save_path, dpi=DPI, bbox_inches='tight', facecolor='white')
    plt.close()
    print('  -> sauvegarde :', save_path)


# ==============================================================
# 3 - DIAGRAMME DE COMPOSANTS
# ==============================================================
def _component(ax, x, y, w, h, name, fc=LIGHT, ec=CYAN, tc=NAVY, fs=9.5):
    ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, facecolor=fc, edgecolor=ec, linewidth=2, zorder=3))
    # icone composant (deux petits onglets)
    for dy in (0.12, -0.22):
        ax.add_patch(Rectangle((x - w / 2 - 0.12, y + dy), 0.24, 0.14,
                               facecolor=fc, edgecolor=ec, linewidth=1.5, zorder=4))
    ax.text(x, y, name, ha='center', va='center', fontsize=fs, fontweight='bold', color=tc, zorder=5)


def diagramme_composants(save_path='outputs/07_uml_composants.png'):
    fig, ax = plt.subplots(figsize=(13.5, 9))
    ax.set_xlim(0, 15); ax.set_ylim(0, 10); ax.axis('off')

    # Composants externes (haut)
    _component(ax, 3.0, 9.0, 2.4, 0.8, 'PyDecision', fc='#F5F5F5', ec='#7A7A7A', tc='#4D4D4D')
    _component(ax, 7.5, 9.0, 2.4, 0.8, 'Excel / openpyxl', fc='#F5F5F5', ec='#7A7A7A', tc='#4D4D4D')
    _component(ax, 12.0, 9.0, 2.4, 0.8, 'Navigateur web', fc='#F5F5F5', ec='#7A7A7A', tc='#4D4D4D')

    # Orchestration
    _component(ax, 7.5, 7.4, 3.0, 0.8, 'main (orchestration)', fc=NAVY, ec=NAVY, tc='white')

    # Donnees et noyau
    _component(ax, 2.6, 5.7, 2.6, 0.8, 'data\n(donnees)', fc='#F2F2F2', ec=BLUEG)
    _component(ax, 7.5, 5.7, 2.8, 0.8, 'mcda_core\n(noyau de calcul)', fc=LIGHT, ec=CYAN)

    # Modules metier
    _component(ax, 2.6, 3.9, 2.8, 0.9, 'ahp_weights\nmcda_methods', fc=GREENBG, ec=GREEN, tc=GREEN, fs=9)
    _component(ax, 6.2, 3.9, 3.0, 0.9, 'sensitivity\nscenarios\ncompensation', fc=LIGHT, ec=CYAN, fs=9)
    _component(ax, 10.2, 3.9, 3.0, 0.9, 'gaia_radar\nviz_heatmap\nranking_compare', fc=LIGHT, ec=BLUEG, tc=BLUEG, fs=9)
    _component(ax, 13.0, 5.7, 2.6, 0.9, 'excel_dashboard', fc=LIGHT, ec=CYAN, fs=9)

    # Dependances (main -> modules)
    _arrow(ax, (7.5, 7.0), (7.5, 6.1), dashed=True)
    _arrow(ax, (6.3, 7.2), (3.0, 4.4), dashed=True)
    _arrow(ax, (7.5, 7.0), (6.4, 4.4), dashed=True)
    _arrow(ax, (8.7, 7.2), (10.0, 4.4), dashed=True)
    _arrow(ax, (8.9, 7.4), (12.6, 6.15), dashed=True)
    # modules -> mcda_core -> data
    _arrow(ax, (6.2, 4.35), (6.6, 5.3), color=CYAN, dashed=True)
    _arrow(ax, (10.2, 4.35), (8.4, 5.3), color=BLUEG, dashed=True)
    _arrow(ax, (3.0, 4.35), (6.2, 5.4), color=GREEN, dashed=True)
    _arrow(ax, (6.2, 5.5), (3.9, 5.6), color=CYAN, dashed=True)
    # methodes -> PyDecision
    _arrow(ax, (2.6, 4.35), (2.9, 8.6), color='#4D4D4D', dashed=True)
    # dashboard -> Excel
    _arrow(ax, (13.0, 6.15), (8.0, 8.6), color='#4D4D4D', dashed=True)
    # main -> PyDecision web -> navigateur
    _arrow(ax, (8.6, 7.7), (11.6, 8.6), color='#4D4D4D', dashed=True)

    ax.text(0.3, 1.4, 'Legende :', fontsize=10, fontweight='bold', color=NAVY)
    _arrow(ax, (1.7, 1.45), (2.7, 1.45), dashed=True)
    ax.text(2.9, 1.45, "dependance (<<use>>)", fontsize=9.5, va='center', color=GRAY)
    ax.add_patch(Rectangle((6.3, 1.2), 0.5, 0.4, facecolor='#F5F5F5', edgecolor='#7A7A7A', lw=1.5))
    ax.text(7.0, 1.4, 'composant externe', fontsize=9.5, va='center', color=GRAY)

    ax.set_title("Diagramme de composants : architecture logicielle du projet",
                 fontsize=14, fontweight='bold', color=NAVY, pad=14)
    plt.tight_layout()
    plt.savefig(save_path, dpi=DPI, bbox_inches='tight', facecolor='white')
    plt.close()
    print('  -> sauvegarde :', save_path)


if __name__ == '__main__':
    diagramme_activite()
    diagramme_cas_utilisation()
    diagramme_composants()
    print('Diagrammes UML generes.')
