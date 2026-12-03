# Revue · Accueil Rangement Atelier

| Passe | Résultat |
| --- | --- |
| Intention, brief et rédaction | Le visiteur identifie le sujet dès le H1 et peut ouvrir la page adaptée à son point de départ. Le mobilier couvert au lancement se limite aux servantes. |
| Vérification factuelle | Vérifié que les pages liées contiennent bien les mesures, les comparaisons de profondeur, les compositions et le calcul du coût annoncé. Aucun prix ni test revendiqué sur l’accueil. |
| Maillage | Liens explicites vers le guide de mesure, les deux comparatifs, les modules, le hub et la méthodologie. Toutes les destinations existent en préproduction. |
| Humanizer | L’introduction part du garage avec la voiture présente et des outils déjà possédés. |
| General writing | Les trois entrées ont chacune un intitulé d’action et une phrase qui précise ce que le lecteur trouvera sur la page liée. |
| Anti-AI-slop | Écarté les superlatifs, les promesses génériques et le résumé des articles. Placé la réutilisation des modules après les trois parcours principaux. |
| SEO et QA | H1, description, canonique, hreflang, noindex, génération et liens contrôlés. Chaque entrée a un lien visible utilisable au clavier. |

**Décision** · Accueil prêt pour validation humaine. La validation éditoriale ne constitue pas une instruction de mise en ligne.

## Revue de l’accueil structuré

Les trois accueils de référence ont été comparés depuis les dépôts GitHub. La version initiale d’Atelier proposait seulement des entrées. La nouvelle version commence par deux accès principaux, distingue les situations du lecteur, compare trois profondeurs documentées, explique le coût complet de l’outillage et donne deux vérifications tirées des guides. La méthode termine le parcours en expliquant une décision restée ouverte.

- **Factualité.** Les profondeurs 330, 455 et 460 mm, les hauteurs 875 et 970 mm et la divergence de largeur sont cohérentes avec le comparatif des compactes. La dépendance à la cote tiroir ouvert est indiquée au-dessus des références. Le bloc budget n’introduit aucun prix.
- **Maillage.** Chaque lien renvoie à une page de lancement rédigée. Les liens des guides associent désormais un geste concret au titre d’origine.
- **Révision et anti-AI-slop.** Remplacé les promesses d’orientation génériques par des contraintes propres au garage. Les blocs ont chacun un rôle : situer le besoin, mettre les cotes en regard, expliquer le coût, vérifier avant commande et comprendre le niveau de preuve.
- **SEO et QA.** Aucun changement d’URL ni de consigne d’indexation. La génération ne modifie le HTML que sur l’accueil. Navigation au clavier, H1 unique, liens et métadonnées contrôlés dans le document généré.

**Décision révisée** · Accueil enrichi soumis séparément à validation.

## Revue de la réécriture · v1.7.1

L’accueil répond désormais à la question « quel rangement choisir pour mon atelier ? ». Les six familles ont chacune une situation concrète et une destination existante. Les deux vérifications de servante conservent les conseils de mesure déjà présents. Le bloc de trois modèles et le calcul du coût de la servante équipée sont retirés de l’accueil, où ils occupaient deux sections entières.

| Passe | Constat sur le rendu |
| --- | --- |
| Fact-check | Le registre du brief relie chaque conseil et la promesse du bloc méthode à un fragment existant. Les caractéristiques chiffrées, verdicts produit et prix ont été retirés. |
| Natural writing | Les points d’entrée nomment directement les familles et les gestes. Le cas du tiroir et de la pince conserve une conséquence concrète. |
| Humanizer | Le bloc servante rattache le déplacement des outils au travail des deux côtés de la voiture, puis demande de vérifier le dégagement à chaque emplacement. |
| General writing | Le bloc armoire nomme l’action, les portes et le coffret à sortir. Le gabarit du guide de mesure comprend la poignée de la servante. |
| Anti-AI-slop | Le premier parcours expose les destinations utiles. Les références et les cotes qui faisaient de l’accueil une sélection de servantes sont retirées. La liste de six familles sert à naviguer. |
| Maillage, SEO et QA | Cinq liens mènent aux comparatifs existants en attendant leurs hubs. Une ancre mène au choix de famille. H1 unique, canonique, hreflang, directive robots et sitemap de préproduction contrôlés. |

La [trace v1.7.1](../runs/home/accueil.json) détaille les cinq checklists et lie le PUBLISH_REVIEW au SHA-256 du HTML généré. L’accueil est un HUB dans `ignored_paths`. La CI Atelier contrôle la revue via `accueil.checks.json`.

**PUBLISH_REVIEW éditorial · PASS — READY_FOR_HUMAN_VALIDATION.** Directive `noindex,follow` conservée.

## Revue de la structure commune

Le bandeau ouvre sur les familles et les guides. Les comparatifs reprennent les critères documentés dans Compactes, Panneaux perforés et Établis pliants. Le conseil périodes s’appuie sur le comparatif vide ou équipée et n’avance ni remise ni disponibilité. Les destinations, les ancres et la version mobile du menu sont contrôlées sur le rendu.

## Revue du parcours de choix

Le reflow réduit le poids du bandeau sur mobile et tablette. Le choix par contrainte précède les familles. Les six liens aboutissent aux hubs et les comparatifs et guides annoncent le geste qu’ils aident à vérifier. Les périodes restent accessibles depuis le menu. Aucun prix, test physique ni promotion ne sont annoncés.
