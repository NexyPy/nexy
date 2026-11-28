# Modo servidor y modo cliente

Un proyecto Nexy es **renderizado por el servidor** o **enrutado por el cliente**, como un proyecto Next.js son páginas renderizadas en el servidor o una aplicación cliente. `useCSR` en `nexyconfig.py` elige. El modo servidor también puede optar por rutas individuales en la navegación del cliente.

## Modo servidor (`useCSR = False`)

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel
from nexy.frontend import react


class NexyConfig(NexyConfigModel):
    useFF = react()
```

- Las páginas son archivos `.nexy`, `.md` o `.mdx` en `src/routes/`.
- La raíz `layout.nexy` posee `<!DOCTYPE html>`, `<html>`, `<head>` y `<body>`.
- Los componentes del cliente (React, Vue, Svelte, Solid o Preact) se permiten como **islas**: importas una desde una página `.nexy` y se hidrata en el navegador. Ver [Islas](../../rendering/islands.md).
- Un componente cliente nunca es una ruta a menos que lleve el marcador `@nexy csr`. Mantenga los componentes sin marcar en `src/components/`.
- Un marco de cliente a la vez.

```text
src/
├─ routes/
│  ├─ layout.nexy         document
│  ├─ index.nexy          page
│  └─ api/users.py        API handler
└─ components/Counter.tsx island
```

## Modo cliente (`useCSR = True`)

```python filename="nexyconfig.py"
class NexyConfig(NexyConfigModel):
    useFF = react()
    useCSR = True
```

- Las páginas son los archivos de su marco de cliente: `.tsx` para React, `.vue`, `.svelte`.
- Los archivos `.md` y `.mdx` siguen siendo rutas válidas: Nexy los representa en el servidor dentro del diseño del cliente, y el enrutador del cliente se hace cargo de la navegación desde allí.
- El diseño raíz de cualquier marco (`layout.tsx`, `layout.vue`, `layout.svelte`) posee `<!DOCTYPE html>`, `<html>`, `<head>` y `<body>`, al igual que el diseño raíz del Next.js App Router. Nexy lo renderiza en Node para la primera respuesta y el marco hidrata todo el documento. Consulte [layout.tsx](../../views/react/differences.md).
- Los archivos `.py` son controladores API servidos por FastAPI, junto a las rutas del cliente.
- No hay ningún archivo `.nexy`, ni tampoco `layout.nexy`.
- La navegación entre páginas se produce en el navegador.

```text
src/routes/
├─ layout.tsx             document
├─ index.tsx              page
├─ users.tsx              page
└─ api/users.py           API handler
```

## Una ruta CSR en un proyecto de servidor

Sí, un proyecto en modo servidor puede entregar un grupo de rutas al enrutador del cliente mientras que todas las demás páginas permanecen representadas en el servidor. Mantén `useCSR = False` y marca la ruta.

En una página `.nexy`, coloque `csr = True` al principio:

```nexy filename="src/rutas/dashboard/index.nexy"
---
csr = True
---
<h1>Dashboard</h1>
```

En una ruta marco, agregue `// @nexy csr` como primera línea:

```tsx filename="src/rutas/dashboard/index.tsx"
// @nexy csr
export default function Dashboard() {
  return <h1>Dashboard</h1>
}
```

La raíz `layout.nexy` todavía posee el documento de las páginas del servidor. Una ruta de marco marcada puede utilizar un diseño de marco en su propio directorio como propietario del documento:

```text
src/routes/layout.nexy              document for server pages
src/routes/index.nexy               server page
src/routes/dashboard/layout.tsx     document for the CSR group
src/routes/dashboard/index.tsx      CSR page
```

Nexy publica el modo de ruta en `meta.json` y la tabla de rutas. El navegador inicia el enrutador del cliente solo en rutas marcadas. Nexy escribe una entrada de cliente por grupo de rutas CSR, por lo que una página de servidor mantiene su propio HTML y una página CSR se hidrata en su lugar. Los enlaces, las acciones y `useBasePath` mantienen las mismas URL públicas en ambos lados.

Las comprobaciones de archivos imposibles aún se aplican: un archivo de cliente no marcado en `src/routes/` se rechaza, un proyecto totalmente cliente rechaza cada ruta `.nexy` y una página `.nexy` no puede compartir un directorio con una ruta CSR marcada. Mueva los componentes sin marcar a `src/components/`.

## lo que se rechaza

Nexy revisa el proyecto antes de `nx dev`, `nx start` y `nx build` y se detiene con la lista de archivos:

| Modo | Rechazado | Mensaje |
|---|---|---|
| servidor | `.tsx`, `.jsx`, `.vue` o `.svelte` sin marcar bajo `src/routes/` | marque la ruta con `@nexy csr`, mueva el componente a `src/components/` o establezca `useCSR = True` |
| servidor | una página `.nexy` en el mismo directorio que una ruta CSR marcada | mover la página `.nexy` o escribir la ruta como una página `.nexy` |
| cliente | cualquier archivo `.nexy` bajo `src/routes/` | escríbalos como componentes del marco o establezca `useCSR = False` |
| ambos | más de un marco de interfaz en `useFF` | `useFF must configure exactly one frontend framework` |
| cliente | `useRouter` (enrutador modular) | `useCSR requires file-based routing` |
| cliente | no `useFF` | `useCSR requires a client framework` |

Esta verificación ignora los archivos y carpetas que comienzan con `_` o `.`.

## cual

- **Contenido, marketing, documentos, sitios SEO**: modo servidor con islas.
- **Paneles y aplicaciones con navegación de cliente enriquecida**: modo cliente.
- **Un sitio de contenido con una sección similar a una aplicación**: modo servidor con un grupo de rutas CSR marcado.
- **Una API Python con una aplicación cliente en la parte superior**: modo cliente, con `.py` controladores al lado de las páginas.

## Próximos pasos

- [Diseños](layouts/README.md)
- [Representación](../../rendering/README.md)
- [Configuración](../../reference/config.md)
