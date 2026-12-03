from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title='Les prénoms en France', layout='wide')
PALETTE = ['#56B4E9', '#E69F00', '#43D9A3', '#CC79A7', '#F0E442']
BLEU, ORANGE = '#56B4E9', '#E69F00'
ANNEES = list(range(1900, 2023))

@st.cache_data
def charger():
    base = pd.read_csv(Path(__file__).parent / 'nat2022.csv', sep=';')
    base['annais'] = pd.to_numeric(base.annais, errors='coerce')
    base = base.dropna(subset=['annais']).copy()
    base['annais'] = base.annais.astype(int)
    totaux = base.groupby(['sexe', 'annais']).nombre.transform('sum')
    base['frequence'] = 1000 * base.nombre / totaux
    return base[base.preusuel.notna() & base.preusuel.ne('_PRENOMS_RARES')]


def nombre(v, dec=0):
    return f'{v:,.{dec}f}'.replace(',', ' ').replace('.', ',')


def variation(v):
    return ('+' if v > 0 else '') + nombre(v, 2)


def afficher(fig, hauteur=500):
    fig.update_layout(template='plotly_dark', paper_bgcolor='#11151c',
                      plot_bgcolor='#11151c', font=dict(color='#e8edf5', size=14),
                      height=hauteur, margin=dict(l=35, r=75, t=25, b=65),
                      separators=', ', hoverlabel=dict(namelength=-1))
    fig.update_xaxes(gridcolor='#303846', automargin=True)
    fig.update_yaxes(gridcolor='#303846', automargin=True)
    st.plotly_chart(fig, use_container_width=True, theme=None)


def comparer(noms, debut, fin):
    pivot = noms[noms.annais.isin([debut, fin])].pivot(index='preusuel', columns='annais', values='frequence')
    pivot = pivot.reindex(columns=[debut, fin]).dropna()
    pivot['variation'] = pivot[fin] - pivot[debut]
    gains = pivot[pivot.variation > 0].nlargest(5, 'variation')
    pertes = pivot[pivot.variation < 0].nsmallest(5, 'variation')
    return pd.concat([gains, pertes]).sort_values('variation').reset_index()


base = charger()
st.title('Les prénoms en France · 1900–2022')
st.write('Quels prénoms traversent les générations, reviennent à la mode ou perdent en popularité ? Comparez les tendances à partir des données de naissance de l’INSEE.')
sexe = st.radio('Population étudiée — filtre commun aux trois graphiques', ['Filles', 'Garçons'], horizontal=True)
noms = base[base.sexe.eq(2 if sexe == 'Filles' else 1)]
population = sexe.lower()
st.caption(f'France • {population.capitalize()} • INSEE, édition 2022 • Chaque graphique possède son propre filtre d’années.')

st.divider()
st.header('1. Comment la popularité des prénoms évolue-t-elle ?')
st.write('Comparez jusqu’à cinq prénoms sur la période de votre choix.')
a, b = st.columns(2)
debut = a.selectbox('Début de la période', ANNEES[:-1], key='courbe_debut')
fins = [an for an in ANNEES if an > debut]
fin = b.selectbox('Fin de la période', fins, index=len(fins)-1, key='courbe_fin')
periode = noms[noms.annais.between(debut, fin)]
options = sorted(periode.preusuel.unique())
defauts = ['MARIE', 'LINA', 'LOUISE'] if sexe == 'Filles' else ['JEAN', 'GABRIEL', 'LOUIS']
choix = st.multiselect('Prénoms à comparer (5 maximum)', options,
                       default=[n for n in defauts if n in options],
                       max_selections=5, format_func=str.title, key=f'prenoms_{sexe}')
mesure = st.radio('Indicateur', ['Fréquence pour 1 000 naissances', 'Nombre d’attributions'], horizontal=True)
relatif = mesure.startswith('Fréquence')
col = 'frequence' if relatif else 'nombre'
unite = f'Pour 1 000 naissances ({population})' if relatif else 'Nombre d’attributions'
if relatif:
    st.caption(f'Une fréquence de 10 signifie que 10 {population} sur 1 000 naissances enregistrées ont reçu ce prénom. Cet indicateur tient compte des variations du nombre de naissances.')
