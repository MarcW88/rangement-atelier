# Migration des agents vers rangement-atelier.fr

Source Git : `44b6bb473f20878e01a91f4b6db2045d3079c945` dans `MarcW88/bloc-notes-numerique`. Le dossier `.agents/` est une copie intégrale. Les méthodes et leurs références d’origine sont conservées. Le contexte éditorial applicable est défini dans `AGENTS.md`.

## GitHub Actions

Les déclencheurs et les étapes d’origine sont repris. Les jobs qui dépendent du futur catalogue, de l’interface ou des pages éditoriales attendent une variable GitHub Actions de valeur `true` pour le périmètre correspondant.

| Workflow | Exécution et dépendances | Activation |
| --- | --- | --- |
| regenerate-guides | `_generate.py`, modules de guides, cartes produits, indexation et validation éditoriale. Le générateur contient aussi l’ancien site. | `ATELIER_GUIDES_READY` après remplacement du contenu et des modèles intégrés |
| validate-guide-workflow | Applique l’indexation et valide les guides HTML. | `ATELIER_GUIDES_READY` |
| regenerate-comparisons | Rend les comparatifs, applique les cartes, génère les métadonnées et vérifie leur indexation. | `ATELIER_COMPARISONS_READY` après adaptation des pages et produits |
| regenerate-brands | Rend les pages depuis `brand_pages.py` et `brand_data.py`, génère leurs métadonnées et les valide. | `ATELIER_BRANDS_READY` après adaptation des données marques |
| regenerate-usages | Rend les usages, applique la présentation, les cartes et la politique d’indexation. | `ATELIER_USAGES_READY` après adaptation des usages |
| validate-usage-workflow | Contrôle les routes, métadonnées et pages d’usages. | `ATELIER_USAGES_READY` |
| regenerate-deals | Rend les bons plans, régénère leur indexation et contrôle les preuves commerciales. | `ATELIER_DEALS_READY` après adaptation des offres |
| validate-deal-workflow | Compile les scripts, rend les pages et valide les bons plans. | `ATELIER_DEALS_READY` |
| regenerate-trust | Génère les pages de confiance, puis vérifie leur contenu et les fichiers attendus. | `ATELIER_TRUST_READY` après rédaction des pages et métadonnées propres au site |
| validate-trust-workflow | Vérifie les données et fichiers des pages de confiance. | `ATELIER_TRUST_READY` |
| validate-publication-indexation | Contrôle les routes approuvées, les canoniques, le sitemap, robots.txt et la redirection issue du site source. | `ATELIER_PUBLICATION_INDEXATION_READY` après remplacement des routes et de la redirection |
| apply-product-modules | Rend les modules éditoriaux et la boutique depuis le registre produit et les placements. | `ATELIER_APPLY_PRODUCT_MODULES_READY` après configuration du catalogue, des routes et de l’affiliation |
| maintain-inline-affiliate-links | Insère et contrôle les CTA Amazon à partir des ASIN, des placements et du `tracking_id` dans `.content/products/affiliate.json`. | `ATELIER_INLINE_AFFILIATE_READY` après configuration du tag propre au site et d’au moins un placement |
| visual-design-review | Lance Playwright sur l’accueil et les rubriques et conserve les résultats en artefacts GitHub Actions. | `ATELIER_VISUAL_DESIGN_REVIEW_READY` après création des pages et révision de DESIGN.md |
| global-hreflang | Synchronise le hreflang fr-FR avec les canoniques et valide les pages HTML. | Automatique sur les chemins surveillés |
| generate-editorial-images | Lit les demandes approuvées, appelle BFL si une image reste à générer, l’insère dans la page puis commit les modifications. | Secret `BFL_API_KEY` dans le dépôt cible pour les générations |
| monthly-content-maintenance | Prépare la liste d’URLs et le passage vers les agents éditoriaux. Le workflow source est manuel. | Disponible via GitHub Actions. L’inventaire est vide jusqu’à la création des pages |

Les scripts de génération historiques sont présents comme base de migration et contiennent encore des textes, slugs, marques, paramètres ou décisions d’indexation du site source. Avant de les exécuter sur le site cible, remplacer ces données et contrôler les changements sur une branche de travail. Les registres actifs de produits, placements et maintenance commencent vides. Le dépôt ne contient pas les pages publiées ni les demandes approuvées d’images du site source.

## Accès externes

