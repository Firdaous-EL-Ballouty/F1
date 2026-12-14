# =============================================================
# excel_dashboard.py : Tableau de bord Excel DYNAMIQUE
# Projet : Choix de la Meilleure Strategie de Course F1
# ENSA Tanger - GIND2 - ADMC
# =============================================================
#   Le classeur source calcule deja les 3 methodes par formules
#   vivantes (feuilles PROMETHEE2, TOPSIS, SOMME_PONDEREE, SYNTHESE)
#   a partir des poids DONNEES!J6:J12. Ce module ne recopie aucune
#   valeur en dur : il construit une feuille DASHBOARD qui REFERENCE
#   ces formules. Les poids deviennent pilotables depuis le dashboard
#   (panneau de controle + selecteur de scenario), et toute la chaine
#   se recalcule a l'ouverture dans Excel.
# =============================================================
import shutil
import os
import numpy as np
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import CellIsRule
from openpyxl.worksheet.datavalidation import DataValidation

os.makedirs('outputs', exist_ok=True)

# ─── Vecteurs de poids des scenarios (somme = 1) ─────────────
_BASE = np.array([0.25, 0.10, 0.15, 0.15, 0.10, 0.10, 0.15])


def _reweight(idx, new_val):
    w = _BASE.copy()
    w *= (1.0 - new_val) / (1.0 - w[idx])
    w[idx] = new_val
    return np.round(w, 5)


PRESETS = {
    'Course seche':      np.round(_BASE, 5),
    'Course humide':     _reweight(4, 0.30),   # w5 (meteo) = 0.30
    'Safety Car prevu':  _reweight(2, 0.30),   # w3 (SC)    = 0.30
}
CRIT_CODES = ['C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7']
CRIT_LIBS = ['Temps total', 'Nombre d\'arrets', 'Risque Safety Car',
             'Usure pneumatiques', 'Exposition meteo', 'Flexibilite tactique',
             'Fiabilite strategie']

# ─── Styles ──────────────────────────────────────────────────
def _border(style='thin'):
    s = Side(style=style)
    return Border(left=s, right=s, top=s, bottom=s)

DARK = PatternFill('solid', fgColor='1F4E79')
HEAD = PatternFill('solid', fgColor='2E75B6')
GREEN = PatternFill('solid', fgColor='C6EFCE')
RED = PatternFill('solid', fgColor='FFC7CE')
INPUT_FILL = PatternFill('solid', fgColor='FFF2CC')
GRAY = PatternFill('solid', fgColor='F2F2F2')

TITLE_F = Font(name='Calibri', bold=True, color='1F4E79', size=15)
HEAD_F = Font(name='Calibri', bold=True, color='FFFFFF', size=11)
SEC_F = Font(name='Calibri', bold=True, color='1F4E79', size=12)
BOLD = Font(name='Calibri', bold=True, size=11)
NORM = Font(name='Calibri', size=11)
CENTER = Alignment(horizontal='center', vertical='center', wrap_text=True)
LEFT = Alignment(horizontal='left', vertical='center', wrap_text=True)
THIN = _border('thin')


def _set(ws, ref, value=None, font=None, fill=None, align=None, border=None, fmt=None):
    c = ws[ref]
    if value is not None:
        c.value = value
    if font: c.font = font
    if fill: c.fill = fill
    if align: c.alignment = align
    if border: c.border = border
    if fmt: c.number_format = fmt
    return c


def create_dashboard(input_path='OADM_F1_Strategie.xlsx',
                     output_path='outputs/OADM_F1_Dashboard.xlsx'):
    shutil.copy(input_path, output_path)
    wb = openpyxl.load_workbook(output_path)
    if 'DASHBOARD' in wb.sheetnames:
        del wb['DASHBOARD']
    ws = wb.create_sheet('DASHBOARD', 0)
    ws.sheet_view.showGridLines = False

    # ── Titre ────────────────────────────────────────────────
    ws.merge_cells('A1:L1')
    _set(ws, 'A1', 'STRATEGIE DE COURSE F1 - TABLEAU DE BORD DE DECISION MCDA',
         font=TITLE_F, align=CENTER)
    ws.row_dimensions[1].height = 34
    ws.merge_cells('A2:L2')
    _set(ws, 'A2', 'Dashboard dynamique : modifier les poids ou le scenario recalcule '
         'les 3 methodes (PROMETHEE II, TOPSIS, WSM)',
         font=Font(italic=True, color='595959', size=10), align=CENTER)

    _build_control_panel(ws)
    _build_convergence_table(ws)
    _build_charts(ws)
    _rewire_weights(wb)

    for col, w in zip('ABCDEFGHIJKL',
                      [13, 22, 11, 11, 11, 12, 11, 11, 11, 4, 4, 4]):
        ws.column_dimensions[col].width = w

    ws.sheet_properties.tabColor = '1F4E79'
    wb.save(output_path)

    print(f"\n  Dashboard dynamique cree : {output_path}")
    print("  - Feuille DASHBOARD en premiere position")
    print("  - Panneau de controle : poids modifiables + selecteur de scenario")
    print("  - Poids DONNEES!J6:J12 relies au dashboard (recalcul a l'ouverture Excel)")
    print("  - 3 graphiques (Phi net, Ci*, V(a)) references sur formules vivantes")
    print("  - Tableau de convergence : Top 3 en vert, pire en rouge (mise en forme conditionnelle)")
    return output_path


