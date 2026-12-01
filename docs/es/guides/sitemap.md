# ¿Cómo agrego un sitemap.xml y robots.txt a un sitio Nexy?

Establezca `useSiteUrl` en `nexyconfig.py`: Nexy luego sirve `/sitemap.xml`, que enumera todas las páginas estáticas del proyecto, y un `/robots.txt` que apunta a los motores de búsqueda.

## Enciéndelo con `useSiteUrl`

`useSiteUrl` es el origen público del sitio, el que ven los motores de búsqueda:

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useSiteUrl = "https://example.com"
```

`nx dev` y `nx start` luego responden ambos archivos. Sin `useSiteUrl` ninguno existe, por lo que un proyecto nunca publica la URL de su servidor de desarrollo por error.

## Lo que enumera el mapa del sitio

El mapa del sitio proporciona cada página como una URL absoluta en `useSiteUrl`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://example.com/</loc></url><url><loc>https://example.com/about</loc></url></urlset>
```

Una ruta aparece cuando responde HTML a un `GET` en una ruta fija:

<!-- router:fbr,custom -->
- se enumera una página (`.nexy`, `.md`, `.mdx`, `.tsx`, `.jsx`, `.vue`, `.svelte`);
- una página dinámica, como `src/routes/blog/[slug].nexy`, aparece en la lista cuando define `static_params()` (ver más abajo) y se omite en caso contrario: Nexy no puede conocer sus valores;
- un controlador de ruta Python responde a JSON, por lo que se omite.
<!-- /router -->

<!-- router:modular -->
- se enumera una ruta de controlador que responde a HTML, con `@UseResponse(response_class=HTMLResponse)`;
- una ruta con un parámetro de ruta, como `/users/{id}`, se omite: Nexy no puede conocer sus valores, por lo que [escribe tu propio mapa del sitio](#write-your-own-instead);
- se omite una ruta que responde a JSON.
<!-- /router -->

También se omite una ruta oculta del esquema API (`include_in_schema=False`).

## Listar las páginas de una ruta dinámica con static_params

Una página dinámica no tiene una ruta fija, por lo que el mapa del sitio necesita sus valores. Defina `static_params()` al principio de la página y devuelva un dict por página, con una clave por parámetro:

<!-- router:fbr,custom -->
```nexy filename="src/rutas/blog/[slug].nexy"
---
slug: prop[str]


def static_params():
    return [{"slug": "hello"}, {"slug": "second-post"}]
---
<h1>{{ slug }}</h1>
```

Luego, el mapa del sitio enumera una URL por dictado:

```xml
<url><loc>https://example.com/blog/hello</loc></url><url><loc>https://example.com/blog/second-post</loc></url>
```

- `static_params()` puede ser `async`, para leer los valores de una base de datos o una API.
- Cada valor está codificado en URL. Una página general, como `[...path].nexy`, mantiene el `/` de su valor.
- Si la función se activa o un dict carece de un parámetro, la página queda fuera. Nexy imprime una advertencia en la terminal y el mapa del sitio aún responde.
- Nexy mueve la función a la parte superior del módulo generado. Ve las importaciones del frontmatter y los nombres definidos a nivel de módulo, no las otras variables del frontmatter.
<!-- /router -->

<!-- router:modular -->
`static_params()` pertenece a las páginas de `src/routes`. Una ruta de controlador con un parámetro de ruta no está cubierta: [escriba su propio mapa del sitio](#write-your-own-instead) para enumerar sus URL.
<!-- /router -->

## El `robots.txt` al que sirve

```text
User-agent: *
Allow: /

Sitemap: https://example.com/sitemap.xml
```

## Escribe el tuyo propio en su lugar

Su propio archivo siempre gana y Nexy nunca lo sobrescribe:

- `public/robots.txt` o `public/sitemap.xml` se sirve tal como está, de la misma manera que cada archivo de `public/`;
- una ruta del proyecto en `/robots.txt` o `/sitemap.xml` mantiene su camino.

Escriba su propio mapa del sitio para las páginas que `static_params()` no puede enumerar, como una ruta de controlador con un parámetro de ruta.

## Próximos pasos

- [Metadatos de la página](../routing/fbr/pages/metadata.md): el título y la descripción que muestran los motores de búsqueda
- [Configuración](../reference/config.md): cada configuración de `nexyconfig.py`
- [Implementar](../deployment/README.md): servir el proyecto en producción
