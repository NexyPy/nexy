# Wie füge ich einer Nexy-Site eine sitemap.xml und eine robots.txt hinzu?

Setzen Sie `useSiteUrl` in `nexyconfig.py`: Nexy stellt dann `/sitemap.xml` bereit, das jede statische Seite des Projekts auflistet, und ein `/robots.txt`, das Suchmaschinen darauf verweist.

## Schalten Sie es mit `useSiteUrl` ein.

`useSiteUrl` ist der öffentliche Ursprung der Website, den Suchmaschinen sehen:

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useSiteUrl = "https://example.com"
```

`nx dev` und `nx start` beantworten dann beide Dateien. Ohne `useSiteUrl` gibt es keines davon, sodass ein Projekt niemals versehentlich die URL seines Entwicklungsservers veröffentlicht.

## Was die Sitemap auflistet

Die Sitemap gibt jede Seite als absolute URL auf `useSiteUrl` an:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://example.com/</loc></url><url><loc>https://example.com/about</loc></url></urlset>
```

Eine Route wird aufgelistet, wenn sie HTML auf einen `GET` auf einem festen Pfad antwortet:

<!-- router:fbr,custom -->
- eine Seite (`.nexy`, `.md`, `.mdx`, `.tsx`, `.jsx`, `.vue`, `.svelte`) wird aufgelistet;
- Eine dynamische Seite wie `src/routes/blog/[slug].nexy` wird aufgelistet, wenn sie `static_params()` definiert (siehe unten), andernfalls wird sie weggelassen: Nexy kann ihre Werte nicht kennen;
- Ein Python-Routenhandler antwortet JSON, daher wird er weggelassen.
<!-- /router -->

<!-- router:modular -->
- eine Controller-Route, die HTML mit `@UseResponse(response_class=HTMLResponse)` antwortet, wird aufgelistet;
- Eine Route mit einem Pfadparameter wie `/users/{id}` wird weggelassen: Nexy kann ihre Werte nicht kennen, also [schreiben Sie Ihre eigene Sitemap](#write-your-own-instead);
- Eine Route, die JSON antwortet, wird weggelassen.
<!-- /router -->

Eine im API-Schema verborgene Route (`include_in_schema=False`) wird ebenfalls weggelassen.

## Listen Sie die Seiten einer dynamischen Route mit static_params auf

Eine dynamische Seite hat keinen festen Pfad, daher benötigt die Sitemap ihre Werte. Definieren Sie `static_params()` im Titelblatt der Seite und geben Sie ein Diktat pro Seite mit einem Schlüssel pro Parameter zurück:

<!-- router:fbr,custom -->
```nexy filename="src/routes/blog/[slug].nexy"
---
slug: prop[str]


def static_params():
    return [{"slug": "hello"}, {"slug": "second-post"}]
---
<h1>{{ slug }}</h1>
```

Die Sitemap listet dann eine URL pro Diktat auf:

```xml
<url><loc>https://example.com/blog/hello</loc></url><url><loc>https://example.com/blog/second-post</loc></url>
```

- `static_params()` kann `async` sein, um die Werte aus einer Datenbank oder einer API zu lesen.
- Jeder Wert ist URL-codiert. Eine Catch-All-Seite wie `[...path].nexy` behält die `/` ihres Wertes.
- Wenn die Funktion auslöst oder einem Diktat ein Parameter fehlt, wird die Seite weggelassen. Nexy gibt eine Warnung im Terminal aus und die Sitemap antwortet weiterhin.
- Nexy verschiebt die Funktion an den Anfang des generierten Moduls. Es sieht die Importe des Frontmatters und die auf Modulebene definierten Namen, nicht die anderen Variablen des Frontmatters.
<!-- /router -->

<!-- router:modular -->
`static_params()` gehört zu den Seiten von `src/routes`. Eine Controller-Route mit einem Pfadparameter wird nicht abgedeckt: [schreiben Sie Ihre eigene Sitemap](#write-your-own-instead), um ihre URLs aufzulisten.
<!-- /router -->

## Die `robots.txt`, denen es dient

```text
User-agent: *
Allow: /

Sitemap: https://example.com/sitemap.xml
```

## Schreiben Sie stattdessen Ihr eigenes

Ihre eigene Datei gewinnt immer und Nexy überschreibt sie nie:

- `public/robots.txt` oder `public/sitemap.xml` wird so serviert, wie es ist, so wie jede Datei von `public/` ist;
- Eine Route des Projekts bei `/robots.txt` oder `/sitemap.xml` behält ihren Pfad.

Schreiben Sie Ihre eigene Sitemap für die Seiten, die `static_params()` nicht auflisten kann, z. B. eine Controller-Route mit einem Pfadparameter.

## Nächste Schritte

- [Seitenmetadaten](../routing/fbr/pages/metadata.md): Die Titel- und Beschreibungssuchmaschinen werden angezeigt
- [Konfiguration](../reference/config.md): jede Einstellung von `nexyconfig.py`
- [Deployment](../deployment/README.md): Bereitstellen des Projekts in der Produktion
