# Registre · Fiabilité du parc industriel

Le rapprochement de deux inventaires fictifs retrouve **184 liens fiables sur 200 actifs**. Dix machines restent isolées et six nécessitent un arbitrage. La revue distingue une série absente, des clés multiples et des implantations différentes.

<!-- guide-start -->
[Guide de démonstration de deux pages](docs/guide.pdf) · [Vue détaillée en HD](docs/detail.png) · [Résultats des 5 tests](docs/verification.md)

[![Référentiel des équipements](docs/synthese.png)](docs/synthese.png)
<!-- guide-end -->

## Démo guidée

Ouvrir [index.html](index.html) dans un navigateur après téléchargement ou clonage du dépôt. Le tableau est autonome et utilisable hors ligne.

1. Choisir **Échantillon A**. Sur 100 actifs, 92 sont appariés, 5 isolés et 3 ambigus.
2. Cliquer sur **Voir un transfert**. La machine ERP-0002 conserve son identifiant lors du passage du Nord à l’Est le 15 juin. Ses inspections restent attribuées au bon site.
3. Dans **Fiche équipement**, choisir ERP-0099. La désignation est partagée avec deux autres machines, déjà liées sur des sites différents. La série manque, aucun rapprochement automatique.
4. Choisir ERP-0098. Comparer les candidats, cocher le visa fictif et proposer GM-0098. Le fichier téléchargeable dans **Rapprochements** contient alors un seul lien. La source et la couverture initiale restent inchangées.

## Rejouer les calculs

Depuis la racine du dépôt, avec Python 3.11 ou supérieur sans dépendance externe.

~~~sh
python run.py
~~~

La commande régénère les données de démonstration dans [data](data/), reconstruit les [exports](exports/) et la page, puis exécute les tests. Garder les fichiers de travail personnels à part. Pour tester de nouveau les résultats déjà produits, utiliser `python -m unittest -v`.

- [Dictionnaire, hypothèses et règles](docs/methode.md)
- [Compte rendu des tests](docs/tests.txt)

Les données et les acteurs sont fictifs. Ce cas pédagogique indépendant ne décrit aucune activité réelle. Aucune connexion métier ni transmission de données.
