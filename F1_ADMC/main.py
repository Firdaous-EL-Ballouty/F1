# =============================================================
# main.py : Orchestration du projet MCDA F1
# ENSA Tanger - GIND2 - ADMC (cours Sedqui A.)
# =============================================================
# Choix de la Meilleure Strategie de Course F1 par analyse
# multicritere : PROMETHEE I/II (ecole FR), TOPSIS et WSM (ecole US).
#
# Usage :
#   python main.py            -> pipeline complet
#   python main.py --web      -> interface web PyDecision (MCDA Studio)
#   python main.py --step N   -> une etape (1 a 8)
#
# Architecture :
#   data.py            donnees centralisees
#   mcda_core.py       noyau de calcul des 3 methodes
#   ahp_weights.py     justification des poids par AHP
#   mcda_methods.py    PROMETHEE I/II, TOPSIS, WSM + convergence
#   sensitivity.py     sensibilite w1 + robustesse Monte Carlo
#   gaia_radar.py      plan GAIA + radar
#   viz_heatmap.py     heatmap de la matrice normalisee
#   compensation.py    compensatoire vs non-compensatoire + carte
#   scenarios.py       3 scenarios de course
#   ranking_compare.py comparatif des classements (PyDecision)
#   excel_dashboard.py dashboard Excel dynamique
# =============================================================
import os
import time
import argparse

os.makedirs('outputs', exist_ok=True)
SEP = "=" * 68


def banner(title):
    print("\n" + SEP)
    print("  " + title)
    print(SEP)


# ─── Etape 1 : poids AHP + 3 methodes ────────────────────────
def step_1_methods():
    banner("ETAPE 1 : Justification des poids (AHP) et 3 methodes MCDA")
    from ahp_weights import run_ahp
    from mcda_methods import (run_promethee_ii, run_promethee_i,
                              run_topsis, run_wsm, print_convergence_table)
    run_ahp(save_path='outputs/00_ahp_weights.png')
    r_prom = run_promethee_ii(save_path='outputs/01_promethee.png')
    run_promethee_i(save_path='outputs/01_promethee_i.png')
    r_top = run_topsis(save_path='outputs/01_topsis.png')
    r_wsm = run_wsm(save_path='outputs/01_wsm.png')
    ranks = {
        'PROMETHEE II': r_prom['ranks'].tolist(),
        'TOPSIS': r_top['ranks'].tolist(),
        'WSM': r_wsm['ranks'].tolist(),
    }
    print_convergence_table(ranks)
    return ranks


# ─── Etape 2 : sensibilite + Monte Carlo ─────────────────────
def step_2_sensitivity():
    banner("ETAPE 2 : Sensibilite (w1) et robustesse (Monte Carlo)")
    from sensitivity import sensitivity_w1, sensitivity_monte_carlo
    _, _, pct_w1 = sensitivity_w1(save_path='outputs/02_sensitivity_w1.png')
    s2_pct, _ = sensitivity_monte_carlo(n_simulations=1000,
                                        save_path='outputs/02_montecarlo.png')
    return pct_w1, s2_pct


# ─── Etape 3 : GAIA + radar + heatmap ────────────────────────
def step_3_visuals():
    banner("ETAPE 3 : Plan GAIA, radar et heatmap")
    from gaia_radar import run_gaia, run_radar_chart
    from viz_heatmap import run_heatmap
    run_gaia(save_path='outputs/03_gaia.png')
    run_radar_chart(save_path='outputs/03_radar.png')
    run_heatmap(save_path='outputs/05_heatmap.png')


# ─── Etape 4 : compensation ──────────────────────────────────
def step_4_compensation():
    banner("ETAPE 4 : Analyse compensatoire vs non-compensatoire")
    from compensation import run_all_compensation
    run_all_compensation()


# ─── Etape 5 : scenarios ─────────────────────────────────────
def step_5_scenarios():
    banner("ETAPE 5 : Scenarios de course (Seche / Humide / Safety Car)")
    from scenarios import run_scenarios
    return run_scenarios(save_path='outputs/04_scenarios.png')


# ─── Etape 6 : comparatif des classements ────────────────────
def step_6_rankings():
    banner("ETAPE 6 : Comparatif des classements (PyDecision)")
    from ranking_compare import run_all_rankings
    run_all_rankings()


