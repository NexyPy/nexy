# Comment ajouter un sitemap.xml et un robots.txt à un site Nexy ?

Définissez `useSiteUrl` dans `nexyconfig.py` : Nexy sert ensuite `/sitemap.xml`, qui répertorie chaque page statique du projet, et un `/robots.txt` qui y pointe les moteurs de recherche.

## Allumez-le avec `useSiteUrl`

`useSiteUrl` est l'origine publique du site, celle que les moteurs de recherche voient :

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useSiteUrl = "https://example.com"
```

`nx dev` et `nx start` répondent ensuite aux deux fichiers. Sans `useSiteUrl`, aucun des deux n'existe, donc un projet ne publie jamais l'URL de son serveur de développement par erreur.

## Ce que répertorie le plan du site

Le plan du site donne chaque page sous forme d'URL absolue sur `useSiteUrl` :

```xml
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://example.com/</loc></url><url><loc>https://example.com/about</loc></url></urlset>
```

Une route est répertoriée lorsqu'elle répond HTML à un `GET` sur un chemin fixe :

<!-- router:fbr,custom -->
- une page (`.nexy`, `.md`, `.mdx`, `.tsx`, `.jsx`, `.vue`, `.svelte`) est répertoriée ;
- une page dynamique, telle que `src/routes/blog/[slug].nexy`, est répertoriée lorsqu'elle définit `static_params()` (voir ci-dessous), et laissée de côté sinon : Nexy ne peut pas connaître ses valeurs ;
- un gestionnaire de route Python répond à JSON, il est donc laissé de côté.
<!-- /router -->

<!-- router:modular -->
- une route de contrôleur qui répond au HTML, avec `@UseResponse(response_class=HTMLResponse)`, est répertoriée ;
- une route avec un paramètre de chemin, tel que `/users/{id}`, est laissée de côté : Nexy ne peut pas connaître ses valeurs, donc [écrivez votre propre plan de site](#write-your-own-instead) ;
- une route qui répond à JSON est laissée de côté.
<!-- /router -->

Une route masquée du schéma API (`include_in_schema=False`) est également laissée de côté.

## Lister les pages d'une route dynamique avec static_params

Une page dynamique n'a pas de chemin fixe, le plan du site a donc besoin de ses valeurs. Définissez `static_params()` dans le frontmatter de la page et renvoyez un dict par page, avec une clé par paramètre :

<!-- router:fbr,custom -->
```nexy filename="src/routes/blog/[slug].nexy"
---
slug: prop[str]


def static_params():
    return [{"slug": "hello"}, {"slug": "second-post"}]
---
<h1>{{ slug }}</h1>
```

Le plan du site répertorie ensuite une URL par dict :

```xml
<url><loc>https://example.com/blog/hello</loc></url><url><loc>https://example.com/blog/second-post</loc></url>
```

- `static_params()` peut être `async`, pour lire les valeurs d'une base de données ou d'une API.
- Chaque valeur est codée en URL. Une page fourre-tout, telle que `[...path].nexy`, conserve le `/` de sa valeur.
- Si la fonction se déclenche ou si un dict n'a pas de paramètre, la page est laissée de côté. Nexy imprime un avertissement dans le terminal et le plan du site répond toujours.
- Nexy déplace la fonction vers le haut du module généré. Il voit les importations du frontmatter et les noms définis au niveau du module, pas les autres variables du frontmatter.
<!-- /router -->

<!-- router:modular -->
`static_params()` appartient aux pages de `src/routes`. Une route de contrôleur avec un paramètre path n'est pas couverte : [écrivez votre propre plan de site](#write-your-own-instead) pour lister ses URL.
<!-- /router -->

## Le `robots.txt` qu'il sert

```text
User-agent: *
Allow: /

Sitemap: https://example.com/sitemap.xml
```

## Écrivez le vôtre à la place

Votre propre fichier gagne toujours et Nexy ne l'écrase jamais :

- `public/robots.txt` ou `public/sitemap.xml` est servi tel quel, comme chaque fichier de `public/` ;
- un itinéraire du projet en `/robots.txt` ou `/sitemap.xml` garde son chemin.

Écrivez votre propre plan de site pour les pages que `static_params()` ne peut pas répertorier, comme une route de contrôleur avec un paramètre de chemin.

## Prochaines étapes

- [Métadonnées de la page](../routing/fbr/pages/metadata.md) : les moteurs de recherche de titre et de description affichent
- [Configuration](../reference/config.md) : chaque paramètre de `nexyconfig.py`
- [Déployer](../deployment/README.md) : servir le projet en production