# ==============================================================
# Panneau de controle : poids + scenario
# ==============================================================
def _build_control_panel(ws):
    _set(ws, 'A4', 'PANNEAU DE CONTROLE : POIDS ET SCENARIO', font=SEC_F, align=LEFT)
    ws.merge_cells('A4:D4')

    _set(ws, 'A5', 'Scenario actif :', font=BOLD, align=LEFT)
    ws.merge_cells('B5:D5')
    _set(ws, 'B5', 'Personnalise', font=BOLD, fill=INPUT_FILL, align=CENTER, border=THIN)

    dv = DataValidation(type='list',
                        formula1='"Personnalise,Course seche,Course humide,Safety Car prevu"',
                        allow_blank=False, showDropDown=False)
    ws.add_data_validation(dv)
    dv.add(ws['B5'])

    # En-tetes du tableau de poids
    headers = ['Code', 'Critere', 'Poids manuel', 'Poids applique']
    for col, h in zip('ABCD', headers):
        _set(ws, f'{col}7', h, font=HEAD_F, fill=HEAD, align=CENTER, border=THIN)

    # Lignes C1..C7
    for i in range(7):
        r = 8 + i
        _set(ws, f'A{r}', CRIT_CODES[i], font=BOLD, align=CENTER, border=THIN)
        _set(ws, f'B{r}', CRIT_LIBS[i], font=NORM, align=LEFT, border=THIN)
        # Poids manuel (saisi) - initialise au vecteur de reference
        _set(ws, f'C{r}', float(_BASE[i]), font=NORM, fill=INPUT_FILL,
             align=CENTER, border=THIN, fmt='0.000')
        # Poids applique : selon le scenario, sinon poids manuel
        seche, hum, sc = PRESETS['Course seche'][i], PRESETS['Course humide'][i], PRESETS['Safety Car prevu'][i]
        formula = (f'=IF($B$5="Course seche",{seche},'
                   f'IF($B$5="Course humide",{hum},'
                   f'IF($B$5="Safety Car prevu",{sc},C{r})))')
        _set(ws, f'D{r}', formula, font=BOLD, align=CENTER, border=THIN, fmt='0.000')

    # Somme de controle
    _set(ws, 'A15', 'Somme', font=BOLD, align=CENTER, border=THIN)
    ws.merge_cells('B15:C15')
    _set(ws, 'B15', 'doit valoir 1.000', font=Font(italic=True, size=9), align=CENTER, border=THIN)
    _set(ws, 'D15', '=SUM(D8:D14)', font=BOLD, fill=GRAY, align=CENTER, border=THIN, fmt='0.000')

    _set(ws, 'A16', 'Astuce : choisir "Personnalise" pour saisir vos propres poids '
         '(colonne jaune), sinon un scenario predefini s\'applique.',
         font=Font(italic=True, size=9, color='595959'), align=LEFT)
    ws.merge_cells('A16:D16')


