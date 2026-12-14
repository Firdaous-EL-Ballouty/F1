# Documentation technique : Choix de la Meilleure Strategie de Course F1

Projet d'aide a la decision multicritere (ADMC), ENSA Tanger, GIND2.
Methodes appliquees : PROMETHEE I et II (ecole francaise du surclassement),
TOPSIS et WSM (ecole americaine du critere unique de synthese), avec
justification des poids par AHP.

Ce document decrit chaque fichier Python du projet : son role, ses imports,
ses fonctions une par une, les choix techniques, les liens avec les autres
fichiers et les points d'attention. Il est concu pour qu'une personne qui n'a
pas ecrit le code puisse le comprendre, le modifier et le deboguer seule.

---

## 1. Vue d'ensemble de l'architecture

Le projet est organise en couches. Les fleches indiquent "importe / utilise".

```
                         data.py            mcda_core.py
                   (donnees centralisees)  (3 methodes, calcul pur)
                            |   \            /   |
        +-------------------+    \          /    +------------------+
        |          |        |     \        /     |        |         |
   ahp_weights  mcda_methods  sensitivity  scenarios  compensation  gaia_radar
        |          |            |            |            |          |  viz_heatmap
        |          |            |            |            |          |  ranking_compare
        +----------+------------+-----+------+------------+----------+
                                      |
                                   main.py
                         (orchestration des etapes 1 a 8)

   excel_dashboard.py  -> lit et augmente OADM_F1_Strategie.xlsx (openpyxl)
```

Principe de separation des responsabilites :

