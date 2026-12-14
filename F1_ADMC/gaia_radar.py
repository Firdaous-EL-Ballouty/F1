# =============================================================
# gaia_radar.py : Plan GAIA + Radar Chart
# Projet : Choix de la Meilleure Strategie de Course F1
# ENSA Tanger - GIND2 - ADMC
# =============================================================
#   GAIA (Geometrical Analysis for Interactive Aid) est le complement
#   visuel de PROMETHEE (ecole FR). Projection ACP/SVD du tableau des
#   flux nets unicriteres sur un plan 2D :
#     - points  = strategies (actions),
#     - fleches = criteres (direction de preference),
#     - axe pi  = direction du decideur (vecteur des poids),
#     - EV (delta) = inertie expliquee = qualite de la projection.
#   Radar : pour rester lisible, les 6 strategies sont reparties en
#   sous-groupes (Top 3, rangs 4 a 6) plus un focus sur S2.
# =============================================================
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os

from data import dataset, alternatives, criteria, weights, criterion_type

os.makedirs('outputs', exist_ok=True)
DPI = 300

COLORS = ['#1A1A1A', '#E10600', '#7A7A7A', '#A1121F', '#4D4D4D', '#D64541']
MARKERS = ['o', 's', '^', 'D', 'v', 'P']
# Regroupements selon le classement final (convergence des 3 methodes)
TOP3 = [1, 0, 5]      # S2, S1, S6
BOTTOM3 = [3, 2, 4]   # S4, S3, S5
S2 = 1


# ==============================================================
# SECTION 1 : GAIA officiel (PyDecision)
# ==============================================================
def run_gaia(save_path='outputs/03_gaia.png'):
    """Biplot GAIA officiel via pyDecision.algorithm.promethee_gaia.

    PyDecision etiquette les actions a1..a6 et les criteres g1..g7 ; on
    ajoute une legende de correspondance et le titre pour la lisibilite.
    Repli sur la version ACP nommee si PyDecision est indisponible.
    """
    try:
        from pyDecision.algorithm import promethee_gaia

        dataset_p = dataset.copy()
        for j, ctype in enumerate(criterion_type):
            if ctype == 'min':
                dataset_p[:, j] *= -1
        n = len(weights)
        promethee_gaia(dataset_p, W=weights,
                       Q=[0.0] * n, S=[0.0] * n, P=[0.0] * n, F=['t1'] * n,
                       size_x=13, size_y=11)

        fig = plt.gcf()
        ax = plt.gca()
        ax.set_title('Plan GAIA officiel (PyDecision) : complement de PROMETHEE\n'
                     'Ecole FR (surclassement) - projection 2D',
                     fontsize=13, fontweight='bold')
        map_alt = "   ".join(f"a{i + 1}={alternatives[i].split(' ')[0]}"
                             for i in range(len(alternatives)))
        map_crit = "   ".join(f"g{j + 1}={criteria[j].split(':')[0]}"
                              for j in range(len(criteria)))
        fig.text(0.5, 0.012,
                 "Actions :  " + map_alt + "\nCriteres :  " + map_crit +
                 "\n+ = solution ideale (Anti-Nadir)   - = anti-ideale (Nadir)   "
                 "EV (axe x) = inertie expliquee = qualite delta\n"
                 "Note : des etiquettes proches (g1/g6) signalent des criteres "
                 "qui se projettent au meme endroit (criteres correles)",
                 ha='center', fontsize=9,
                 bbox=dict(boxstyle='round', facecolor='#F2F2F2', alpha=0.9))
        fig.subplots_adjust(bottom=0.18)
        fig.savefig(save_path, dpi=DPI, bbox_inches='tight')
        plt.close(fig)
        print(f"  -> GAIA officiel sauvegarde : {save_path}")

    except Exception as e:
        print(f"  GAIA PyDecision indisponible ({type(e).__name__}). Version ACP nommee.")

    _gaia_labeled(save_path.replace('.png', '_labeled.png'))


