# Geeklog 2.2.3 — Rapport de recette documentaire préliminaire

**11 décembre 2026 · P0 et P1 validés pour la recette préliminaire statique et navigateur.** Candidat documentaire corrigé : [`f3e181cd5729a56712134a9a3705c591ba6b8145`](https://github.com/hostellerie/documentation/commit/f3e181cd5729a56712134a9a3705c591ba6b8145). Ce rapport ne vaut ni intégration dans le CMS ni validation RC1.

## Protocole et références

- Branche `docs/geeklog-2.2.3` du fork documentaire. Le Core Beta 2 [`81f7032e98083fe5dd4ea6a95911f3112e1499f9`](https://github.com/Geeklog-Core/geeklog/commit/81f7032e98083fe5dd4ea6a95911f3112e1499f9) est resté inchangé.
- Séquence : artefacts exacts du [candidat initial `9c9c8f1`, CI 48732644802](https://github.com/hostellerie/documentation/actions/runs/48732644802), test → correction ciblée et reconstruction locale → [CI du candidat corrigé 48735677539](https://github.com/hostellerie/documentation/actions/runs/48735677539), téléchargement et rejeu des contrôles sur ses deux artefacts.
- Recette dans un environnement isolé Debian 13 x86_64, Python 3.12.16, Chrome for Testing (headless) 151.0.7922.34 piloté par Playwright. Deux serveurs HTTP temporaires sur l’interface de bouclage. Aucun serveur public, aucun accès à une installation de production et aucun test sur Chromebook pendant cette passe.

## Artefacts exacts du candidat corrigé

| Livrable | Artefact de la CI | SHA-256 du ZIP Actions | SHA-256 du ZIP intérieur |
| --- | --- | --- | --- |
| P0 en ligne | [16496418751](https://github.com/hostellerie/documentation/actions/runs/48735677539/artifacts/16496418751) | `41abcbc899193e06f64a099a5c6aba115bdc5f1a96027d2b85dc4dae19eb3758` | `41730b9be39f750afdd8510d3d0e4c8c3205e62fad82e3944ab5ed3859e969c5` |
| P1 embarqué | [16496433721](https://github.com/hostellerie/documentation/actions/runs/48735677539/artifacts/16496433721) | `7dc7c86b23828d9b0d46ac8f93901b2ca7bc8ae1671dadfec771117ce54768a7` | `07975bf9be5eb9cfe570c324d7ffee20db2a0cb3d0fdd05b1b6ccc3b8175c9a9` |

Provenance Actions et deux empreintes externes concordantes. Contrôle CRC des ZIP externes et du ZIP intérieur P0 ; empreinte de P0 validée contre le `SHA256SUMS` fourni dans P1. Vérification P1 avec `tools/verify_223_artifact.py` depuis la révision testée : Core et documentation exacts dans le manifeste, 116 fichiers contrôlés et extraits à part. Fichiers extraits des deux ZIP de la CI identiques octet pour octet au rebuild local corrigé. Le job Actions a réussi le build, le vérificateur et les deux uploads. Les artefacts initiaux [P0 16495213366](https://github.com/hostellerie/documentation/actions/runs/48732644802/artifacts/16495213366) et [P1 16495447763](https://github.com/hostellerie/documentation/actions/runs/48732644802/artifacts/16495447763) avaient également la provenance et les empreintes attendues ; ils sont supplantés par la paire ci-dessus.

## Contrôles exécutés

| Contrôle | Résultat |
| --- | --- |
| Navigation HTTP bureau (1280×900) et mobile (390×844) | P0 et P1 : accueil, catalogue de 31 liens, ouverture d’un guide et d’un résultat. Au clavier, le premier Tab atteint le lien d’accueil ; le champ de recherche a un libellé. Vérification échantillonnée, pas un audit complet d’accessibilité. |
| Lisibilité et assets | À 390 px, pas de débordement horizontal de la page sur l’accueil, Configuration, Backup and recovery, Articles/Topics ; ces guides couvrent tableaux et exemples de code. Aucun échec HTTP local ≥400 ni erreur JavaScript/console pendant ces parcours HTTP. |
| Recherche, pertinence | Les 11 requêtes donnent de 4 à 12 résultats par édition, ordonnés à l’identique. Exemples pertinents : Articles/Publishing pour TinyMCE, WebP et Media Library ; Configuration pour `profile_visibility` ; 2.2.3 Administration pour Core Update Manager ; Backup and recovery pour Backup ; Bundled Plugins pour Spam-X, IndexNow et reCAPTCHA ; installation et schéma pour PostgreSQL. « Resource » est moins précis, voir P3. Vérification des titres et usages de la destination, pas seulement du nombre. |
| Liens, fichiers et encodage | 32 pages P0 / 95 P1, décodage strict UTF-8 sans erreur ni marqueurs ciblés de corruption ; 643 références locales P0, 1 890 P1. Initial : 0 erreur P0, 13 fragments P1 absents. Après correction : 0 chemin ou fragment local manquant sur le périmètre extrait. |
| Aide Core | 388 identifiants `desc_*` distincts dans le DOM chargé sur HTTP ; accès direct et visibilité vérifiés pour les huit ancres prioritaires : `profile_visibility`, `advanced_editor`, `advanced_editor_name`, `filemanager_images_ext`, `trackback_enabled`, `pingback_enabled`, `ping_enabled`, `path_site_logo`. |
| Sept plugins | Documents chargés et lien profond représentatif testé chacun : Calendar 31 ancres, Links 28, Polls 40, Spam-X 12, Static Pages 41, XML Sitemap 18, reCAPTCHA 23. `desc_ping_google` indique explicitement le retrait et distingue IndexNow de l’ancien ping. |
| Wiki officiel retiré | Aucun lien actif vers `wiki.geeklog.net` ni les anciens chemins correspondants sous geeklog.net dans les deux éditions et les Markdown maintenus de `docs/`. Le build vérifie la présence des remplacements et conserve les ancres ; les références sans équivalent ne restent pas actives. Le wiki communautaire japonais est distinct, voir P2. |
| Japonais historique | Aide ouverte en HTTP et texte japonais rendu ; 387 ancres historiques de configuration. Comparaison des 16 fichiers japonais avec le Core épinglé : 14 sont modifiés seulement par les attributs `href`, les 2 autres inchangés. Aucune traduction créée ou révisée. |
| Hors ligne P1 | En `file://` : accueil et ouverture d’un guide par le catalogue. L’index de recherche chargé via `fetch` requiert HTTP dans Chrome ; message de repli constaté, catalogue utilisable. |

**Preuves visuelles de la recette :** `Geeklog-2.2.3-P0-mobile.png` (accueil P0 à 390 px), `Geeklog-2.2.3-P1-profile-visibility.png` (ancre contextuelle P1 dans le navigateur). Captures issues des artefacts corrigés, transmises séparément. Le build ne dépend pas de captures.

## Anomalies et corrections

| Niveau | Anomalie | État |
| --- | --- | --- |
| P0 | Aucune sur le périmètre statique et navigateur testé. | Pas de conclusion sur le CMS installé. |
| P1 | 13 occurrences de liens pointaient vers des fragments disparus dans les historiques English/Japanese. | Corrigé par une table de réécriture ciblée dans le générateur. Destinations existantes vérifiées au build, dont le titre Geeklog 1.7.2, les sections login/soumissions/images, le réglage `menu_elements` et la documentation du plugin Links. Aucun libellé japonais ni ancre existante modifié ; 7 réparations EN, 6 JA. Clic représentatif réussi en Chromium dans chaque historique. |
| P2 | README et guides de recette présentaient le supplément comme absent de la recherche et promettaient une conservation octet pour octet trop large de l’embarqué. | Corrigé : recherche du ZIP de prévisualisation distinguée du site public ; corrections EN et exceptions limitées aux liens distinguées des traductions/ancres préservées. |
| P2 | Le wiki communautaire japonais `wiki.geeklog.jp`, distinct de l’ancien wiki officiel, reste référencé dans l’archive japonaise et n’a pas répondu normalement depuis cet environnement (HTTP 503 au contrôle de la racine). | À revérifier indépendamment avant la recette RC1 ; ce résultat ponctuel ne prouve pas une fermeture. Pas de remplacements japonais arbitraires. |
| P3 | Recherche par termes non pondérée : « Resource » apparaît dans des pages généralistes ; certaines réponses spécialisées comme Backup and recovery ne sont pas premières. | Résultats pertinents disponibles. Amélioration du classement à différer ; aucun changement du moteur. |

## Suite et limites

Le candidat `f3e181c` est recommandé **comme base documentaire préliminaire**. La recette a vérifié les adresses profondes du livrable P1 servi seul, pas leur génération depuis l’interface d’administration Geeklog. PHP, base de données et Docker n’étaient pas disponibles dans l’environnement utilisé ; aucun déploiement fonctionnel Beta 2 ni test de compatibilité PHP/SQL n’est revendiqué.

Sur un laboratoire Chromebook isolé, vérifier le point d’entrée documentaire depuis Geeklog, les liens générés par le Core et les sept plugins, le thème par défaut, les langues et le repli anglais. Puis épingler **l’exact RC1**, reconstruire P0/P1, comparer les sorties et rejouer les scénarios de configuration/aide, installation et migrations applicables avant d’intégrer P1 au paquet. Ne pas faire dépendre RC1 de Geeklog History. Aucune publication, release officielle, modification du Core, fusion dans le dépôt officiel ou intervention en production.