else:
    st.caption('Le nombre d’attributions indique combien d’enfants ont reçu le prénom chaque année. Il dépend aussi du nombre total de naissances.')
# Attribution de couleurs distinctes, conservées pendant la session si possible.
if 'couleurs' not in st.session_state:
    st.session_state.couleurs = {}
couleurs = st.session_state.couleurs
utilisees = set()
for nom in choix:
    if couleurs.get(nom) in PALETTE and couleurs[nom] not in utilisees:
        utilisees.add(couleurs[nom])
    else:
        couleurs.pop(nom, None)
for nom in choix:
    if nom not in couleurs:
        couleurs[nom] = next(c for c in PALETTE if c not in utilisees)
        utilisees.add(couleurs[nom])
if choix:
    fig = go.Figure()
    for nom in choix:
        serie = periode[periode.preusuel.eq(nom)].set_index('annais').reindex(range(debut, fin+1))
        textes = [f'{nombre(v, 2)} {population} sur 1 000 naissances enregistrées' if relatif else f'{nombre(v)} attributions' for v in serie[col]]
        fig.add_scatter(x=serie.index, y=serie[col], name=nom.title(), mode='lines+markers' if fin-debut < 8 else 'lines',
                        line=dict(color=couleurs[nom], width=3), connectgaps=False,
                        customdata=textes, hovertemplate='<b>%{fullData.name} — %{x}</b><br>%{customdata}<extra></extra>')
    fig.update_layout(legend=dict(orientation='h', y=-.23), hovermode='closest')
    fig.update_xaxes(title='Année', tickformat='d', range=[debut, fin])
    fig.update_yaxes(title=unite, rangemode='tozero', tickformat=',.0f' if not relatif else ',.2~f')
    afficher(fig, 500)
    observe = periode[periode.preusuel.isin(choix)]
    if not observe.empty:
        pic = observe.loc[observe[col].idxmax()]
        valeur = f'{nombre(pic[col], 2)} pour 1 000 naissances' if relatif else f'{nombre(pic[col])} attributions'
        st.write(f'**À retenir :** sur la période et parmi les prénoms choisis, le maximum est atteint par {pic.preusuel.title()} en {pic.annais} ({valeur}).')
else:
    st.info('Choisissez au moins un prénom.')
st.caption('Les années sans effectif publié restent vides : elles ne représentent pas forcément zéro naissance.')

st.divider()
st.header('2. Quels sont les prénoms les plus donnés ?')
a, b = st.columns(2)
an = a.selectbox('Année du classement', ANNEES, index=len(ANNEES)-1)
nb = b.selectbox('Nombre de prénoms affichés', [5, 10, 15, 20], index=1)
top = noms[noms.annais.eq(an)].nlargest(nb, 'nombre').reset_index(drop=True)
top['rang'] = top.index + 1
st.subheader(f'Top {nb} des prénoms — {population}, {an}')
st.caption('Les barres sont classées du prénom le plus donné au moins donné. Les valeurs sont des nombres de naissances enregistrées.')
leader = top.iloc[0]
a, b = st.columns(2)
a.metric(f'Prénom n°1 en {an}', leader.preusuel.title())
b.metric('Nombre d’attributions du n°1', nombre(leader.nombre))
fig = go.Figure(go.Bar(x=top.nombre, y=top.preusuel.str.title(), orientation='h',
                       marker_color=BLEU, text=top.nombre.map(nombre), textposition='outside', cliponaxis=False,
                       customdata=top.rang, hovertemplate='<b>%{y}</b><br>Attributions : %{x:,.0f}<br>Position : %{customdata}<extra></extra>'))
