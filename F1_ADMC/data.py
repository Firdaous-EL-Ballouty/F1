# =============================================================
# data.py : Donnees centralisees du projet
# Choix de la Meilleure Strategie de Course F1
# ENSA Tanger - GIND2 - ADMC
# =============================================================
# Matrice d'evaluation (actions x criteres), poids et sens des
# criteres. Source unique de verite pour tous les modules.
# =============================================================
import sys
import numpy as np

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

# ─── Matrice de performance (6 alternatives × 7 critères) ────
# Lignes : S1, S2, S3, S4, S5, S6
# Colonnes: C1, C2, C3, C4, C5, C6, C7
dataset = np.array([
    [5580, 1, 3, 5, 2,  7, 8],   # S1 : 1 arrêt M→H
    [5545, 2, 4, 3, 3,  9, 9],   # S2 : 2 arrêts S→M→H  ← meilleure
    [5570, 1, 5, 7, 2,  5, 6],   # S3 : 1 arrêt S→H
    [5590, 2, 6, 3, 4,  8, 7],   # S4 : 2 arrêts S→S→M
    [5565, 3, 7, 2, 5, 10, 5],   # S5 : 3 arrêts S→S→S→M opportuniste
    [5610, 1, 2, 6, 1,  4, 9],   # S6 : 1 arrêt M→M conservateur
], dtype=float)

# ─── Noms des alternatives ────────────────────────────────────
alternatives = [
    'S1 (M→H)',
    'S2 (S→M→H)',
    'S3 (S→H)',
    'S4 (S→S→M)',
    'S5 (S→S→S→M)',
    'S6 (M→M)',
]

alternatives_full = [
    'S1 : 1 arrêt Medium→Hard',
    'S2 : 2 arrêts Soft→Medium→Hard',
    'S3 : 1 arrêt Soft→Hard (agressif)',
    'S4 : 2 arrêts Soft→Soft→Medium',
    'S5 : 3 arrêts Safety Car (S→S→S→M)',
    'S6 : 1 arrêt Medium→Medium (conservateur)',
]

# ─── Noms des critères ────────────────────────────────────────
criteria = ['C1:Temps', 'C2:Arrêts', 'C3:SC Risk',
            'C4:Usure', 'C5:Météo', 'C6:Flexibilité', 'C7:Fiabilité']

criteria_full = [
    'C1 : Temps total estimé (s)',
    'C2 : Nombre d\'arrêts au stand',
    'C3 : Risque Safety Car (0-10)',
    'C4 : Usure pneumatiques (0-10)',
    'C5 : Exposition météo (0-10)',
    'C6 : Flexibilité tactique (0-10)',
    'C7 : Fiabilité stratégie (0-10)',
]

# ─── Poids des critères (somme = 1) ──────────────────────────
weights = [0.25, 0.10, 0.15, 0.15, 0.10, 0.10, 0.15]

# ─── Type de critère ─────────────────────────────────────────
criterion_type = ['min', 'min', 'min', 'min', 'min', 'max', 'max']

# ─── Résultats attendus (validés par Excel) ───────────────────
# PROMETHEE II : S2(0.460) > S1(0.120) > S6(-0.010) > S5(-0.100) > S3(-0.180) > S4(-0.290)
# TOPSIS       : S2(0.6531) > S1(0.6511) > S6(0.6185) > S4(0.4770) > S3(0.4344) > S5(0.4242)
# WSM          : S2(0.7933) > S1(0.6329) > S6(0.530) > S4(0.4436) > S3(0.4430) > S5(0.4231)

if __name__ == '__main__':
    print("Matrice de performance:")
    print(f"{'':15}", end='')
    for c in criteria: print(f"{c:>14}", end='')
    print()
    for i, alt in enumerate(alternatives):
        print(f"{alt:15}", end='')
        for val in dataset[i]: print(f"{val:>14.1f}", end='')
        print()
    print(f"\nPoids: {weights}")
    print(f"Types: {criterion_type}")
