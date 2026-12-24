# R200-01 — Authentification du lancement direct SQLite

Le point d'entrée Node.js de [#200](https://github.com/Phoen0x/QuelleHeureEst-Il.com/pull/200) vérifie le SHA-256 du contrôleur rustix avant son lancement. Au commit `15538878281d2cfad14389ef634551218192e2c6`, le point d'entrée Python SQLite délègue avec `runpy.run_path()` sans vérification équivalente. Le diagnostic repose sur la lecture de ces deux chemins.

Réutiliser directement l'entrée Node.js aurait introduit un processus Node avant l'authentification sur le chemin d'entrée Python et modifié la sémantique du lancement. Un contrôle suivi de `runpy.run_path()` aurait authentifié une lecture puis exécuté une autre lecture. Le chemin Python réutilise donc sa fonction SHA-256 et la méthode d'épinglage du wrapper Node.js. Il compile les octets déjà vérifiés, avec le chemin du contrôleur et le nom de module `__main__`. La vérification se fait avant toute compilation. Le chemin Node.js conserve sa commande historique et son délai.

Les deux points d'entrée épinglent le SHA-256 du même fichier rustix. Dans le contrôleur rustix, leurs modèles contiennent un emplacement réservé. Le contrôleur calcule sa propre empreinte au moment de vérifier chacun des deux modèles. Les deux valeurs embarquées se calculent ainsi en un seul passage. La liste des livrables autorisés s'étend au test Python et à ce rapport. Les archives préexistantes et leurs manifestes restent identiques. Les originaux des trois scripts au point de départ sont référencés par le commit exact de #200.

Les tests négatifs utilisent des octets inertes et des doublures pour la compilation, l'exécution Python et le lancement enfant Node.js. Aucun cas d'altération du contrôleur n'est exécuté. Le délai interne de 600 secondes et les scénarios de remplacement concurrent du fichier Node.js restent hors validation expérimentale.

## Vérifications du candidat

- Les deux entrées authentiques ont renvoyé 0 sous Node.js 24.19.0 et Python 3.12.14. Leurs sorties de 3 069 octets correspondent exactement à la sortie positive publiée pour #200, SHA-256 `1e9c9d3b37d5af41b92474abc2bbbd83d0ec22deff359600bbdc10704c4082db`.
- Les gardes historiques ont renvoyé `PASS`. Elles ont contrôlé les empreintes des 335 entrées d'origine, les trois originaux archivés, les graphes Cargo, les sources rustix chargées et le delta du verrou.
- Les 17 tests Node sélectionnés ont réussi. Ils incluent huit refus portant sur les données, sept contrôles d'optimisation ou de docstring et deux cas R200-01 avec doublures. Le cas Python lance quatre tests unitaires. Les invocations SQLite avec `-O` et `-OO` ont chacune renvoyé 1.
- Le premier lancement des deux entrées a échoué sur un cache Cargo incomplet. `cargo metadata --locked --format-version 1` a approvisionné le cache avec le verrou existant, puis les vérifications authentiques ont réussi.
- Les quatre anciens cas avec remplacement ou modification d'un contrôleur ou d'un point d'entrée ont été écartés. Le reste de la suite globale, les builds applicatifs et les audits globaux n'ont pas été rejoués dans cette validation ciblée.