fig.update_yaxes(autorange='reversed', ticks='outside', ticklen=12, tickcolor='#11151c', showgrid=False)
fig.update_xaxes(title='Nombre d’attributions', range=[0, leader.nombre*1.22], tickformat=',.0f')
afficher(fig, max(380, nb*38+100))
second = top.iloc[1]
ec = leader.nombre - second.nombre
st.write(f'**À retenir :** en {an}, {leader.preusuel.title()} arrive en tête avec {nombre(leader.nombre)} attributions, '+ (f'soit {nombre(ec)} de plus que {second.preusuel.title()}.' if ec else f'à égalité avec {second.preusuel.title()}.'))

st.divider()
st.header('3. Quels prénoms gagnent ou perdent en popularité ?')
st.write('Comparez deux années : les cinq plus fortes hausses et les cinq plus fortes baisses de fréquence parmi les prénoms publiés aux deux dates.')
a, b = st.columns(2)
depart = a.selectbox('Année de départ', ANNEES[:-1], index=100)
arrivees = [an for an in ANNEES if an > depart]
arrivee = b.selectbox('Année d’arrivée', arrivees, index=len(arrivees)-1)
ecarts = comparer(noms, depart, arrivee)
st.caption(f'Bleu : hausse • Orange : baisse. +5 signifie 5 attributions de plus pour 1 000 naissances ({population}), et non +5 %.')
if not ecarts.empty:
    fig = go.Figure(go.Bar(x=ecarts.variation, y=ecarts.preusuel.str.title(), orientation='h',
        marker_color=[BLEU if v > 0 else ORANGE for v in ecarts.variation],
        text=[variation(v)+' ‰' for v in ecarts.variation], textposition='outside', cliponaxis=False,
        customdata=[[nombre(a,2), nombre(b,2), variation(v)] for a,b,v in zip(ecarts[depart], ecarts[arrivee], ecarts.variation)],
        hovertemplate=f'<b>%{{y}}</b><br>{depart} : %{{customdata[0]}} pour 1 000<br>{arrivee} : %{{customdata[1]}} pour 1 000<br>Écart : %{{customdata[2]}} pour 1 000<extra></extra>'))
    marge = max(ecarts.variation.abs().max()*.28, .5)
    fig.update_xaxes(title=f'Variation pour 1 000 naissances ({population})', range=[min(0,ecarts.variation.min())-marge,max(0,ecarts.variation.max())+marge], zeroline=True, zerolinewidth=2, zerolinecolor='#edf2fa')
    fig.update_yaxes(ticks='outside', ticklen=12, tickcolor='#11151c', showgrid=False)
    afficher(fig, 510)
    # Les commentaires utilisent exactement les lignes affichées.
    hausse = ecarts.loc[ecarts.variation.idxmax()]
    baisse = ecarts.loc[ecarts.variation.idxmin()]
    if hausse.variation > 0:
        st.write(f'**Plus forte hausse :** {hausse.preusuel.title()}, de {nombre(hausse[depart],2)} à {nombre(hausse[arrivee],2)} pour 1 000 ({variation(hausse.variation)} ‰).')
    if baisse.variation < 0:
        st.write(f'**Plus forte baisse :** {baisse.preusuel.title()}, de {nombre(baisse[depart],2)} à {nombre(baisse[arrivee],2)} pour 1 000 ({variation(baisse.variation)} ‰).')
else:
    st.info('Aucune variation non nulle parmi les prénoms comparables.')
st.caption('Cette comparaison porte sur deux années seulement. Elle ne montre pas les variations intermédiaires. ‰ signifie pour mille.')

with st.expander('Source, méthode et limites'):
    st.markdown('[INSEE — Fichier national des prénoms](https://www.data.gouv.fr/datasets/fichier-des-prenoms-depuis-1900)')
    st.write('Les années inconnues sont exclues. Les prénoms rares regroupés et les libellés manquants restent dans les totaux annuels, mais pas dans les classements. La couverture géographique varie dans le temps, notamment pour Mayotte. Les données décrivent les naissances enregistrées, pas la population actuelle.')