- BFL utilise le secret GitHub Actions `BFL_API_KEY`. Le dépôt contient la référence à ce nom. La valeur doit être provisionnée dans le dépôt cible depuis le compte BFL.
- L’affiliation utilise un identifiant de suivi Amazon.fr dans la configuration des produits. Aucune clé Amazon n’est appelée par les workflows copiés.
- `internal-linking-audit` prévoit un accès MCP Firecrawl, ou `FIRECRAWL_API_KEY` pour le mode REST. Le script `scripts/internal_link_audit.py` et la référence `references/firecrawl.md` manquaient déjà au dépôt source. `seo-drift` prévoit aussi Firecrawl selon les outils du client.
- La maintenance planifiée dans ChatGPT est extérieure au dépôt. L’action copiée prépare le plan et le chat effectue l’audit.

## Inventaire des agents

- [`academic-voice`](../.agents/skills/academic-voice/SKILL.md) — Write or revise prose in the voice of a thoughtful, careful, precise academic who cares deeply about reader understanding and writes with personality and purpose. Use for research exposition, scholarly articles, textbook-style explanations, academic summaries, or drafts that should avoid corporate, LinkedIn, Reddit, and GitHub register.

- [`affiliate-value`](../.agents/skills/affiliate-value/SKILL.md) — Verhoog de originele beslissingswaarde van product-, review- en vergelijkingscontent op italiaanse-percolator.nl zonder fake hands-on ervaring.

- [`anti-ai-slop`](../.agents/skills/anti-ai-slop/SKILL.md) — Detect and improve AI slop, generic-output, template-like, and AI-smell patterns in writing, UI, slides, visuals, code, reports, and other artifacts without making authorship claims.

- [`better-usage`](../.agents/skills/better-usage/SKILL.md) — Diagnose and repair semantically mismatched word combinations while preserving the intended claim. Use when prose is grammatical but a verb does not literally fit its subject or object, a claim or section is given an action it cannot perform, an abstract relation is hidden by vague personification, an abstract process hides the actor or implies a review that the source does not establish, or replacing one verb still leaves a sloppy relation that needs an intermediate noun.

- [`brand-analysis-workflow`](../.agents/skills/brand-analysis-workflow/SKILL.md) — Workflow unique d'analyse des pages /marques/ de bloc-notes-numeriques.fr. Audite une page ou le cluster, compare les architectures, contrôle intention, valeur affiliée, preuves, factualité, AI-slop et SEO, puis décide KEEP, LIGHT_UPDATE, DEEP_REWRITE, MERGE ou NOINDEX. En mode PUBLISH_REVIEW, remplace l'ancien brand-editorial-publish-gate.

- [`brand-content-workflow`](../.agents/skills/brand-content-workflow/SKILL.md) — Workflow unique de rédaction et de refonte des pages /marques/ de bloc-notes-numeriques.fr. Orchestre majoritairement des skills GitHub existants pour produire un contenu d'affiliation e-commerce utile, sourcé, fact-checké, non templatisé et sans faux test. La structure éditoriale doit découler de l'intention et des preuves, jamais du seul type de page.

- [`comparison-analysis-workflow`](../.agents/skills/comparison-analysis-workflow/SKILL.md) — Workflow unique d'analyse des pages /comparatifs/ de bloc-notes-numeriques.fr. Orchestre principalement des skills GitHub externes pour l'intention, l'audit, les preuves, l'on-page et la qualité éditoriale, puis ajoute seulement les contrôles spécifiques à une comparaison. Décisions: KEEP, LIGHT_UPDATE, DEEP_REWRITE, MERGE ou NOINDEX. En PUBLISH_REVIEW, sert de gate final avant validation humaine.

- [`comparison-content-workflow`](../.agents/skills/comparison-content-workflow/SKILL.md) — Workflow unique de création et de réécriture des pages /comparatifs/ de bloc-notes-numeriques.fr. Orchestre principalement des skills GitHub externes pour l'intention, l'audit, la preuve, le brief, la rédaction, l'on-page et l'édition. La logique custom est limitée à la décision comparative et au contrôle du cluster.

- [`content-and-copy`](../.agents/skills/content-and-copy/SKILL.md) — Write or edit website and editorial content with attention to reader, goal, structure, voice and substance. Adapted from Rampstack's content-and-copy skill.