def _gaia_labeled(save_path='outputs/03_gaia_labeled.png'):
    """GAIA nomme via ACP : memes principes, etiquettes explicites.

    Mise en page contenue : projections normalisees, axe pi ramene dans
    le cadre, etiquettes de criteres en codes courts (C1..C7) pour eviter
    les chevauchements.
    """
    n_alt, n_crit = dataset.shape
    U = np.zeros((n_alt, n_crit))
    for j in range(n_crit):
        for a in range(n_alt):
            phi_p = phi_m = 0.0
            for b in range(n_alt):
                if a == b:
                    continue
                da = dataset[a, j] - dataset[b, j]
                if criterion_type[j] == 'min':
                    da = -da
                phi_p += (1.0 if da > 0 else 0.0) / (n_alt - 1)
                phi_m += (1.0 if -da > 0 else 0.0) / (n_alt - 1)
            U[a, j] = phi_p - phi_m

    U_c = U - U.mean(axis=0)
    C = U_c.T @ U_c / (n_alt - 1)
    eigvals, eigvecs = np.linalg.eigh(C)
    idx = np.argsort(eigvals)[::-1]
    eigvals, eigvecs = eigvals[idx], eigvecs[:, idx]
    V = eigvecs[:, :2]

    alt_proj = U_c @ V
    crit_proj = V.copy()
    pct = eigvals[:2] / eigvals.sum() * 100
    delta = pct.sum()

    # ── Normalisation pour une mise en page contenue ─────────
    r_alt = np.abs(alt_proj).max() + 1e-12
    alt_n = alt_proj / r_alt                      # points dans ~[-1, 1]
    r_crit = np.abs(crit_proj).max() + 1e-12
    crit_n = crit_proj / r_crit * 0.85            # fleches dans ~[-0.85, 0.85]

    w_vec = np.array(weights)
    dec = w_vec @ crit_proj
    dec = dec / (np.linalg.norm(dec) + 1e-12) * 0.95   # axe pi de longueur 0.95

    LIM = 1.45
    fig, ax = plt.subplots(figsize=(10, 9.5))
    ax.set_aspect('equal')

    # Criteres (fleches + code court)
    short = [c.split(':')[0] for c in criteria]
    for j in range(n_crit):
        cx, cy = crit_n[j]
        ax.annotate('', xy=(cx, cy), xytext=(0, 0),
                    arrowprops=dict(arrowstyle='->', color='#E10600', lw=1.8))
        lx, ly = cx * 1.16, cy * 1.16
        ax.text(lx, ly, short[j], fontsize=10, color='#1A1A1A', fontweight='bold',
                ha='center', va='center',
                bbox=dict(boxstyle='round,pad=0.15', facecolor='white',
                          edgecolor='#1A1A1A', alpha=0.85))

    # Axe de decision pi (contenu dans le cadre)
    ax.annotate('', xy=(dec[0], dec[1]), xytext=(0, 0),
                arrowprops=dict(arrowstyle='->', color='black', lw=2.6))
    ax.text(dec[0] * 1.12, dec[1] * 1.12, 'axe pi\n(decision)', fontsize=10,
            fontweight='bold', ha='center', va='center')

    # Strategies
    for i in range(n_alt):
        ax.scatter(alt_n[i, 0], alt_n[i, 1], color=COLORS[i], s=210,
                   marker=MARKERS[i], zorder=5, edgecolors='white', linewidth=1.6)
        ax.annotate(alternatives[i], (alt_n[i, 0], alt_n[i, 1]),
                    textcoords='offset points', xytext=(9, 6),
                    fontsize=10, fontweight='bold', color=COLORS[i])

    ax.axhline(0, color='gray', linewidth=0.6, alpha=0.5)
    ax.axvline(0, color='gray', linewidth=0.6, alpha=0.5)
    ax.set_xlim(-LIM, LIM)
    ax.set_ylim(-LIM, LIM)
    ax.set_xlabel(f'Axe 1 ({pct[0]:.1f}% variance)', fontsize=11)
    ax.set_ylabel(f'Axe 2 ({pct[1]:.1f}% variance)', fontsize=11)
    ax.set_title(f'Plan GAIA nomme : projection 2D (delta = {delta:.1f}% inertie)\n'
                 'Points = strategies | fleches rouges = criteres | fleche noire = axe pi',
                 fontsize=12.5, fontweight='bold', pad=14)
    ax.text(0.02, 0.98, f'Qualite de la projection : delta = {delta:.1f}%\n'
            '(> 60% acceptable, > 80% excellent)',
            transform=ax.transAxes, fontsize=9, va='top', ha='left',
            bbox=dict(boxstyle='round', facecolor='#F2F2F2', alpha=0.9))
    ax.grid(True, alpha=0.2)
    plt.tight_layout()
    plt.savefig(save_path, dpi=DPI, bbox_inches='tight')
    plt.close()
    print(f"  -> GAIA nomme (delta={delta:.1f}%) sauvegarde : {save_path}")
    return delta


# ==============================================================
# SECTION 2 : RADAR CHART (sous-groupes lisibles)
# ==============================================================
def run_radar_chart(save_path='outputs/03_radar.png'):
    """Produit des radars lisibles : Top 3, rangs 4 a 6, focus S2, panneaux.

    Scores normalises min-max (0 = pire, 1 = meilleur) pour comparer des
    criteres d'unites differentes. Cardinalisation et mise a l'echelle.
    """
    from mcda_core import minmax_matrix
    norm = minmax_matrix(dataset, criterion_type)
    n_crit = dataset.shape[1]
    angles = np.linspace(0, 2 * np.pi, n_crit, endpoint=False).tolist()
    angles += angles[:1]
    base = save_path.replace('.png', '')

    _radar_group(norm, angles, TOP3,
                 'Radar : Top 3 du classement (S2, S1, S6)\n'
                 'scores min-max normalises (100% = optimal sur le critere)',
                 base + '_top3.png')
    _radar_group(norm, angles, BOTTOM3,
                 'Radar : strategies des rangs 4 a 6 (S4, S3, S5)\n'
                 'scores min-max normalises (100% = optimal sur le critere)',
                 base + '_bottom3.png')
    _radar_focus(norm, angles, base + '_focusS2.png')
    _radar_panels(norm, angles, base + '_panels.png')
    return norm