- `data.py` : source unique de verite (matrice d'evaluation, poids, sens).
- `mcda_core.py` : moteur de calcul des 3 methodes, sans effet de bord, sans
  graphique. Toute analyse qui rejoue les methodes (sensibilite, scenarios,
  Monte Carlo, divergence) passe par lui pour eviter la duplication.
- Les modules "metier" (mcda_methods, sensitivity, gaia_radar, viz_heatmap,
  compensation, scenarios, ranking_compare, ahp_weights) produisent les
  tableaux console et les figures (PNG 300 dpi).
- `excel_dashboard.py` : construit le tableau de bord Excel dynamique.
- `main.py` : enchaine les etapes et expose une interface en ligne de commande.

Flux de donnees type : `data.py` fournit la matrice et les poids ->
`mcda_core` calcule scores et rangs -> un module metier met en forme et trace ->
`main.py` declenche le tout.

---

## 2. Tableau recapitulatif des fichiers

| Fichier | Role | Depend de | Produit |
|---|---|---|---|
| `data.py` | Donnees du probleme | numpy | Variables partagees |
| `mcda_core.py` | Calcul des 3 methodes | numpy | Fonctions de calcul |
| `ahp_weights.py` | Justification des poids (AHP) | data, pyDecision | `00_ahp_weights.png` |
| `mcda_methods.py` | PROMETHEE I/II, TOPSIS, WSM | data, mcda_core, pyDecision | `01_*.png`, convergence |
| `sensitivity.py` | Sensibilite w1 + Monte Carlo | data, mcda_core | `02_*.png` |
| `gaia_radar.py` | Plan GAIA + radars | data, mcda_core, pyDecision | `03_*.png` |
| `viz_heatmap.py` | Heatmap normalisee | data, mcda_core | `05_heatmap.png` |
| `compensation.py` | Compensatoire vs non-compensatoire | data, mcda_core | `06_*.png` |
| `scenarios.py` | 3 scenarios de course | data, mcda_core | `04_scenarios.png` |
| `ranking_compare.py` | Comparatif des classements | data, mcda_core, pyDecision | `08_*.png` |
| `excel_dashboard.py` | Dashboard Excel dynamique | numpy, openpyxl | `OADM_F1_Dashboard.xlsx` |
| `main.py` | Orchestration + CLI | tous les modules | Pipeline complet |

---

## 3. Fiches techniques par fichier

### 3.1 `data.py`

Role
Source unique de verite du probleme de decision. Tous les autres modules
importent leurs donnees depuis ici, ce qui garantit la coherence : modifier
une valeur ici se propage partout.

Imports
- `sys` : pour `sys.stdout.reconfigure(encoding='utf-8')`. Sous Windows, la
  console par defaut (cp1252) ne sait pas afficher la fleche Unicode des noms
  de pneus (par exemple `S2 (S->M->H)` ecrit avec la vraie fleche). Sans cette
  ligne, tout `print` contenant un nom de strategie leve `UnicodeEncodeError`.
- `numpy` : la matrice d'evaluation est un `np.array` (calcul vectoriel).

Contenu (pas de fonction, que des donnees)
- `dataset` : `np.array` de forme (6, 7), type float. 6 lignes = strategies
  S1 a S6, 7 colonnes = criteres C1 a C7.
- `alternatives` : liste de 6 noms courts (avec la notation pneus a fleche).
- `alternatives_full` : liste de 6 libelles longs.
- `criteria` : liste de 7 codes courts (`'C1:Temps'`, ...), utilises sur les
  axes des graphiques.
- `criteria_full` : liste de 7 libelles longs avec unite.
- `weights` : liste de 7 poids, somme = 1 (`[0.25, 0.10, 0.15, 0.15, 0.10,
  0.10, 0.15]`).
- `criterion_type` : liste de 7 chaines `'min'` ou `'max'`. C1 a C5 sont a
  minimiser (temps, arrets, risque, usure, meteo), C6 et C7 a maximiser
  (flexibilite, fiabilite).
- Bloc `if __name__ == '__main__'` : affiche la matrice si on lance le fichier
  seul, pour verification rapide.

Choix techniques
- Centralisation : un seul endroit a modifier pour changer le probleme.
- Ordre des colonnes et de `criterion_type` strictement aligne : la colonne j
  de `dataset` correspond a `criterion_type[j]` et `weights[j]`. Tout decalage
  fausserait les 3 methodes.
- Les poids sont poses ici mais justifies par AHP dans `ahp_weights.py`.

Liens
- Importe par : tous les modules metier (`from data import ...`).
- N'importe aucun module du projet.

Points d'attention
- La somme des poids doit rester egale a 1 (sinon WSM et PROMETHEE sont biaises).
- Si on ajoute une strategie ou un critere, il faut mettre a jour `dataset`,
  les listes de noms, `weights` et `criterion_type` de facon coherente.
- La reconfiguration stdout est protegee par `try/except` : si elle echoue
  (flux deja encapsule), le programme continue.

---

### 3.2 `mcda_core.py`

Role
Moteur de calcul des 3 methodes du projet, ecrit en fonctions pures (entrees
-> sortie, sans graphique ni print). C'est la brique reutilisee par toutes les
analyses qui doivent rejouer les methodes avec des poids differents
(sensibilite, Monte Carlo, scenarios, divergence). Cela evite de reimplementer
WSM, TOPSIS ou PROMETHEE dans plusieurs fichiers.

Imports
- `numpy` uniquement. Le module ne depend ni de `data.py` ni de pyDecision :
  il recoit toujours `dataset`, `weights`, `criterion_type` en parametres, ce
  qui le rend testable et reutilisable avec n'importe quelles donnees.

Fonctions
- `minmax_matrix(dataset, criterion_type)`
  Recoit la matrice et le sens des criteres. Normalise chaque colonne en
  min-max oriente : 0 = pire, 1 = meilleur. Pour un critere `min`,
  `r = (max - g) / (max - min)` ; pour un critere `max`,
  `r = (g - min) / (max - min)`. Si la colonne est constante, renvoie 1.
  Retourne une matrice normalisee de meme forme. Utilisee par WSM, le radar et
  la heatmap.
- `vector_norm(dataset)`
  Normalisation vectorielle propre a TOPSIS : `r_ij = g_ij / racine(somme des
  g_ij^2)` par colonne. Protege la division par zero. Retourne la matrice
  normalisee.
- `scores_to_ranks(scores)`
  Convertit un vecteur de scores en rangs, rang 1 = meilleur (score le plus
  eleve). Implemente par `argsort(argsort(-scores)) + 1`. Retourne un vecteur
  de rangs entiers.
- `wsm_scores(dataset, weights, criterion_type)`
  Calcule le score WSM `V(a) = somme_j w_j * r_ij` avec `r` issu de
  `minmax_matrix`. Retourne le vecteur des scores (plus grand = meilleur).
- `topsis_scores(dataset, weights, criterion_type)`
  Calcule le score de proximite Ci* de TOPSIS. Etapes : normalisation
  vectorielle, ponderation par les poids, solution ideale A+ (Anti-Nadir) et
  anti-ideale A- (Nadir) par critere selon son sens, distances euclidiennes
  D+ et D-, puis `Ci* = D- / (D+ + D-)`. Retourne le vecteur Ci* dans [0, 1].
- `promethee_flows(dataset, weights, criterion_type)`
  Calcule les flux de surclassement avec le critere usuel de Type I :
  `Pj(a,b) = 1` si a devance b sur le critere j, 0 sinon ; indice de
  preference `pi(a,b) = somme_j w_j * Pj(a,b)` ; `phi_plus` (flux sortant =
  puissance), `phi_minus` (flux entrant = faiblesse), `phi_net = phi_plus -
  phi_minus`. Retourne le triplet `(phi_plus, phi_minus, phi_net)`.
- `all_three_ranks(dataset, weights, criterion_type)`
  Calcule en une fois les rangs des 3 methodes pour un vecteur de poids donne.
  Retourne un dictionnaire `{'PROMETHEE II': rangs, 'TOPSIS': rangs, 'WSM':
  rangs}`. C'est la fonction appelee en boucle par la sensibilite, le Monte
  Carlo et les scenarios.

Choix techniques
- TOPSIS est reimplemente en interne (vectorise) plutot que d'appeler
  pyDecision dans les boucles : c'est plus rapide pour 1000+ rejeux et le
  resultat a ete verifie identique a `pyDecision.topsis_method` (egalite a
  1e-6). pyDecision reste utilise pour la sortie "officielle" dans
  `mcda_methods.py`.
- PROMETHEE en Type I (critere usuel) : choix coherent avec le cours, adapte a
  des ecarts nets entre strategies, et ne demande aucun seuil.
- Fonctions pures : aucune dependance a `data.py`, ce qui permet de tester le
  module isolement.

Liens
- Importe par : `mcda_methods`, `sensitivity`, `scenarios`, `compensation`,
  `ranking_compare`, et `gaia_radar` / `viz_heatmap` (pour `minmax_matrix`).
- N'importe aucun module du projet.

Points d'attention
- `criterion_type` doit contenir exactement `'min'` ou `'max'` ; toute autre
  valeur serait traitee comme `max`.
- `promethee_flows` est en O(n^2 * m) (boucles imbriquees) : negligeable pour
  6 strategies, mais a vectoriser si le nombre d'alternatives devenait grand.

---

### 3.3 `ahp_weights.py`

Role
Justifier le vecteur de poids du projet par la methode AHP (Saaty), au lieu de
le poser arbitrairement. Construit une matrice de comparaison par paires des 7
criteres, en derive les poids par le vecteur propre principal, et valide la
coherence par le ratio de coherence CR.

Imports
- `numpy` : matrice de comparaison et calculs.
- `matplotlib` (backend `Agg`) et `matplotlib.pyplot` : tracer le graphique
  sans interface graphique (sauvegarde PNG).
- `os` : creer le dossier `outputs/`.
- `from data import criteria, weights as project_weights` : libelles d'axes et
  vecteur de poids du projet (pour comparer AHP vs projet).
- `from pyDecision.algorithm import ahp_method` (importe dans `run_ahp`) :
  calcule les poids et le CR a partir de la matrice de Saaty.

Contenu et fonctions
- `PAIRWISE` : matrice 7x7 de comparaison par paires sur l'echelle de Saaty
  (1 a 9 et reciproques), reciproque par construction (a_ji = 1 / a_ij).
- `run_ahp(save_path)`
  Appelle `ahp_method(PAIRWISE, wd='me')` (option `'me'` = vecteur propre
  maximal, la variante de Saaty). Affiche un tableau comparant les poids AHP et
  les poids du projet, ainsi que le CR. Appelle `_plot_ahp`.
  Retourne `(ahp_w, cr)` : le vecteur de poids derive et le ratio de coherence.
- `_plot_ahp(ahp_w, cr, save_path)`
  Trace un graphique a barres groupees (poids AHP vs poids projet) avec une
  annotation du CR. Sauvegarde en 300 dpi.

Choix techniques
- `wd='me'` (vecteur propre) plutot que la moyenne : c'est la methode de Saaty
  qui permet un vrai CR via lambda_max.
- La matrice a ete calibree pour reproduire le vecteur de poids du projet avec
  un CR de 0.016, bien inferieur au seuil de 0.10 : les poids sont donc
  coherents et reproductibles.
- L'indice aleatoire RI(n=7) = 1.32 est deja integre dans `ahp_method`.

Liens
- Appele par : `main.step_1_methods`.
- Utilise : `data`, `pyDecision`.

Points d'attention
- `ahp_method` retourne un tuple `(weights, rc)` : ne pas inverser l'ordre.
- Si on modifie `PAIRWISE`, verifier que le CR reste sous 0.10, sinon les
  jugements sont juges incoherents.
- La matrice doit rester reciproque (a_ji = 1 / a_ij), sinon le CR explose.

---

### 3.4 `mcda_methods.py`

Role
Produire les resultats "officiels" des methodes pour la presentation :
PROMETHEE II (rangement complet), PROMETHEE I (rangement partiel avec
incomparabilite), TOPSIS et WSM, plus le tableau de convergence des rangs.
C'est le module central des resultats.

Imports
- `numpy`, `matplotlib` (Agg), `matplotlib.pyplot`.
- `from data import dataset, alternatives, criteria, weights, criterion_type`.
- `import mcda_core as mc` : pour les calculs.
- `from pyDecision.algorithm import promethee_ii` et `topsis_method` (importes
  dans les fonctions) : sorties officielles des bibliotheques.
- Constante `DPI = 300` : resolution de toutes les figures.

Fonctions
- `run_promethee_ii(show_graph=False, save_path)`
  Calcule les flux via `mc.promethee_flows`, puis appelle aussi
  `pyDecision.promethee_ii` pour verification (les colonnes a minimiser sont
  multipliees par -1 car pyDecision travaille en maximisation). Affiche le
  tableau phi+/phi-/phi net/rang et appelle `_plot_promethee`.
  Retourne `{'phi_net', 'phi_plus', 'phi_minus', 'ranks'}`.
- `_plot_promethee(phi_net, ranks, save_path)`
  Trace le diagramme a barres horizontales des flux nets (vert si positif,
  rouge si negatif).
- `run_promethee_i(save_path)`
  Determine le preordre partiel a partir de `phi_plus` et `phi_minus` : deux
  strategies sont incomparables (relation R) si un flux favorise l'une et
  l'autre flux favorise l'autre. Affiche le tableau et la liste des paires
  incomparables, appelle `_plot_promethee_i`.
  Retourne `{'phi_plus', 'phi_minus', 'incomparables'}`.
- `_plot_promethee_i(phi_plus, phi_minus, incomparables, save_path)`
  Trace le plan (phi+, phi-) avec un connecteur en pointilles rouge pour
  chaque paire incomparable.
- `run_topsis(show_graph=False, save_path)`
  Appelle `pyDecision.topsis_method` (repli sur `mc.topsis_scores` si
  pyDecision est absent). Affiche le tableau Ci*/rang, appelle `_plot_scores`.
  Retourne `{'ci_star', 'ranks'}`.
- `run_wsm(save_path)`
  Calcule les scores via `mc.wsm_scores`. Affiche le tableau V(a)/rang, appelle
  `_plot_scores`. Retourne `{'scores', 'ranks'}`.
- `print_convergence_table(all_ranks)`
  Recoit un dictionnaire `{methode: liste de rangs}`. Calcule le rang moyen par
  strategie et le rang final (ordre du rang moyen). Affiche le tableau de
  convergence. Retourne le vecteur des rangs finaux.
- `_plot_scores(scores, ranks, title, xlabel, path, color)`
  Fonction de trace generique des scores (TOPSIS et WSM).

Choix techniques
- Double calcul PROMETHEE (interne + pyDecision) : le livrable demande l'usage
  de PyDecision, mais la decomposition phi+/phi- (utile pour PROMETHEE I et le
  graphique) n'est pas fournie par `promethee_ii`, d'ou le calcul interne en
  complement. Une verification `np.allclose` signale tout ecart.
- Inversion des colonnes `min` (multiplication par -1) avant l'appel pyDecision
  car `promethee_ii` suppose une maximisation.
- Repli automatique sur le calcul interne si pyDecision n'est pas installe.

Liens
- Appele par : `main.step_1_methods`.
- Utilise : `data`, `mcda_core`, `pyDecision`.

Points d'attention
- Compatibilite pyDecision : `promethee_ii` de la version installee attend les
  arguments `sort`, `topn`, `graph`, `verbose` (et pas `topk` ni `show_graph`).
  C'etait la cause du bug initial. Toute mise a jour de pyDecision doit etre
  reverifiee sur cette signature.
- `promethee_i` peut renvoyer "aucune incomparabilite" si le preordre est total
  sur ces donnees : c'est un resultat valide, pas un bug.

---

### 3.5 `sensitivity.py`

Role
Eprouver la robustesse de la decision face a la variation des poids, par deux
analyses : une sensibilite univariee sur w1 (poids du temps) et une robustesse
statistique Monte Carlo. Les 3 methodes sont rejouees a chaque configuration.

Imports
- `numpy`, `matplotlib` (Agg), `matplotlib.pyplot`.
- `from data import dataset, alternatives, weights, criterion_type`.
- `import mcda_core as mc`.
- Constantes : `DPI`, `METHODS` (les 3 methodes), `M_COLORS` (couleur par
  methode), `S2_INDEX = 1` (S2 est la 2e alternative).

Fonctions
- `_reweight(idx, new_val)`
  Fixe le poids d'indice `idx` a `new_val` et reponderise proportionnellement
  les autres pour que la somme reste 1. Retourne le nouveau vecteur de poids.
- `sensitivity_w1(n_points=31, save_path)`
  Fait varier w1 de 0.10 a 0.40 en `n_points` valeurs. Pour chaque valeur,
  appelle `mc.all_three_ranks` et releve le rang de S2 par methode. Trace le
  rang de S2 (3 courbes) et annote le pourcentage de configurations ou S2 reste
  1re. Retourne `(s2_rank, w1_range, pct_first)`.
- `sensitivity_monte_carlo(n_simulations=1000, save_path)`
  Tire `n_simulations` vecteurs de poids valides sur le simplexe (loi de
  Dirichlet, alpha = 1, donc uniforme). Pour chaque tirage, releve la strategie
  classee 1re par chaque methode. Trace deux panneaux (pourcentage de S2 1re
  par methode, et distribution des gagnants). Retourne `(s2_pct, win_counts)`.

Choix techniques
- Loi de Dirichlet(alpha=1) : echantillonnage uniforme sur le simplexe des
  poids positifs de somme 1, c'est la facon correcte de tirer des poids
  valides.
- Graine `np.random.default_rng(42)` : resultats reproductibles.
- 1000 tirages : conforme a la consigne, suffisant pour une estimation stable.

Liens
- Appele par : `main.step_2_sensitivity`.
- Utilise : `data`, `mcda_core`.

Points d'attention
- Le resultat est honnete et nuance : S2 est tres robuste sous WSM et
  PROMETHEE II mais plus sensible sous TOPSIS. Ne pas "lisser" ce constat.
- La graine fixe rend le pourcentage Monte Carlo deterministe ; le changer
  modifiera legerement les pourcentages.

---

### 3.6 `gaia_radar.py`

Role
Produire le plan GAIA (complement visuel de PROMETHEE) et les radars de profil.
Les radars sont volontairement decoupes en sous-groupes pour rester lisibles.

Imports
- `numpy`, `matplotlib` (Agg), `matplotlib.pyplot`, `os`.
- `from data import dataset, alternatives, criteria, weights, criterion_type`.
- `from pyDecision.algorithm import promethee_gaia` (dans `run_gaia`).
- `from mcda_core import minmax_matrix` (dans `run_radar_chart`).
- Constantes : `DPI`, `COLORS`, `MARKERS`, `TOP3 = [1, 0, 5]` (S2, S1, S6),
  `BOTTOM3 = [3, 2, 4]` (S4, S3, S5), `S2 = 1`.

Fonctions
- `run_gaia(save_path)`
  Appelle `pyDecision.promethee_gaia` (colonnes `min` inversees), recupere la
  figure courante via `plt.gcf()`, ajoute titre et legende de correspondance
  (a1=S1, g1=C1, ...), sauvegarde en 300 dpi. Appelle ensuite `_gaia_labeled`
  pour la version nommee. Pas de valeur de retour utile.
- `_gaia_labeled(save_path)`
  Construit le plan GAIA "nomme" par ACP : table unicritere des flux nets,
  centrage, decomposition propre (`np.linalg.eigh`), projection sur les 2
  premiers axes. Normalise les projections pour une mise en page contenue,
  trace points (strategies), fleches rouges (criteres en codes courts) et
  fleche noire (axe pi de decision). Retourne `delta` (inertie expliquee en %).
- `run_radar_chart(save_path)`
  Normalise la matrice (min-max), puis produit : un radar Top 3, un radar rangs
  4 a 6, un radar focus S2, et les panneaux individuels. Retourne la matrice
  normalisee.
- `_style_polar(ax, angles, title)`
  Factorise la mise en forme d'un axe polaire (labels de criteres, anneaux de
  pourcentage, titre).