- [`content-audit`](../.agents/skills/content-audit/SKILL.md) — Auditer une page éditoriale existante avant réécriture et décider KEEP, UPDATE, MERGE, REDIRECT ou REMOVE à partir de l'intention, de la valeur originale, des performances disponibles et des chevauchements. Adapté du skill content-audit de MarcW88/italiaanse-percolator.

- [`content-brief-authoring`](../.agents/skills/content-brief-authoring/SKILL.md) — Build a per-piece editorial brief that guides a writer without bloating the process: target cluster, intent, reader/JTBD, decision, evidence, entities, internal links, anti-patterns and success criteria. Adapted from Rampstack.

- [`content-refresh`](../.agents/skills/content-refresh/SKILL.md) — Bepaal hoe een geselecteerde UPDATE-pagina van italiaanse-percolator.nl inhoudelijk moet worden hersteld zonder onnodige volledige rewrite.

- [`deal-analysis-workflow`](../.agents/skills/deal-analysis-workflow/SKILL.md) — Workflow unique d'analyse des pages /bons-plans/ de bloc-notes-numeriques.fr. Audite une URL ou le cluster, contrôle intention, fraîcheur, preuve de prix, validité des offres, valeur affiliée, frontières éditoriales, industrialisation et SEO, puis décide KEEP, LIGHT_UPDATE, DEEP_REWRITE, MERGE ou NOINDEX. En PUBLISH_REVIEW, sert de gate final avant validation humaine et peut générer un handoff de correction vers deal-content-workflow.

- [`deal-content-workflow`](../.agents/skills/deal-content-workflow/SKILL.md) — Workflow unique de création, correction et réécriture des pages /bons-plans/ de bloc-notes-numeriques.fr. Orchestre principalement des skills GitHub existants pour l'intention, la preuve de prix, la factualité, la valeur affiliée, le brief, la rédaction, l'on-page et l'édition. Il consomme les handoffs du deal-analysis-workflow et renvoie la page vers PUBLISH_REVIEW.

- [`editorial-image-planner`](../.agents/skills/editorial-image-planner/SKILL.md) — Décide si une page de bloc-notes-numeriques.fr a réellement besoin d'une image éditoriale générée, puis crée une requête compatible avec l'automatisation BFL. À utiliser après la rédaction et avant la publication.

- [`editorial-qa`](../.agents/skills/editorial-qa/SKILL.md) — Laatste publicatiegate voor herstelde content op italiaanse-percolator.nl.

- [`evidence-based-reviews`](../.agents/skills/evidence-based-reviews/SKILL.md) — Encadrer les reviews, avis et recommandations produit par des niveaux de preuve explicites sans inventer de test hands-on. Adapté du skill evidence-based-reviews de rampstackco/claude-skills et de sa réutilisation dans MarcW88/italiaanse-percolator.

- [`fact-check`](../.agents/skills/fact-check/SKILL.md) — Verifieer product- en koffieclaims op italiaanse-percolator.nl in een aparte pass na de inhoudelijke rewrite.

- [`general-writing`](../.agents/skills/general-writing/SKILL.md) — Edit drafts into clearer, sharper, more human prose while preserving the writer's meaning and personal voice, or audit prose for specific AI-slop patterns without rewriting it. Use for general writing, line editing, clarity and voice revisions, concision, directness, AI-sounding prose, or requests to detect whether writing reads like AI.

- [`guide-analysis-workflow`](../.agents/skills/guide-analysis-workflow/SKILL.md) — Workflow unique d'analyse des pages /guides/ de bloc-notes-numeriques.fr. Audite une URL ou le cluster, contrôle intention, rôle pédagogique, frontières avec usages/comparatifs/marques, preuves, fraîcheur, valeur affiliée, industrialisation éditoriale et SEO, puis décide KEEP, LIGHT_UPDATE, DEEP_REWRITE, MERGE ou NOINDEX. En mode PUBLISH_REVIEW, sert de gate final avant validation humaine.

- [`guide-content-workflow`](../.agents/skills/guide-content-workflow/SKILL.md) — Workflow unique de production et correction des guides SEO/GEO sous /guides/ de bloc-notes-numeriques.fr. Utiliser après guide-analysis-workflow lorsqu'une page existante nécessite LIGHT_UPDATE ou DEEP_REWRITE, ou pour créer un nouveau guide. Orchestre majoritairement des skills GitHub existants pour intention, recherche, preuves, brief, rédaction et QA.