# ==============================================================
# Tableau de convergence (references SYNTHESE, formules vivantes)
# ==============================================================
def _build_convergence_table(ws):
    _set(ws, 'F4', 'TABLEAU DE CONVERGENCE DES 3 METHODES (recalcul automatique)',
         font=SEC_F, align=LEFT)
    ws.merge_cells('F4:L4')

    headers = ['Strategie', 'Rang\nPROM', 'Rang\nTOPSIS', 'Rang\nWSM',
               'Flux Phi\nnet', 'Ci*\nTOPSIS', 'V(a)\nWSM', 'Rang\nfinal', 'Statut']
    cols = ['F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N']
    for col, h in zip(cols, headers):
        _set(ws, f'{col}6', h, font=HEAD_F, fill=DARK, align=CENTER, border=THIN)
    ws.row_dimensions[6].height = 30

    # Lignes S1..S6 : references vers SYNTHESE (rangs ligne 6-11, scores ligne 15-20)
    for i in range(6):
        r = 7 + i
        syn_rank = 6 + i     # SYNTHESE!*6..*11
        syn_score = 15 + i   # SYNTHESE!*15..*20
        _set(ws, f'F{r}', f'=SYNTHESE!A{syn_rank}', font=BOLD, align=CENTER, border=THIN)
        _set(ws, f'G{r}', f'=SYNTHESE!C{syn_rank}', font=NORM, align=CENTER, border=THIN)
        _set(ws, f'H{r}', f'=SYNTHESE!D{syn_rank}', font=NORM, align=CENTER, border=THIN)
        _set(ws, f'I{r}', f'=SYNTHESE!E{syn_rank}', font=NORM, align=CENTER, border=THIN)
        _set(ws, f'J{r}', f'=SYNTHESE!C{syn_score}', font=NORM, align=CENTER, border=THIN, fmt='+0.000;-0.000;0.000')
        _set(ws, f'K{r}', f'=SYNTHESE!D{syn_score}', font=NORM, align=CENTER, border=THIN, fmt='0.000')
        _set(ws, f'L{r}', f'=SYNTHESE!E{syn_score}', font=NORM, align=CENTER, border=THIN, fmt='0.000')
        _set(ws, f'M{r}', f'=SYNTHESE!G{syn_rank}', font=BOLD, align=CENTER, border=THIN)
        _set(ws, f'N{r}', f'=IF(M{r}=1,"MEILLEURE",IF(M{r}=6,"A EVITER",IF(M{r}<=3,"Top 3","")))',
             font=NORM, align=CENTER, border=THIN)
        ws.row_dimensions[r].height = 20

    # Mise en forme conditionnelle : Top 3 vert, pire (rang 6) rouge
    rank_range = 'M7:M12'
    ws.conditional_formatting.add(rank_range,
        CellIsRule(operator='lessThanOrEqual', formula=['3'], fill=GREEN))
    ws.conditional_formatting.add(rank_range,
        CellIsRule(operator='equal', formula=['6'], fill=RED))

    # Strategie recommandee (INDEX/MATCH sur le rang final = 1)
    _set(ws, 'F14', 'Strategie recommandee :', font=BOLD, align=LEFT)
    ws.merge_cells('F14:H14')
    _set(ws, 'I14', '=INDEX(SYNTHESE!A6:A11,MATCH(1,SYNTHESE!G6:G11,0))',
         font=Font(bold=True, color='1B5E20', size=12), align=CENTER, border=THIN, fill=GREEN)
    ws.merge_cells('I14:N14')


# ==============================================================
# Graphiques barres (references sur le tableau de convergence)
# ==============================================================
def _build_charts(ws):
    _set(ws, 'A18', 'GRAPHIQUES COMPARATIFS DES 3 METHODES', font=SEC_F, align=LEFT)
    ws.merge_cells('A18:H18')

    # Graphiques empiles verticalement, espaces pour eviter tout chevauchement
    specs = [
        (10, 'Flux net Phi (PROMETHEE II)', 'A20', '1F78C1'),   # col J
        (11, 'Score Ci* (TOPSIS)', 'A39', '1565C0'),            # col K
        (12, 'Score V(a) (WSM)', 'A58', '6A1B9A'),              # col L
    ]
    cats = Reference(ws, min_col=6, max_col=6, min_row=7, max_row=12)  # F7:F12 noms
    for data_col, title, anchor, color in specs:
        chart = BarChart()
        chart.type = 'bar'
        chart.grouping = 'clustered'
        chart.title = title
        chart.y_axis.title = 'Strategie'
        chart.x_axis.title = 'Score'
        chart.width = 17
        chart.height = 8.5
        chart.style = 10
        chart.gapWidth = 60
        data = Reference(ws, min_col=data_col, max_col=data_col, min_row=6, max_row=12)
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)
        chart.legend = None
        # Couleur unie, y compris pour les valeurs negatives (Phi net < 0)
        s = chart.series[0]
        s.graphicalProperties.solidFill = color
        s.invertIfNegative = False
        ws.add_chart(chart, anchor)


# ==============================================================
# Rewire des poids : DONNEES!J6:J12 = poids appliques du dashboard
# ==============================================================
def _rewire_weights(wb):
    don = wb['DONNEES']
    for i in range(7):
        don.cell(row=6 + i, column=10).value = f'=DASHBOARD!D{8 + i}'   # J6..J12 -> D8..D14


if __name__ == '__main__':
    create_dashboard()
