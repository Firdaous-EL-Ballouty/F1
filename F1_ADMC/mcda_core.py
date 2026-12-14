# =============================================================
# mcda_core.py : Noyau de calcul MCDA (3 methodes)
# Projet : Choix de la Meilleure Strategie de Course F1
# ENSA Tanger - GIND2 - ADMC
# =============================================================
#   Approche US (critere unique de synthese, compensatoire) :
#       WSM (somme ponderee) et TOPSIS (proximite a l'ideal).
#   Approche FR (surclassement de synthese, compensation tres
#       partielle) : PROMETHEE II (flux nets, critere usuel Type I).
# Ce module centralise les fonctions de calcul reutilisees par
# les analyses de sensibilite, les scenarios et les graphiques,
# afin d'eviter toute duplication.
# =============================================================
import numpy as np

# ─── Normalisations ───
def minmax_matrix(dataset, criterion_type):
    """Normalisation min-max orientee : 0 = pire, 1 = meilleur.

    MIN : r = (max - g) / (max - min)   |   MAX : r = (g - min) / (max - min)
    Utilisee par WSM et par le radar / la heatmap.
    """
    dataset = np.asarray(dataset, dtype=float)
    norm = np.zeros_like(dataset)
    for j in range(dataset.shape[1]):
        col = dataset[:, j]
        mn, mx = col.min(), col.max()
        if mx == mn:
            norm[:, j] = 1.0
        elif criterion_type[j] == 'min':
            norm[:, j] = (mx - col) / (mx - mn)
        else:
            norm[:, j] = (col - mn) / (mx - mn)
    return norm


def vector_norm(dataset):
    """Normalisation vectorielle r_ij = g_ij / racine(somme g_ij^2).

    C'est la normalisation propre a TOPSIS.
    """
    dataset = np.asarray(dataset, dtype=float)
    denom = np.sqrt((dataset ** 2).sum(axis=0))
    denom[denom == 0] = 1.0
    return dataset / denom


# ─── Conversion scores -> rangs ──────────────────────────────
def scores_to_ranks(scores):
    """Rang 1 = meilleur (score le plus eleve)."""
    scores = np.asarray(scores, dtype=float)
    return np.argsort(np.argsort(-scores)) + 1


# ─── WSM (Weighted Sum Model, ecole US, compensatoire) ───────
def wsm_scores(dataset, weights, criterion_type):
    """V(a) = somme_j w_j * r_ij  avec r normalise min-max."""
    norm = minmax_matrix(dataset, criterion_type)
    return norm @ np.asarray(weights, dtype=float)


# ─── TOPSIS (ecole US, compensatoire) ────────────────────────
def topsis_scores(dataset, weights, criterion_type):
    """Score de proximite Ci* = D- / (D+ + D-).

    A+ = solution ideale (Anti-Nadir), A- = solution anti-ideale
    (point de Nadir). Implementation vectorielle alignee sur la
    sortie de pyDecision.algorithm.topsis_method.
    """
    dataset = np.asarray(dataset, dtype=float)
    v = vector_norm(dataset) * np.asarray(weights, dtype=float)
    n_crit = dataset.shape[1]
    a_plus = np.zeros(n_crit)
    a_minus = np.zeros(n_crit)
    for j, ctype in enumerate(criterion_type):
        if ctype == 'min':
            a_plus[j], a_minus[j] = v[:, j].min(), v[:, j].max()
        else:
            a_plus[j], a_minus[j] = v[:, j].max(), v[:, j].min()
    d_plus = np.sqrt(((v - a_plus) ** 2).sum(axis=1))
    d_minus = np.sqrt(((v - a_minus) ** 2).sum(axis=1))
    denom = d_plus + d_minus
    denom[denom == 0] = 1.0
    return d_minus / denom


# ─── PROMETHEE (ecole FR, surclassement) ─────────────────────
def promethee_flows(dataset, weights, criterion_type):
    """Flux de surclassement avec critere usuel Type I.

    Pj(a,b) = 1 si a devance b sur le critere j, 0 sinon.
    pi(a,b) = somme_j w_j * Pj(a,b)          (indice de preference)
    phi_plus(a)  = moyenne_x pi(a,x)         (flux sortant = puissance)
    phi_minus(a) = moyenne_x pi(x,a)         (flux entrant  = faiblesse)
    phi_net(a)   = phi_plus(a) - phi_minus(a)
    """
    dataset = np.asarray(dataset, dtype=float)
    weights = np.asarray(weights, dtype=float)
    n = dataset.shape[0]
    pref = np.zeros((n, n))
    for a in range(n):
        for b in range(n):
            if a == b:
                continue
            pi = 0.0
            for j, (wj, ct) in enumerate(zip(weights, criterion_type)):
                da = dataset[a, j] - dataset[b, j]
                if ct == 'min':
                    da = -da
                if da > 0:
                    pi += wj
            pref[a, b] = pi
    phi_plus = pref.sum(axis=1) / (n - 1)
    phi_minus = pref.sum(axis=0) / (n - 1)
    return phi_plus, phi_minus, phi_plus - phi_minus


# ─── Agregat : les 3 methodes en une fois ────────────────────
def all_three_ranks(dataset, weights, criterion_type):
    """Retourne les rangs des 3 methodes du projet pour un vecteur de poids.

    Brique de base des analyses de sensibilite, Monte Carlo et scenarios.
    """
    wsm = wsm_scores(dataset, weights, criterion_type)
    top = topsis_scores(dataset, weights, criterion_type)
    _, _, phi = promethee_flows(dataset, weights, criterion_type)
    return {
        'PROMETHEE II': scores_to_ranks(phi),
        'TOPSIS': scores_to_ranks(top),
        'WSM': scores_to_ranks(wsm),
    }
