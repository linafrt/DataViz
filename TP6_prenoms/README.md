# Prénoms au fil du temps

## Objectif et données

Comment la popularité des prénoms évolue-t-elle en France entre 1900 et 2022 ? J'ai choisi le fichier national de l'[INSEE](https://www.data.gouv.fr/datasets/fichier-des-prenoms-depuis-1900). Il contient 703 007 lignes et quatre variables : sexe, prénom, année de naissance et effectif. Une ligne correspond à un effectif agrégé, pas à une personne.

J'ai exclu les 38 797 lignes dont l'année est inconnue (XXXX). Les prénoms rares regroupés et les libellés manquants sont conservés dans les totaux annuels, mais exclus des classements et des recherches individuelles. Les années non publiées ne sont pas remplacées par zéro. Pour comparer des années de tailles différentes, je calcule le nombre d'attributions pour 1 000 naissances enregistrées du même sexe et de la même année.

## Partie 1 — Intégrité graphique

Support : [GoldenViz](https://goldenviz.org/fr/integrity.html).

| Règle | Problème | Conséquence | Correction |
|---|---|---|---|
| 17 — Échelle | Barres avec origine tronquée | Écarts amplifiés | Partir de zéro |
| 18 — Graphique adapté | Forme inadaptée aux données | Comparaison difficile ou trompeuse | Courbes pour le temps, barres pour les catégories |
| 19 — Palette continue | Couleurs arc-en-ciel irrégulières | Fausses ruptures | Dégradé ordonné ou divergent adapté |
| 20 — Doubles axes | Deux échelles dans une figure | Ressemblances artificielles | Séparer les mesures ou utiliser une unité commune |
| 21 — Aires | Surface remplie avec origine tronquée | Importance visuelle gonflée | Ancrer les aires à zéro |
| 22 — Proportions | Figure trop haute ou trop large | Pentes exagérées ou aplaties | Dimensions équilibrées |
| 23 — Histogramme | Classes trop fines ou trop larges | Bruit amplifié ou structure masquée | Tester des intervalles adaptés |
| 24 — Couleurs catégorielles | Couleur changeant de signification | Confusion entre catégories | Garder une convention explicite |
| 25 — Écarts signés | Absence de repère zéro | Sens et ampleur des écarts mal perçus | Afficher la référence zéro |

## Partie 2 — Tableau de bord

L'application permet de choisir le sexe pour les trois graphiques. Chaque graphique dispose de ses propres filtres d'années : une période et jusqu'à cinq prénoms pour les courbes, une année et un nombre de prénoms pour le classement, deux années pour les variations. Les commentaires sont calculés à partir des données affichées.

### Aperçu de l’application

![Présentation et filtres](images/presentation.png)

![Évolution de Marie, Lina et Louise](images/evolution.png)

![Classement féminin en 2022](images/classement.png)

![Variations de popularité entre 2000 et 2022](images/variations.png)

![Interprétation et limites](images/interpretation.png)

### Résultats

En 2022, Gabriel est le prénom masculin le plus attribué dans le fichier (4 889), devant Léo (4 078). Chez les filles, Jade arrive en tête (3 420), devant Louise (3 412). L'écart entre ces deux derniers prénoms est très faible : huit attributions seulement.

Les tendances changent au fil du temps : Marie représente environ 205 attributions pour 1 000 naissances féminines enregistrées en 1900. Sa fréquence diminue fortement au cours du siècle, tandis que Louise retrouve de la popularité à partir des années 1990 et que Lina progresse surtout à partir des années 2000. Ces effectifs ne suffisent pas à comparer la popularité entre deux générations, car les totaux annuels diffèrent. C'est pourquoi l'application propose aussi une fréquence relative.

Entre 2000 et 2022, parmi les prénoms féminins publiés aux deux dates, Alba présente la plus forte hausse (+9,38 attributions pour 1 000 naissances féminines enregistrées) et Léa le plus fort recul (-22,26 pour 1 000). Ces écarts ne sont pas des pourcentages de variation et ne décrivent pas les fluctuations intermédiaires.

### Règles appliquées

- 17 : les barres du classement commencent à zéro.
- 18 : les courbes montrent l'évolution annuelle, les barres comparent les prénoms.
- 20 : un seul indicateur et une seule échelle verticale à la fois.
- 22 : les graphiques utilisent des dimensions adaptées à leur contenu.
- 24 : bleu pour les hausses et orange pour les baisses ; les courbes sélectionnées ont des couleurs distinctes, conservées pendant la session tant que cela ne crée pas de doublon.
- 25 : la ligne zéro sépare clairement les variations positives et négatives.

### Limites

Les effectifs non publiés ne sont pas assimilés à des zéros. Le périmètre géographique évolue, notamment avec Mayotte. La comparaison des variations se limite aux prénoms présents aux deux dates. Les données décrivent les attributions à la naissance et non les prénoms de la population actuelle.

## Exécution

Depuis le dossier du projet :

```bash
pip install -r requirements.txt
python -m streamlit run app.py
```