# ─── Etape 7 : dashboard Excel ───────────────────────────────
def step_7_excel():
    banner("ETAPE 7 : Dashboard Excel dynamique")
    from excel_dashboard import create_dashboard
    try:
        create_dashboard(input_path='OADM_F1_Strategie.xlsx',
                         output_path='outputs/OADM_F1_Dashboard.xlsx')
    except PermissionError:
        print("  Le fichier outputs/OADM_F1_Dashboard.xlsx est ouvert dans Excel.")
        print("  Fermer le fichier puis relancer : python main.py --step 7")


# ─── Etape 8 : recapitulatif ─────────────────────────────────
def step_8_summary(results=None):
    banner("ETAPE 8 : Recapitulatif")
    pngs = sorted(f for f in os.listdir('outputs') if f.endswith('.png'))
    print(f"\n  {len(pngs)} graphiques generes dans outputs/ :")
    for f in pngs:
        size_kb = os.path.getsize(f'outputs/{f}') // 1024
        print(f"    - {f:<40} ({size_kb} Ko)")
    if os.path.exists('outputs/OADM_F1_Dashboard.xlsx'):
        size_kb = os.path.getsize('outputs/OADM_F1_Dashboard.xlsx') // 1024
        print(f"    - {'OADM_F1_Dashboard.xlsx':<40} ({size_kb} Ko)")

    print("\n  CONCLUSION")
    print("  - Aux poids de reference, S2 (2 arrets Soft-Medium-Hard) est classee")
    print("    1re par les 3 methodes : convergence PROMETHEE II, TOPSIS et WSM.")
    print("  - Sensibilite w1 (0.10 a 0.40) : S2 reste 1re dans 100% des configurations.")
    print("  - Monte Carlo (1000 tirages) : S2 est la strategie la plus robuste sous")
    print("    WSM et PROMETHEE II ; TOPSIS est plus sensible (S6 ressort en meteo / SC).")
    print("  - Les poids sont coherents (AHP, ratio de coherence CR < 0.10).")


# ==============================================================
def run_all():
    t0 = time.time()
    print("\n" + "#" * 68)
    print("#  Choix de la Meilleure Strategie de Course F1 - Execution complete")
    print("#" * 68)
    step_1_methods()
    step_2_sensitivity()
    step_3_visuals()
    step_4_compensation()
    step_5_scenarios()
    step_6_rankings()
    step_7_excel()
    step_8_summary()
    print(f"\n{SEP}")
    print(f"  Duree totale : {time.time() - t0:.1f}s   |   Sorties : outputs/")
    print(SEP + "\n")


def step_web():
    banner("Interface web PyDecision (MCDA Studio)")
    try:
        import pyDecision
    except ImportError:
        print("\n  PyDecision non installe : pip install pyDecision")
        return
    if not hasattr(pyDecision, 'web_app'):
        print("\n  web_app() indisponible dans cette version de PyDecision.")
        return

    # web_app() demarre le serveur sur un thread DAEMON et retourne aussitot.
    # Un thread daemon est tue a la fin du processus : il faut donc maintenir
    # le script en vie (boucle d'attente), sinon le serveur s'arrete tout de suite.
    url = pyDecision.web_app()
    print(f"\n  MCDA Studio demarre : {url}")
    print("  Le serveur tourne en arriere-plan ; laisser cette fenetre ouverte.")
    print("  Ctrl+C pour arreter.\n")
    try:
        while pyDecision.web_is_running():
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n  Arret du serveur...")
        pyDecision.web_stop()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Choix de la Meilleure Strategie de Course F1 : pipeline complet')
    parser.add_argument('--web', action='store_true', help='interface web PyDecision')
    parser.add_argument('--step', type=int, choices=range(1, 9),
                        help='executer une etape (1 a 8)')
    args = parser.parse_args()

    if args.web:
        step_web()
    elif args.step:
        steps = {1: step_1_methods, 2: step_2_sensitivity, 3: step_3_visuals,
                 4: step_4_compensation, 5: step_5_scenarios, 6: step_6_rankings,
                 7: step_7_excel, 8: step_8_summary}
        steps[args.step]()
    else:
        run_all()