- `_radar_group(norm, angles, indices, title, save_path)`
  Trace 2 a 3 strategies superposees sur un meme radar, avec legende.
- `_radar_focus(norm, angles, save_path)`
  Trace S2 en evidence contre le profil moyen des 6 strategies.
- `_radar_panels(norm, angles, save_path)`
  Produit 3 figures de 2 panneaux chacune (S1+S2, S3+S4, S5+S6), profils
  individuels.

Choix techniques
- Capture de la figure pyDecision : `promethee_gaia` cree sa propre figure et
  termine par `plt.show()` (sans effet avec le backend Agg) ; on recupere donc
  `plt.gcf()` pour la sauvegarder en haute resolution et y ajouter une legende.
- GAIA nomme par ACP : `np.linalg.eigh` sur la matrice de covariance des flux
  unicriteres, mise a l'echelle pour contenir tous les elements dans le cadre.
- Radars decoupes (2 a 3 courbes par figure) : un radar a 6 courbes est
  illisible ; le decoupage Top 3 / rangs 4 a 6 / focus garde la comparaison.

Liens
- Appele par : `main.step_3_visuals`.
- Utilise : `data`, `mcda_core` (minmax), `pyDecision`.

Points d'attention
- `promethee_gaia` de la version installee n'accepte pas `verbose` ni
  `show_graph` ; sa signature est `(dataset, W, Q, S, P, F, size_x, size_y)`.
