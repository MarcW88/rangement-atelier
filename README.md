# rangement-atelier.fr

Dépôt du site éditorial consacré au rangement et à l’organisation de l’atelier.

[Inventaire des agents, scripts, GitHub Actions et accès externes](docs/migration-agents.md).

## Préproduction

Les neuf pages du kick-off et leur maillage sont définis dans `atelier-pages.json`.

```sh
python scripts/build_atelier.py
python scripts/build_atelier.py --check
python -m http.server 8000
```

Ouvrir ensuite `http://localhost:8000/`. Le générateur applique `index,follow` aux URL listées dans `indexable-routes.json` et les ajoute au sitemap. Les nouvelles routes restent en `noindex,follow` jusqu’à leur ajout explicite à cette liste.

Les workflows **Validate Atelier preproduction** et **Visual design review** contrôlent les URL sur les pull requests. Voir [les chaînes utilisées pour la préproduction](docs/migration-agents.md#préproduction).
