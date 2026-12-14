# Choix de la Meilleure Strategie de Course F1 : guide d'utilisation

Projet d'aide a la decision multicritere (ADMC), ENSA Tanger, GIND2.
Il compare 6 strategies de course F1 sur 7 criteres avec 3 methodes
(PROMETHEE II, TOPSIS, WSM), justifie les poids par AHP, teste la robustesse
de la decision et produit un tableau de bord Excel dynamique.

Ce document est un guide pratique : prerequis, lancement, lecture des sorties,
modification des poids et des donnees, interface web. Pour le detail du code
fichier par fichier, voir `DOCUMENTATION_TECHNIQUE.md`.

---

## 1. Prerequis

- Windows (teste sous Windows 11). Le projet fonctionne aussi sous Linux et
  macOS.
- Python 3.10 ou plus recent.
- 4 bibliotheques : numpy, matplotlib, openpyxl, pyDecision (version 5.1.1).

Verifier la version de Python :

```powershell
python --version
```

### Installation des bibliotheques

Option A : utiliser l'environnement virtuel deja present dans le projet
(`.venv`). Sous Windows PowerShell, depuis le dossier du projet :

```powershell
.venv\Scripts\Activate.ps1
```

Option B : creer un environnement neuf et installer les bibliotheques :

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install numpy matplotlib openpyxl pyDecision
```

Verifier que pyDecision est bien en version 5.1.1 (les appels du projet sont
alignes sur cette API) :

```powershell
python -c "import pyDecision; print(pyDecision.__version__)"
```

Si l'activation de l'environnement est bloquee par la politique d'execution
PowerShell, lancer directement l'interpreteur de l'environnement sans activer :

```powershell
.venv\Scripts\python.exe main.py
```

---

## 2. Structure attendue avant execution

A la racine du projet, ces fichiers doivent etre presents :

```
pythonProject1/
  data.py                 donnees du probleme
  mcda_core.py            calcul des 3 methodes
  ahp_weights.py          justification des poids (AHP)
  mcda_methods.py         PROMETHEE I/II, TOPSIS, WSM
  sensitivity.py          sensibilite + Monte Carlo
  gaia_radar.py           GAIA + radars
  viz_heatmap.py          heatmap
  compensation.py         compensatoire vs non-compensatoire
  scenarios.py            3 scenarios de course
  ranking_compare.py      comparatif des classements
  excel_dashboard.py      dashboard Excel dynamique
  main.py                 orchestration et ligne de commande
  OADM_F1_Strategie.xlsx  classeur source (indispensable a l'etape 7)
  outputs/                cree automatiquement, recoit les resultats
```

Le dossier `outputs/` est cree automatiquement au premier lancement.
Le fichier `OADM_F1_Strategie.xlsx` doit etre present pour l'etape 7
(dashboard) ; il sert de base au tableau de bord.

---

## 3. Lancement de A a Z

Depuis le dossier du projet, environnement active :

```powershell
python main.py
```

Cette commande execute les 8 etapes dans l'ordre et remplit `outputs/` :

1. Justification des poids (AHP) et 3 methodes (PROMETHEE II/I, TOPSIS, WSM).
2. Sensibilite (w1) et robustesse (Monte Carlo).
3. Plan GAIA, radars, heatmap.
4. Analyse compensatoire vs non-compensatoire.
5. Scenarios de course (seche, humide, Safety Car).
6. Comparatif des classements.
7. Dashboard Excel dynamique.
8. Recapitulatif (liste des fichiers, conclusion).

La duree typique est d'environ 12 secondes. A la fin, `outputs/` contient les
graphiques (PNG, 300 dpi) et le classeur `OADM_F1_Dashboard.xlsx`.

### Lancer une seule etape

```powershell
python main.py --step 3
```

Le numero va de 1 a 8 (voir la liste ci-dessus). Utile pour regenerer une
partie sans tout relancer.

### Cas du dashboard verrouille

Si `outputs/OADM_F1_Dashboard.xlsx` est ouvert dans Excel, l'etape 7 ne peut
pas le reecrire et affiche un message. Fermer le fichier dans Excel, puis :

```powershell
python main.py --step 7
```

---

## 4. Lecture et interpretation des sorties

Regle commune a tous les classements : rang 1 = meilleure strategie.
Aux poids de reference, S2 (2 arrets Soft, Medium, Hard) est classee 1re par
les 3 methodes.

### Sorties console (tableaux)

- Tableau de chaque methode : flux net (PROMETHEE), Ci* (TOPSIS), V(a) (WSM)
  avec le rang de chaque strategie.
- Tableau de convergence : rangs des 3 methodes, rang moyen, rang final.
- Sensibilite et Monte Carlo : pourcentage de configurations ou S2 est 1re.
- Scenarios : strategie gagnante par methode et par scenario.

### Graphiques (dossier outputs/)

| Fichier | Ce qu'il montre | Comment le lire |
|---|---|---|
| `00_ahp_weights.png` | Poids AHP vs poids du projet | Les barres coincident ; CR < 0.10 = poids coherents |
| `01_promethee.png` | Flux nets PROMETHEE II | Vert = flux positif (bonne), rouge = negatif ; plus a droite = meilleur |
| `01_promethee_i.png` | Rangement partiel PROMETHEE I | Haut a droite = meilleur (phi+ eleve, phi- faible) ; pointilles rouges = incomparabilites |
| `01_topsis.png` | Scores Ci* TOPSIS | Plus la barre est longue, plus la strategie est proche de l'ideal |
| `01_wsm.png` | Scores V(a) WSM | Score additif pondere ; plus long = meilleur |
| `02_sensitivity_w1.png` | Rang de S2 quand w1 varie | S2 reste au rang 1 sur toute la plage = decision stable |
| `02_montecarlo.png` | Robustesse sur 1000 tirages | % de tirages ou S2 gagne, par methode ; distribution des gagnants |
| `03_gaia.png` | Plan GAIA officiel (PyDecision) | Points = strategies, fleches bleues = criteres, + et - = ideal et anti-ideal |
| `03_gaia_labeled.png` | Plan GAIA nomme | Memes principes avec noms ; fleche noire = axe de decision |
| `03_radar_top3.png` | Radar des 3 premieres (S2, S1, S6) | Plus la surface est grande et equilibree, meilleur est le profil |
| `03_radar_bottom3.png` | Radar des rangs 4 a 6 (S4, S3, S5) | Profils des moins bonnes strategies |
| `03_radar_focusS2.png` | S2 vs profil moyen | S2 (vert) enveloppe la moyenne (gris) sur la plupart des criteres |
| `03_radar_panels_1.png` | Profils individuels S1 et S2 | Un panneau par strategie |
| `03_radar_panels_2.png` | Profils individuels S3 et S4 | Un panneau par strategie |
| `03_radar_panels_3.png` | Profils individuels S5 et S6 | Un panneau par strategie |
| `05_heatmap.png` | Matrice normalisee min-max | Vert = bon, rouge = mauvais ; lire une ligne pour le profil d'une strategie |
| `06_compensation_table.png` | Compensatoire vs non-compensatoire | Tableau comparant les 3 methodes sur la compensation |
| `06_divergence_4_6.png` | Divergence WSM vs PROMETHEE II | S4 et S5 s'intervertissent aux rangs 4 a 6 (effet compensatoire) |
| `06_concept_map.png` | Carte conceptuelle US/FR | Place les methodes sur l'axe de compensation et rappelle les problematiques |
| `04_scenarios.png` | Gagnant par methode et scenario | Vert = S2 garde la tete ; orange = une autre strategie passe devant |
| `08_rank_frequency.png` | Frequence de rang par strategie | Sortie native PyDecision ; consensus si meme rang partout |
| `08_rankings_side_by_side.png` | Classements cote a cote | Une colonne par methode, du 1er au dernier |

### Fichier Excel

`outputs/OADM_F1_Dashboard.xlsx` : tableau de bord dynamique. A l'ouverture dans
Excel, il recalcule les 3 methodes a partir des poids. Voir la section 6.

Important : les graphiques et le tableau de bord Excel ne se recalculent qu'a
l'ouverture du fichier dans Excel (mode de calcul automatique). openpyxl ecrit
les formules mais ne les evalue pas.

---

## 5. Modifier les poids ou les donnees sans casser le code

### Modifier les poids (dans le code)

Ouvrir `data.py` et changer la liste `weights` (7 valeurs, somme = 1) :

```python
weights = [0.25, 0.10, 0.15, 0.15, 0.10, 0.10, 0.15]
```

Relancer ensuite `python main.py`. Regles a respecter :

- Garder exactement 7 valeurs (une par critere C1 a C7).
- La somme doit valoir 1.
- Ne pas changer l'ordre : la position j correspond au critere C(j+1).

### Modifier les poids (sans toucher au code, dans Excel)

Ouvrir `outputs/OADM_F1_Dashboard.xlsx`, feuille DASHBOARD, panneau de controle :

- Choisir un scenario dans la liste deroulante (Personnalise, Course seche,
  Course humide, Safety Car prevu).
- En mode Personnalise, saisir les poids dans la colonne jaune "Poids manuel".
- La somme appliquee (en bas du panneau) doit valoir 1.000.
- Tout se recalcule automatiquement (graphiques et tableau de convergence).

### Modifier les donnees du probleme

Ouvrir `data.py` et modifier la matrice `dataset` (6 lignes = strategies, 7
colonnes = criteres). Pour ajouter ou retirer une strategie ou un critere, il
faut mettre a jour de facon coherente :

- `dataset` (la matrice),
- `alternatives` et `alternatives_full` (noms des strategies),
- `criteria` et `criteria_full` (noms des criteres),
- `weights` (un poids par critere, somme = 1),
- `criterion_type` (`'min'` ou `'max'`, un par critere).

La colonne j de `dataset` doit toujours correspondre a `criteria[j]`,
`weights[j]` et `criterion_type[j]`. Un decalage fausse les 3 methodes.

Pour le dashboard Excel, modifier les performances dans le classeur source
`OADM_F1_Strategie.xlsx`, feuille DONNEES (zone B17:H22), puis relancer
`python main.py --step 7`.

---

## 6. Interface web PyDecision (MCDA Studio)

Lancer l'interface web :

```powershell
python main.py --web
```

Ce qui se passe :

- PyDecision demarre un petit serveur local sur un thread en arriere-plan et
  affiche une adresse du type `http://127.0.0.1:5050/`.
- Le navigateur s'ouvre automatiquement sur cette adresse.
- Le script reste actif pour garder le serveur en vie. Laisser la fenetre du
  terminal ouverte.
- Pour arreter le serveur, faire Ctrl+C dans le terminal.

Remarque : si le port par defaut est occupe, PyDecision en choisit un autre
automatiquement (l'adresse affichee fait foi).

---

## 7. Depannage rapide

| Probleme | Cause probable | Solution |
|---|---|---|
| `ModuleNotFoundError: pyDecision` | Bibliotheque non installee | `pip install pyDecision` |
| `PermissionError` a l'etape 7 | Dashboard ouvert dans Excel | Fermer le fichier, relancer `--step 7` |
| Caracteres bizarres dans la console | Encodage du terminal | `data.py` force l'UTF-8 ; sans effet, les figures restent correctes |
| Un graphique manque | Etape interrompue | Relancer l'etape concernee avec `--step N` |
| `unexpected keyword argument` sur une fonction PyDecision | Version de pyDecision differente de 5.1.1 | Reinstaller la version 5.1.1 ou adapter les appels |

---

## 8. Resume des commandes

```powershell
# Installer (environnement neuf)
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install numpy matplotlib openpyxl pyDecision

# Tout executer
python main.py

# Une seule etape (1 a 8)
python main.py --step 5

# Interface web
python main.py --web
```