- pyDecision etiquette les actions a1..a6 et les criteres g1..g7 ; des
  etiquettes proches (g1/g6) signalent des criteres correles, pas un bug.
- Le backend `Agg` est indispensable : sans lui, `plt.show()` tenterait
  d'ouvrir une fenetre.

---

### 3.7 `viz_heatmap.py`

Role
Produire la heatmap de la matrice de performance normalisee (min-max), pour
visualiser d'un coup d'oeil les forces et faiblesses de chaque strategie.

Imports
- `numpy`, `matplotlib` (Agg), `matplotlib.pyplot`.
- `from data import dataset, alternatives, criteria, criterion_type`.
- `from mcda_core import minmax_matrix`.
- `DPI = 300`.

Fonctions
- `run_heatmap(save_path)`
  Normalise la matrice via `minmax_matrix`, trace une heatmap (`imshow`, palette
  `RdYlGn`, du rouge pour le pire au vert pour le meilleur), annote chaque
  cellule avec sa valeur (texte clair ou fonce selon le contraste), ajoute la
  barre de couleur et les separateurs. Retourne la matrice normalisee.

Choix techniques
- Palette `RdYlGn` avec `vmin=0, vmax=1` : echelle commune et lisible
  (pire -> meilleur).
- Contraste du texte adapte a la valeur de la cellule pour rester lisible.

