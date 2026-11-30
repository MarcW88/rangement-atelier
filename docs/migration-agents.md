# Migration des agents vers rangement-atelier.fr

Socle synchronisé : `MarcW88/site-agents@v1.5.1`. Les règles de rendu et de validation du site sont dans `editorial-execution.json`.

## GitHub Actions

- **Validate Atelier preproduction** vérifie les neuf pages et leurs revues éditoriales sur le HTML commité.
- **Visual design review** contrôle ces mêmes routes en desktop et mobile.
- **Global hreflang** vérifie le balisage français sur les pages rendues.
- **Generate editorial images** traite les demandes approuvées et vérifie les sources.
- **Monthly content maintenance** prépare les URL à auditer.

Le rendu des pages Atelier s’effectue avec `python scripts/build_atelier.py`. Les routes et leur configuration sont définies dans `atelier-pages.json`, les contenus dans `.content/pages/`.

## Accès externes

- BFL utilise le secret GitHub Actions `BFL_API_KEY`. Le dépôt contient la référence à ce nom. La valeur doit être provisionnée dans le dépôt cible depuis le compte BFL.
- L’affiliation utilise un identifiant de suivi Amazon.fr dans la configuration des produits. Aucune clé Amazon n’est appelée par les workflows copiés.
- `internal-linking-audit` prévoit un accès MCP Firecrawl, ou `FIRECRAWL_API_KEY` pour le mode REST. Le mode d’audit de maillage et son outillage dépendent de la configuration disponible. `seo-drift` prévoit aussi Firecrawl selon les outils du client.
- La maintenance planifiée dans ChatGPT est extérieure au dépôt. L’action copiée prépare le plan et le chat effectue l’audit.

## Inventaire des agents

- [`academic-voice`](../.agents/skills/academic-voice/SKILL.md)

- [`affiliate-value`](../.agents/skills/affiliate-value/SKILL.md)

- [`anti-ai-slop`](../.agents/skills/anti-ai-slop/SKILL.md)

- [`better-usage`](../.agents/skills/better-usage/SKILL.md)

- [`brand-analysis-workflow`](../.agents/skills/brand-analysis-workflow/SKILL.md)

- [`brand-content-workflow`](../.agents/skills/brand-content-workflow/SKILL.md)

- [`comparison-analysis-workflow`](../.agents/skills/comparison-analysis-workflow/SKILL.md)

- [`comparison-content-workflow`](../.agents/skills/comparison-content-workflow/SKILL.md)

- [`content-and-copy`](../.agents/skills/content-and-copy/SKILL.md)

- [`content-audit`](../.agents/skills/content-audit/SKILL.md)

- [`content-brief-authoring`](../.agents/skills/content-brief-authoring/SKILL.md)

- [`content-refresh`](../.agents/skills/content-refresh/SKILL.md)

- [`deal-analysis-workflow`](../.agents/skills/deal-analysis-workflow/SKILL.md)

- [`deal-content-workflow`](../.agents/skills/deal-content-workflow/SKILL.md)

- [`editorial-image-planner`](../.agents/skills/editorial-image-planner/SKILL.md)

- [`editorial-qa`](../.agents/skills/editorial-qa/SKILL.md)

- [`evidence-based-reviews`](../.agents/skills/evidence-based-reviews/SKILL.md)

- [`fact-check`](../.agents/skills/fact-check/SKILL.md)

- [`general-writing`](../.agents/skills/general-writing/SKILL.md)

- [`guide-analysis-workflow`](../.agents/skills/guide-analysis-workflow/SKILL.md)

- [`guide-content-workflow`](../.agents/skills/guide-content-workflow/SKILL.md)

- [`humanizer`](../.agents/skills/humanizer/SKILL.md)

- [`internal-linking-audit`](../.agents/skills/internal-linking-audit/SKILL.md)

- [`jobs-to-be-done`](../.agents/skills/jobs-to-be-done/SKILL.md)

- [`natural-writing`](../.agents/skills/natural-writing/SKILL.md)

- [`non-autoregressive-writing-pass`](../.agents/skills/non-autoregressive-writing-pass/SKILL.md)

- [`search-intent`](../.agents/skills/search-intent/SKILL.md)

- [`seo-best-practices`](../.agents/skills/seo-best-practices/SKILL.md)

- [`seo-content-audit`](../.agents/skills/seo-content-audit/SKILL.md)

- [`seo-drift`](../.agents/skills/seo-drift/SKILL.md)

- [`seo-keyword`](../.agents/skills/seo-keyword/SKILL.md)

- [`seo-onpage`](../.agents/skills/seo-onpage/SKILL.md)

- [`seo-technical`](../.agents/skills/seo-technical/SKILL.md)

- [`site-design-review`](../.agents/skills/site-design-review/SKILL.md)

- [`trust-content-workflow`](../.agents/skills/trust-content-workflow/SKILL.md)

- [`usage-analysis-workflow`](../.agents/skills/usage-analysis-workflow/SKILL.md)

- [`usage-content-workflow`](../.agents/skills/usage-content-workflow/SKILL.md)

- [`writing-cadence`](../.agents/skills/writing-cadence/SKILL.md)

## Préproduction

| Périmètre | Chaîne actionnable sur les routes Atelier | Suite éditoriale |
| --- | --- | --- |
| Comparatifs | `atelier-pages.json` → `python scripts/build_atelier.py --section comparison` → `Validate Atelier preproduction` | Utiliser les agents de création et d’audit dans le chat. Le catalogue, le rendu des preuves et la publication restent à implémenter. |
| Guides | `python scripts/build_atelier.py --section guide` → validation des pages générées et du maillage | Utiliser les agents guide pour rédiger les deux pages à partir des preuves. |
| Méthodologie et transparence | `python scripts/build_atelier.py --section trust` → validation des deux pages | Compléter les pratiques du site et les faits d’affiliation avant publication. |
| SEO technique et revue visuelle | Canonique, hreflang et noindex dans le rendu. Le runner Playwright d’origine reçoit les neuf routes via `--route`. | Compléter les règles de publication et alimenter le sitemap à la validation éditoriale. |
| Maintenance | Deux comparatifs et deux guides routés vers les agents historiques par `maintenance.config.json`. | L’action prépare la file. L’audit se déroule dans le chat. |
| BFL et Amazon | Contrôle BFL des demandes et déclencheur Atelier disponibles. Les placements et le suivi marchand sont à renseigner avant activation. | Prévoir un emplacement d’image dans le rendu avant de soumettre une demande BFL. Fournir le registre produit, les placements et le tag marchand pour Amazon. |

Le rendu de préproduction et les contrôles Atelier couvrent les routes existantes. Les contrôles actifs vérifient la préproduction et ne constituent pas un feu vert de publication.
