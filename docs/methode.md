# Registre · Fiabilité du parc industriel

## Entrées

- `actifs_erp.csv` porte une ligne par référence stable. Série est une chaîne, site un code, criticité un niveau opérationnel. Les deux lots sont définis par les cent premières lignes, puis les cent suivantes.
- `actifs_gmao.csv` porte une ligne par id_gmao, avec série, atelier, statut, désignation et date de mise à jour. `mapping_sites.csv` relie chaque atelier à un code et au libellé de site.
- `interventions.csv` garde l’ordre, la date et l’action par id_gmao. Une clé inconnue passe en quarantaine. `transferts.csv` décrit les anciennes et nouvelles affectations et leur date d’effet incluse. On remonte les mouvements depuis le site courant pour reconstruire le site à la date de chaque ordre.
- `decisions_exemple.csv` illustre un visa fictif explicite, rattaché à une référence, un candidat, une date et un justificatif.

## Décisions

Le normaliseur retire les espaces parasites et garde les zéros à gauche. Un lien fiable exige une série non vide, unique des deux côtés et un site cohérent. Une désignation commune ne permet que de suggérer des candidats en l’absence de série. Une machine de même nom sur un autre site conserve donc sa propre identité.

La couverture divise les liens fiables par le nombre d’actifs ERP de la sélection. Les dossiers ouverts comptent les isolés et les ambigus. Le tableau donne leur répartition par motif et leur criticité. Les orphelins restent à part car aucune affectation n’est fiable.

## Sorties et limites

- `journal.csv` trace les décisions et les candidats au grain de l’actif ERP. Le manifeste JSON agrège les règles et rapproche les volumes.
- `a_instruire.csv` garde les dossiers ouverts. `orphelins.csv` isole les interventions sans machine.
- `modifications.csv` reste vide sans visa. `simulation_avec_visa.csv` montre le résultat du fichier de décision fictif. Le moteur rejette un visa sans preuve, une double affectation, un candidat étranger à la file et un visa postérieur à l’arrêté.
- Le navigateur permet de simuler le visa et de prévisualiser le fichier de propositions de tout le parc. Aucune modification n’est appliquée aux sources. Une véritable exploitation nécessiterait un circuit d’autorisation, des justificatifs contrôlés et une validation des correspondances métier. Aucune interface ERP ou GMAO propriétaire n’est connectée.

## Reproductibilité

Le générateur emploie la graine 42. Les dates sont fixes et les fichiers CSV sont encodés en UTF-8 avec BOM, séparateur point-virgule. Importer les codes et identifiants en texte. Les montants, volumes et priorités de départ sont simulés. Les résultats du tableau sont calculés localement. Toute modification interactive est temporaire, sauf téléchargement explicite. Le modèle a été conçu pour les fichiers fournis et nécessite une validation de schéma et des droits d’accès avant toute adaptation à des données externes.