Liens
- Appele par : `main.step_3_visuals`.
- Utilise : `data`, `mcda_core`.

Points d'attention
- La normalisation min-max oriente deja les criteres (0 = pire), donc une
  cellule verte est toujours "bonne", quel que soit le sens du critere.

---

### 3.8 `compensation.py`

Role
Illustrer la difference entre methodes compensatoires (WSM, TOPSIS) et
partiellement non-compensatoires (PROMETHEE II), et justifier le non-choix
d'ELECTRE par la problematique. Produit un tableau de synthese, un graphique de
divergence de classement et une carte conceptuelle.

Imports
- `numpy`, `matplotlib` (Agg), `matplotlib.pyplot`.
- `from data import dataset, alternatives, weights, criterion_type`.
- `import mcda_core as mc`.
- Constantes : `COMP_ROWS` (lignes du tableau de comparaison), `METHODS`,
  `DPI`.

Fonctions
- `run_compensation_table(save_path)`
  Affiche et trace un tableau comparant WSM, TOPSIS et PROMETHEE II sur 7
  aspects (ecole, agregation, normalisation, compensation, incomparabilite,
  effet de masquage, mise en oeuvre). Met en evidence la ligne Compensation.
- `run_divergence(save_path)`
  Calcule les rangs WSM et PROMETHEE II, affiche les divergences et trace un
  slopegraph montrant l'interversion de S4 et S5 aux rangs 4 a 6 (preuve
  concrete de l'effet compensatoire).