- [`humanizer`](../.agents/skills/humanizer/SKILL.md) — Révision du style et des formulations à partir du texte fourni.

- [`internal-linking-audit`](../.agents/skills/internal-linking-audit/SKILL.md) — Audit website internal links and produce verified SEO action plans. Use when users ask for internal linking strategy, topic-cluster links, orphan/link gap checks, existing internal link detection, anchor/placement recommendations, Firecrawl-backed crawling, or an exportable internal linking report for a brand site.

- [`jobs-to-be-done`](../.agents/skills/jobs-to-be-done/SKILL.md) — Analyser le progrès recherché par un utilisateur dans une situation donnée avant de raisonner en produit, persona ou fonctionnalité. Utiliser pour cadrer les pages /usages/, identifier les circonstances, jobs fonctionnels/émotionnels/sociaux, forces de changement, alternatives actuelles et critères d'adoption. Adapté du skill MIT wondelai/skills/jobs-to-be-done.

- [`natural-writing`](../.agents/skills/natural-writing/SKILL.md) — Verwijder onnatuurlijke AI-schrijfpatronen uit Nederlandse content van italiaanse-percolator.nl zonder feiten, zoekintentie of nuttige details te verliezen.

- [`non-autoregressive-writing-pass`](../.agents/skills/non-autoregressive-writing-pass/SKILL.md) — Revisit a completed draft with global knowledge of its argument, then revise its title, subtitle, headings, paragraph heads, and paragraph-to-paragraph transitions. Use when display text no longer fits the finished work; when openings feel generic, abrupt, weak, or begin with a rejected alternative before reaching the point; when paragraphs are individually clear but do not build on one another; when a finished abstract needs a stronger first sentence; or when final sentences do not close one paragraph naturally or prepare the relation to the next.

- [`search-intent`](../.agents/skills/search-intent/SKILL.md) — Bewaak zoekintentie, paginafunctie en on-page SEO bij herstel van Nederlandse content op italiaanse-percolator.nl.

- [`seo-best-practices`](../.agents/skills/seo-best-practices/SKILL.md) — SEO patterns, conventions, and audit for web applications. Use when implementing meta tags, structured data, Core Web Vitals, sitemaps, Open Graph, auditing SEO, or optimizing pages for search engines. Triggers on "audit SEO", "check SEO", "review SEO", or tasks involving search optimization, schema markup, or social sharing meta tags.

- [`seo-content-audit`](../.agents/skills/seo-content-audit/SKILL.md) — Audit existing content to decide what to keep, update, merge, redirect, or delete; diagnose content decay and cannibalization. Adapted from Rampstack's SEO content audit skill.

- [`seo-drift`](../.agents/skills/seo-drift/SKILL.md) — Capture an SEO baseline snapshot for a domain or URL, then on later runs compare the current state and surface regressions. Tracks authority, traffic, keywords, backlinks, and on-page content. Three subcommands — `baseline`, `compare`, `history`. Use when the user asks for "SEO drift", "baseline this site", "did anything break", "SEO regression check", "compare before and after", "deployment check", or "monthly SEO snapshot".

- [`seo-keyword`](../.agents/skills/seo-keyword/SKILL.md) — Run keyword research, classify by search intent, cluster into topical groups, and prioritize for content production. Use this skill whenever the user asks to do keyword research, find target keywords, identify ranking opportunities, classify search intent, build a topical map, or plan a content strategy around what people search for. Triggers on keyword research, keyword strategy, search intent, keyword clustering, topic clusters, keyword difficulty, search volume, ranking opportunity, content gap, what should I write about, target keyword, primary keyword, secondary keyword, long-tail. Also triggers when planning a content calendar or new site without keywords yet defined.

- [`seo-onpage`](../.agents/skills/seo-onpage/SKILL.md) — Run a single-page on-page SEO audit or optimization covering title, meta, headings, content quality, internal links, URL hygiene and honest schema. Adapted from Rampstack's seo-onpage skill.