def _style_polar(ax, angles, title):
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(criteria, size=10, fontweight='bold')
    ax.tick_params(axis='x', pad=14)
    ax.set_ylim(0, 1.08)
    ax.set_yticks([0.25, 0.5, 0.75, 1.0])
    ax.set_yticklabels(['25%', '50%', '75%', '100%'], size=8, color='#555555')
    ax.set_rlabel_position(90)
    ax.set_title(title, size=13, fontweight='bold', pad=26)
    ax.grid(True, alpha=0.35)


def _radar_group(norm, angles, indices, title, save_path):
    """Radar de 2 a 3 strategies, superposees mais lisibles."""
    fig, ax = plt.subplots(figsize=(9, 9), subplot_kw=dict(polar=True))
    for i in indices:
        vals = norm[i].tolist() + norm[i][:1].tolist()
        ax.plot(angles, vals, linewidth=2.8, color=COLORS[i], marker='o',
                markersize=6, label=alternatives[i])
        ax.fill(angles, vals, alpha=0.13, color=COLORS[i])
    _style_polar(ax, angles, title)
    ax.legend(loc='upper right', bbox_to_anchor=(1.30, 1.12), fontsize=10, framealpha=0.9)
    plt.tight_layout()
    plt.savefig(save_path, dpi=DPI, bbox_inches='tight')
    plt.close()
    print(f"  -> Radar sauvegarde : {save_path}")


def _radar_focus(norm, angles, save_path):
    """S2 mise en evidence contre le profil moyen des strategies."""
    avg = norm.mean(axis=0)
    fig, ax = plt.subplots(figsize=(9, 9), subplot_kw=dict(polar=True))

    vals_avg = avg.tolist() + avg[:1].tolist()
    ax.plot(angles, vals_avg, linewidth=2.2, color='#9E9E9E', linestyle='--',
            label='Profil moyen (6 strategies)')
    ax.fill(angles, vals_avg, alpha=0.10, color='#9E9E9E')

    vals_s2 = norm[S2].tolist() + norm[S2][:1].tolist()
    ax.plot(angles, vals_s2, linewidth=3.2, color=COLORS[S2], marker='o',
            markersize=7, label=alternatives[S2])
    ax.fill(angles, vals_s2, alpha=0.18, color=COLORS[S2])

    _style_polar(ax, angles,
                 'Radar focus : S2 vs profil moyen\n'
                 'S2 domine la moyenne sur la majorite des criteres')
    ax.legend(loc='upper right', bbox_to_anchor=(1.32, 1.12), fontsize=10, framealpha=0.9)
    plt.tight_layout()
    plt.savefig(save_path, dpi=DPI, bbox_inches='tight')
    plt.close()
    print(f"  -> Radar focus S2 sauvegarde : {save_path}")


def _radar_panels(norm, angles, save_path):
    """Profils individuels : 3 figures de 2 panneaux chacune (2 strategies)."""
    styles = ['-', '-', '--', '--', ':', ':']
    pairs = [(0, 1), (2, 3), (4, 5)]   # (S1,S2), (S3,S4), (S5,S6)
    base = save_path.replace('.png', '')
    for fig_idx, (a, b) in enumerate(pairs, start=1):
        fig, axes = plt.subplots(1, 2, figsize=(13, 6.8), subplot_kw=dict(polar=True))
        for ax, i in zip(axes, (a, b)):
            vals = norm[i].tolist() + norm[i][:1].tolist()
            ax.plot(angles, vals, linewidth=2.6, color=COLORS[i],
                    linestyle=styles[i], marker='o', markersize=6)
            ax.fill(angles, vals, alpha=0.15, color=COLORS[i])
            ax.set_xticks(angles[:-1])
            ax.set_xticklabels(criteria, size=9, fontweight='bold')
            ax.tick_params(axis='x', pad=12)
            ax.set_ylim(0, 1.08)
            ax.set_yticks([0.25, 0.5, 0.75, 1.0])
            ax.set_yticklabels(['25%', '50%', '75%', '100%'], size=8, color='#555555')
            ax.set_rlabel_position(90)
            ax.set_title(alternatives[i], size=13, fontweight='bold',
                         color=COLORS[i], pad=20)
            ax.grid(True, alpha=0.3)
        plt.suptitle(f'Radar : profils individuels ({fig_idx}/3)',
                     fontsize=14, fontweight='bold', y=1.04)
        plt.tight_layout(w_pad=4.0)
        out = f'{base}_{fig_idx}.png'
        plt.savefig(out, dpi=DPI, bbox_inches='tight')
        plt.close()
        print(f"  -> Radar panneaux sauvegarde : {out}")


if __name__ == '__main__':
    run_gaia()
    run_radar_chart()