- `run_concept_map(save_path)`
  Trace une carte conceptuelle : ecoles US et FR, axe de compensation avec le
  placement des 3 methodes, et les 4 problematiques de Roy (Palpha, Pbeta,
  Pgamma, Pdelta) avec la justification du choix de PROMETHEE II pour Pgamma.
- `run_all_compensation()`
  Enchaine les trois fonctions ci-dessus.

Choix techniques
- La divergence est calculee a partir des memes fonctions `mc` que les
  resultats principaux, donc coherente avec eux.
- Le tableau reprend la structure vue en cours (score global vs comparaison par
  paires : compensation totale vs tres partielle).

Liens
- Appele par : `main.step_4_compensation`.
- Utilise : `data`, `mcda_core`.

Points d'attention
- Les figures sont des compositions manuelles (rectangles, fleches, texte) :
  modifier les donnees ne les met pas a jour automatiquement, sauf la
  divergence qui recalcule les rangs.

---

### 3.9 `scenarios.py`

Role
Comparer la decision sous trois contextes de course en reponderant un critere :
course seche (reference), course humide (w5 = 0.30), Safety Car (w3 = 0.30).
Les 3 methodes sont rejouees pour chaque scenario.

Imports
- `numpy`, `matplotlib` (Agg), `matplotlib.pyplot`.
- `from data import dataset, alternatives, weights, criterion_type`.
- `import mcda_core as mc`.
- Constantes : `DPI`, `METHODS`, `S2_INDEX = 1`.

Fonctions
- `build_scenario(idx_changed, new_val, base=None)`
  Construit un vecteur de poids en fixant `w[idx_changed] = new_val` et en
  reponderant les autres (somme = 1). Retourne une liste de poids.