- [`seo-technical`](../.agents/skills/seo-technical/SKILL.md) — Run a comprehensive technical SEO audit covering crawlability, indexability, rendering, site architecture, structured data, page experience, security, and internationalization. Use this skill whenever the user asks about technical SEO, crawl issues, indexing problems, sitemaps, robots.txt, canonical tags, schema markup, page speed, Core Web Vitals, hreflang, redirects, or site-wide search performance. Triggers on technical SEO, site audit, crawlability, indexability, sitemap, robots.txt, canonical, redirect chain, schema, JSON-LD, Core Web Vitals, page speed, hreflang, mobile usability, HTTPS, security headers, render-blocking, JavaScript SEO. Also triggers when a site has indexing problems, traffic drops, or migration concerns, even if 'technical SEO' is not said explicitly.

- [`site-design-review`](../.agents/skills/site-design-review/SKILL.md) — Auditer le design et l’implémentation frontend de bloc-notes-numeriques.fr afin de détecter les interfaces génériques ou manifestement générées par IA, les défauts UX, les problèmes de confiance éditoriale, d’accessibilité et de cohérence. Utiliser pour les audits de pages, composants, captures, previews et pull requests frontend. Ne pas utiliser pour les contenus SEO seuls ou le backend sans interface.

- [`trust-content-workflow`](../.agents/skills/trust-content-workflow/SKILL.md) — Produit et maintient les pages de confiance du site (méthode d'évaluation, politique de comparaison, à propos, contact, transparence affiliation) sans inventer de tests, d'équipe, d'indépendance ou d'informations juridiques.

- [`usage-analysis-workflow`](../.agents/skills/usage-analysis-workflow/SKILL.md) — Workflow unique d'analyse des pages /usages/ de bloc-notes-numeriques.fr. Audite une page ou le cluster, vérifie JTBD, rôle éditorial, cannibalisation avec comparatifs/guides, preuves, valeur affiliée, AI-slop et SEO, puis décide KEEP, LIGHT_UPDATE, DEEP_REWRITE, MERGE ou NOINDEX. En mode PUBLISH_REVIEW, sert de gate final avant validation humaine.

- [`usage-content-workflow`](../.agents/skills/usage-content-workflow/SKILL.md) — Workflow unique de production et correction des pages SEO/GEO sous /usages/ de bloc-notes-numeriques.fr. Utiliser après usage-analysis-workflow lorsqu'une page nécessite LIGHT_UPDATE ou DEEP_REWRITE, ou pour produire une nouvelle page centrée sur un job-to-be-done. Ne pas utiliser pour classer des produits, expliquer principalement une technologie ou rédiger une page de marque.

- [`writing-cadence`](../.agents/skills/writing-cadence/SKILL.md) — Diagnose and revise prose with staccato runs, uniform sentence lengths, repeated openings, mechanical clause structures, repeated contrast formulas, or abstract process framing that hides the actor and delays the real comparison. Use for requests about cadence, rhythm, meter, sentence variety, choppy prose, monotonous prose, or patterns such as "not X but Y" and "treats X as Y, not Z.

## Préproduction

| Périmètre | Chaîne actionnable sur les routes Atelier | Suite éditoriale |
| --- | --- | --- |
| Comparatifs | `atelier-pages.json` → `python scripts/build_atelier.py --section comparison` → `Validate Atelier preproduction` | Utiliser les agents de création et d’audit dans le chat. Le catalogue, le rendu des preuves et la publication restent à implémenter. |
| Guides | `python scripts/build_atelier.py --section guide` → validation des pages générées et du maillage | Utiliser les agents guide pour rédiger les deux pages à partir des preuves. |
| Méthodologie et transparence | `python scripts/build_atelier.py --section trust` → validation des deux pages | Compléter les pratiques du site et les faits d’affiliation avant publication. |
| SEO technique et revue visuelle | Canonique, hreflang et noindex dans le rendu. Le runner Playwright d’origine reçoit les neuf routes via `--route`. | Compléter les règles de publication et alimenter le sitemap à la validation éditoriale. |
| Maintenance | Deux comparatifs et deux guides routés vers les agents historiques par `maintenance.config.json`. | L’action prépare la file. L’audit se déroule dans le chat. |
| BFL et Amazon | Contrôle BFL des demandes et déclencheur Atelier disponibles. Les modules marchands restent derrière leurs conditions d’activation. | Prévoir un emplacement d’image dans le rendu avant de soumettre une demande BFL. Fournir le registre produit, les placements et le tag marchand pour Amazon. |

Les workflows historiques de génération et de validation éditoriale qui utilisent encore les anciennes données restent en réserve. Les contrôles actifs vérifient la préproduction et ne constituent pas un feu vert de publication.
