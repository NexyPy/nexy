# configuración

La configuración es una clase en `nexyconfig.py` en la raíz del proyecto. Nexy lo carga desde el directorio en el que se ejecuta; un proyecto sin el archivo utiliza los valores predeterminados.

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel
from nexy.frontend import react


class NexyConfig(NexyConfigModel):
    useFF = react()
    usePort = 3000
    useTitle = "My App"
    useAliases = {"@": "src"}
```

## Servidor

| campo | Predeterminado | Significado |
|---|---|---|
| `usePort` | `3000` | puerto para `dev` y `start` |
| `useHost` | `"0.0.0.0"` | dirección de enlace |
| `useSslKeyfile`, `useSslCertfile` | `None` | servir HTTPS directamente |
| `useDevTools` | `True` | la barra de herramientas `nexy dev` agrega a cada página (información de la página, rutas, errores, configuración); `False` lo elimina. Nunca presente en producción. |
| `usePoweredByHeader` | `True` | agregue `x-powered-by: Nexy <version>` a cada respuesta HTTP; `False` omite el encabezado. Se mantiene un encabezado que la propia aplicación establece |
| `useHealth` | `False` | servir `GET /health/live` y `GET /health/ready` para balanceadores de carga y sondas de Kubernetes; consulte [Implementar](../deployment/README.md#built-in-endpoints) |
| `useMaxBodySize` | `1048576` | el cuerpo de solicitud más grande que lee un trabajador, en bytes (1 MiB); uno más grande es `413`, y `0` desactiva el límite. Levántelo para una ruta que requiera carga de archivos. |
| `useSiteUrl` | `None` | el origen público del sitio, como `"https://example.com"`; una vez colocada, Nexy sirve a `/sitemap.xml` y `/robots.txt`. Consulte [Mapa del sitio y robots.txt](../guides/sitemap.md) |
| `useWorkers` | `0` | procesa `nx start` ejecuciones; `0` es uno por CPU en Linux y macOS, uno en Windows |
| `useCSR` | `False` | modo de enrutamiento del lado del cliente; `.nexy` rutas están deshabilitadas |
| `useBasePath` | `None` | prefijo público para toda la aplicación, como `"/app"`; las solicitudes fuera de él responden a 404, y los enlaces generados, las rutas de clientes, las llamadas a la acción y los activos llevan el prefijo. Consulte [Implementar](../deployment/README.md#serve-under-a-sub-path) |
| `useImageWidths` | `[320, 640, 960, 1280]` | anchos de píxeles `nx build` genera para imágenes locales; la conversión necesita `Pillow`, y sin él las imágenes mantienen su URL original. Ver [Imagen](../routing/fbr/navigation/linking-and-navigating.md#image) |
| `useISRCache` | `None` | Almacén ISR: `None` o `"memory"` para un proceso, `"file"` para un host, `"redis"` para varios trabajadores, un mapeo con `type` y opciones, o un objeto con `get`, `set` y `invalidate`. Ver [ISR](../rendering/isr.md#choose-a-store) |

## Módulos

| campo | Predeterminado | Significado |
|---|---|---|
| `useModuleRegistry` | `"https://registry.nexypy.dev"` | La URL base `nx add` se lee al instalar `@scope/name`; Solo https, con http en bucle invertido para un registro local |
| `useRequireSignedModules` | `False` | rechazar una liberación sin una firma verificada; consulte [Instalar módulos](../guides/install-modules.md#set-the-registry-and-its-trust-rules) |

## Base de datos

| campo | Predeterminado | Significado |
|---|---|---|
| `useORM` | `None` | el ORM del proyecto: `"SQLModel"`, `"SQLAlchemy"` o `"Tortoise-ORM"`. `nx new` lo escribe y `nx migrate` elige Alembic o Aerich de él; sin él, `nx migrate` toma el primer ORM instalado. Ver [Bases de datos](../guides/databases.md#migrations) |

## Rutas

| campo | Predeterminado | Significado |
|---|---|---|
| `useRouter` | `None` | una `APIRouter` instancia o clase montada junto a las rutas basadas en archivos; `None` significa basado únicamente en archivos |
| `excludeDirs` | `["templates", "extension", "docs"]` | directorios omitidos al escanear rutas |
| `useAliases` | `None` | importar alias, p. `{"@": "src"}` (`@/components/Counter.tsx` significa `src/components/Counter.tsx`); `nx new` escribe el que elegiste, y Vite y `tsconfig.json` lo siguen |

## Interfaz

| campo | Predeterminado | Significado |
|---|---|---|
| `useFF` | `None` | fábrica de marco de cliente: `react()`, `vue()`, `svelte()`, `solid()`, `preact()` |
| `useVite` | `True` | crear y servir paquetes de clientes con Vite |
| `useMarkdownExtensions` | `[]` | extensiones adicionales para el renderizado `.md`/`.mdx` |
| `useWatchExtensions` | `None` | extensiones adicionales que observa el servidor de desarrollo |
| `useWatchExcludePatterns` | `None` | patrones globales que el servidor de desarrollo ignora |

> **Es bueno saberlo**: `NexyConfigModel` declara `useVite = False`; el tiempo de ejecución `Config` predeterminado es `True`.

## Nombres de archivos reservados

Cada campo agrega extensiones a un rol reservado. `useLayoutExtensions = ["md"]` hace que `layout.md` esté reservado, exactamente como `layout.nexy`.

| campo | Agrega extensiones a |
|---|---|
| `useLayoutExtensions` | `layout.*` |
| `useNotFoundExtensions` | `notfound.*` |
| `useErrorsExtensions` | `errors.*` |
| `useForbiddenExtensions` | `forbidden.*` |
| `useUnauthorizedExtensions` | `unauthorized.*` |
| `useLoadingExtensions` | `loading.*` |

## Documentación API

| campo | Predeterminado | Significado |
|---|---|---|
| `useDocs` | `"dev"` | donde se sirven la página de referencia de Scalar y `/openapi.json`: `"dev"` solo en `nx dev`, `True` en producción también (el esquema enumera todas las rutas y acciones del servidor), `False` en ninguna parte |
| `useAutoescape` | `True` | Escape HTML de cada `{{ value }}` en una plantilla `.nexy`; componentes, `children` y `| safe` mantienen el marcado. `False` restaura el comportamiento anterior |
| `useDocsUrl` | `"/docs"` | ruta de la página de referencia de API |
| `useRedocsUrl` | `"/redocs"` | declarado pero no se monta ninguna ruta |
| `useTitle` | `"Nexy App"` | OpenAPI título y título de página (`"Nexy"` en `NexyConfigModel`) |

### Gratis `/docs` para una página del proyecto

La referencia de API responde `/docs` antes de cualquier ruta, por lo que `src/routes/docs.nexy` o `src/routes/docs/[[...slug]].nexy` nunca se sirven allí. `nx dev` y `nx start` nombran dicha página al inicio. Mover la referencia con `useDocsUrl`:

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useDocsUrl = "/api-reference"
```