- `SCENARIOS` : dictionnaire des 3 scenarios (poids + note explicative).
- `run_scenarios(save_path)`
  Pour chaque scenario, appelle `mc.all_three_ranks`, releve le gagnant et le
  rang de S2 par methode. Affiche les tableaux, signale ou S2 perd la 1re
  place, appelle `_plot_scenarios`. Retourne `(results, winners, s2_ranks)`.
- `_plot_scenarios(winners, s2_ranks, save_path)`
  Trace une grille coloree (gagnant par methode et par scenario, vert si S2) et
  un graphique du rang de S2.

Choix techniques
- `build_scenario` reproduit la meme logique de reponderation que
  `sensitivity._reweight` : un seul critere change, les autres s'ajustent
  proportionnellement.
- Resultat honnete : S2 tient sous PROMETHEE II et WSM dans les 3 scenarios,
  mais cede a S6 sous TOPSIS en course humide et Safety Car.

Liens
- Appele par : `main.step_5_scenarios`.
- Utilise : `data`, `mcda_core`.

Points d'attention
- Les indices de critere sont en base 0 : w5 (meteo) = indice 4, w3 (Safety
  Car) = indice 2.

---

### 3.10 `ranking_compare.py`

Role
Comparer cote a cote les classements des 3 methodes, en utilisant la
visualisation integree de PyDecision (`plot_rank_freq`) et une vue maison.

Imports
- `numpy`, `matplotlib` (Agg), `matplotlib.pyplot`.
- `from data import dataset, alternatives, weights, criterion_type`.
- `import mcda_core as mc`.
- `from pyDecision.algorithm import plot_rank_freq` (dans `run_rank_frequency`).
- Constantes : `DPI`, `METHODS`.

Fonctions
- `_ranks_matrix()`
  Construit la matrice des rangs (forme (3 methodes, 6 alternatives)) via
  `mc.all_three_ranks`. Retourne `(rank_mat, ranks)`.
- `run_rank_frequency(save_path)`
  Appelle `plot_rank_freq(rank_mat)` qui trace, pour chaque strategie, la
  frequence de chaque rang sur les 3 methodes. Recupere la figure, renomme les
  axes (S1..S6) et sauvegarde.
- `run_side_by_side(save_path)`
  Trace une vue maison : une colonne par methode, strategies ordonnees du 1er
  au dernier, code couleur par strategie.
- `run_all_rankings()`
  Enchaine les deux fonctions precedentes.

Choix techniques
- `plot_rank_freq` attend une matrice (methodes en lignes, alternatives en
  colonnes) ; elle cree sa propre figure terminee par `plt.show()`, recuperee
  via `plt.gcf()` pour sauvegarde et relabellisation.
- La vue maison complete la sortie native, plus parlante pour une soutenance.

Liens
- Appele par : `main.step_6_rankings`.
- Utilise : `data`, `mcda_core`, `pyDecision`.

Points d'attention
- Apres `plot_rank_freq`, il faut d'abord `set_yticks` avant `set_yticklabels`
  pour eviter l'avertissement matplotlib (deja gere).

---

### 3.11 `excel_dashboard.py`

Role
Construire un tableau de bord Excel DYNAMIQUE a partir du classeur source
`OADM_F1_Strategie.xlsx`. Le classeur source calcule deja les 3 methodes par
formules vivantes (feuilles PROMETHEE2, TOPSIS, SOMME_PONDEREE, SYNTHESE) a
partir des poids `DONNEES!J6:J12`. Ce module ne recopie aucune valeur en dur :
il ajoute une feuille DASHBOARD qui REFERENCE ces formules, et relie les poids a
un panneau de controle pilotable.

Imports
- `shutil`, `os` : copier le classeur source, gerer les chemins.
- `numpy` : calcul des vecteurs de poids des scenarios.
- `openpyxl` et ses sous-modules : `Font`, `PatternFill`, `Alignment`,
  `Border`, `Side` (styles) ; `BarChart`, `Reference` (graphiques) ;
  `CellIsRule` (mise en forme conditionnelle) ; `DataValidation` (liste
  deroulante du scenario).
- Constantes : `_BASE` (vecteur de poids de reference), `PRESETS` (poids des 3
  scenarios), `CRIT_CODES`, `CRIT_LIBS`, et les styles.

Fonctions
- `_reweight(idx, new_val)` : reponderation pour construire les presets de
  scenarios. Retourne un vecteur arrondi.
- `_border(style)` : fabrique un objet bordure openpyxl.
- `_set(ws, ref, value, font, fill, align, border, fmt)` : helper pour ecrire
  et styler une cellule en un appel.
- `create_dashboard(input_path, output_path)`
  Copie le classeur source, cree la feuille DASHBOARD en premiere position,
  appelle `_build_control_panel`, `_build_convergence_table`, `_build_charts` et
  `_rewire_weights`, fixe les largeurs de colonnes, sauvegarde. Retourne le
  chemin de sortie.
