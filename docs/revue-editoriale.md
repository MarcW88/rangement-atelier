# Revue éditoriale Atelier

Les workflows de `.agents/skills/` sont les orchestrateurs éditoriaux. Ils donnent l’ordre des passes et les critères de la revue. L’agent les exécute pendant la production de la page. GitHub Actions vérifie la présence et la fraîcheur du dossier éditorial puis contrôle le HTML. La qualité des constats reste vérifiable dans le rapport lors de la validation humaine.

## Sur une page nouvelle ou révisée

1. Suivre le workflow de la rubrique. Consigner intention, preuves et choix de structure dans `.content/briefs/<article>.md`.
2. Rédiger dans la source `.content/pages/<article>.html`, déclarée par la propriété `article` dans `atelier-pages.json`.
3. Appliquer toutes les étapes de la rubrique et effectuer séparément la vérification factuelle, `humanizer`, `general-writing` et `anti-ai-slop`. Dans `.content/reviews/<article>.md`, donner les sources, les corrections et le résultat de la revue de fond. Justifier les sous-étapes conditionnelles qui ne s’appliquent pas.
4. Une fois les contrôles effectués, créer `.content/reviews/<article>.checks.json`. Utiliser la valeur donnée par `python scripts/validate_editorial_reviews.py --fingerprint /l-url/`. L’empreinte couvre les paramètres de la page, son URL et sa source. Refaire les passes concernées et la revue lorsque le texte ou ces paramètres changent.
5. Régénérer avec `python scripts/build_atelier.py`, exécuter `python scripts/build_atelier.py --check` et `python scripts/validate_editorial_reviews.py`, puis soumettre la page à validation humaine.

Le fichier de contrôles contient `url`, `sha256`, `workflow`, `decision` et `steps`. Une revue prête pour validation humaine porte la décision `READY_FOR_HUMAN_VALIDATION`. Les clés de `steps` sont `intention`, `preuves`, `brief_et_plan`, `redaction`, `fact-check`, `humanizer`, `general-writing`, `anti-ai-slop`, `maillage`, `seo-et-qa` et `revue-finale`. Chaque valeur contient un constat, une modification ou un résultat concret sur la page. Une attestation structurée n’est pas une preuve automatique de qualité.

Les neuf pages du lancement disposent déjà de rapports Markdown. Leur version au commit `6182ec0` sert de référence historique. La prochaine révision d’une de ces pages déclenche le contrôle comme pour une nouvelle page.