O apáguelo con `useDocs = False`, que también deja de servir `/openapi.json`. Mientras la referencia esté encendida, mantenga las rutas del proyecto fuera de ese camino.

## software intermedio

| campo | Predeterminado | Significado |
|---|---|---|
| `useMiddlewares` | `[]` | Clases de middleware ASGI |
| `useCORS` | `None` | kwargs para `CORSMiddleware` |
| `useGZip` | `None` | kwargs por `GZipMiddleware` |
| `useTrustedHost` | `None` | kwargs por `TrustedHostMiddleware` |
| `useSession` | `None` | kwargs para `SessionMiddleware` |
| `useAuth` | `None` | configuración del middleware de autenticación |
| `useHTTPSRedirect` | `False` | redirigir HTTP a HTTPS |
| `useRateLimit` | `None` | las solicitudes que una dirección de cliente puede enviar por ventana, como `{"requests": 60, "per": 60}`; uno más es un `429` con `Retry-After`, y `"paths": ["/api/"]` limita solo esos prefijos. Cada trabajador cuenta por sí solo. Consulte [Limitación de velocidad](../guides/middleware-and-security.md#rate-limiting) |

## Markdown

| campo | Predeterminado | Significado |
|---|---|---|
| `useTocDepth` | `"2-6"` | niveles de encabezado incluidos en la tabla de contenido |
| `useTocTitle` | `"Table of Contents"` | Título del TOC |
| `useTocAuto` | `True` | generar la tabla de contenidos para Markdown páginas |

## Rutas fuera del árbol de archivos

Construye un FastAPI `APIRouter` y móntalo con `useRouter`. Se sirve junto a las rutas basadas en archivos:

```python filename="nexyconfig.py"
from fastapi import APIRouter
from nexy.core.models import NexyConfigModel

router = APIRouter()


@router.get("/health")
def health():
    return {"status": "ok"}


class NexyConfig(NexyConfigModel):
    useRouter = router
```

Los valores predeterminados anteriores se leen desde `nexy/core/config.py`.

## Declarado, aún no leído

Estos campos existen en `NexyConfigModel` pero ningún código los consume. Configurarlos no tiene ningún efecto:

`useViteDevUrl`, `useRTL`.

## Próximos pasos

- [i18n](../guides/i18n.md): internacionalización
- [Frontend](../guides/frontend.md): `useFF` y la compilación del cliente
- [Implementar](../deployment/README.md): opciones de producción