- `_build_control_panel(ws)`
  Construit le panneau de controle : selecteur de scenario (liste deroulante
  via `DataValidation`), tableau des poids avec une colonne "manuel" (saisie)
  et une colonne "applique" (formule choisissant le scenario ou la saisie), et
  une somme de controle.
- `_build_convergence_table(ws)`
  Construit le tableau de convergence en referencant la feuille SYNTHESE (rangs
  et scores des 3 methodes, rang final, statut). Applique la mise en forme
  conditionnelle (Top 3 en vert, pire en rouge) et affiche la strategie
  recommandee par INDEX/MATCH.
- `_build_charts(ws)`
  Cree 3 graphiques a barres (Phi net, Ci*, V(a)) references sur le tableau de
  convergence, empiles verticalement sans chevauchement, avec rendu correct des
  valeurs negatives.
- `_rewire_weights(wb)`
  Remplace les poids `DONNEES!J6:J12` par des references au panneau de controle
  (`=DASHBOARD!D8` ... `=DASHBOARD!D14`), de sorte que toute la chaine se
  recalcule depuis le dashboard.

Choix techniques
- Aucune valeur calculee n'est ecrite en dur : le dashboard pointe sur les
  formules vivantes de SYNTHESE, donc il se met a jour quand les poids changent.
- Le recalcul est pilote depuis le dashboard : `DONNEES!J6:J12` est reliee aux
  poids appliques, eux-memes choisis par le selecteur de scenario ou la saisie
  manuelle.
- `invertIfNegative = False` sur les series : sinon Excel afficherait les barres
  Phi net negatives en blanc (vides).
- Tout est ecrit dans une COPIE (`output_path`), jamais dans le classeur source.

Liens
- Appele par : `main.step_7_excel`.
- Utilise : `openpyxl`, `numpy`. N'importe pas `data.py` (le vecteur de
  reference est defini localement et la matrice est lue dans le classeur).

Points d'attention
- openpyxl n'evalue pas les formules : les valeurs ne sont recalculees qu'a
  l'ouverture du fichier dans Excel (mode de calcul automatique).
- Si `OADM_F1_Dashboard.xlsx` est ouvert dans Excel, la copie echoue avec
  `PermissionError` ; `main.step_7_excel` capture cette erreur et invite a
  fermer le fichier.
- Les graphiques openpyxl sont des graphiques Excel natifs : leur rendu exact
  n'est visible qu'a l'ouverture dans Excel.

---

### 3.12 `main.py`

Role
Orchestrer l'ensemble du pipeline et exposer une interface en ligne de commande.

Imports
- `os`, `time`, `argparse`. Les modules metier sont importes paresseusement
  (a l'interieur de chaque fonction d'etape) pour accelerer le demarrage et
  isoler les erreurs d'import.

Fonctions
- `banner(title)` : affiche un encadre de titre d'etape.
- `step_1_methods()` : AHP + PROMETHEE II/I + TOPSIS + WSM + convergence.
  Retourne le dictionnaire des rangs.
- `step_2_sensitivity()` : sensibilite w1 + Monte Carlo. Retourne les
  pourcentages.
- `step_3_visuals()` : GAIA, radars, heatmap.
- `step_4_compensation()` : tableau, divergence, carte conceptuelle.
- `step_5_scenarios()` : 3 scenarios. Retourne les resultats.
- `step_6_rankings()` : comparatif des classements.
- `step_7_excel()` : dashboard Excel (capture `PermissionError`).
- `step_8_summary(results=None)` : liste les fichiers generes et affiche la
  conclusion honnete.
- `run_all()` : enchaine les etapes 1 a 8 et affiche la duree totale.
- `step_web()` : lance l'interface web PyDecision. `pyDecision.web_app()`
  demarre le serveur sur un thread daemon et retourne aussitot (non bloquant) ;
  la fonction maintient ensuite le processus en vie par une boucle d'attente
  (`while pyDecision.web_is_running(): time.sleep(1)`) jusqu'a Ctrl+C, qui
  appelle `pyDecision.web_stop()`. Sans cette boucle, le thread daemon serait
  tue a la fin du script et le serveur s'arreterait immediatement.

Interface en ligne de commande
- `python main.py` : pipeline complet.
- `python main.py --web` : interface web PyDecision.
- `python main.py --step N` : execute uniquement l'etape N (1 a 8).

Choix techniques
- Imports paresseux : si un module a un probleme, seule son etape echoue.
- Conclusion non survendue : le resume reflete la robustesse reelle (S2 robuste
  sous WSM et PROMETHEE II, plus sensible sous TOPSIS).

Liens
- Appelle : tous les modules metier.
- Appele par : l'utilisateur (ligne de commande).