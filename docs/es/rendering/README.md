# Representación

El renderizado responde a una pregunta: **quién produce el HTML y cuándo**. Nexy tiene cuatro respuestas y una predeterminada.

**¿No estás seguro? Mantenga SSR.** Cambie una página solo cuando pueda nombrar el motivo: contenido que rara vez cambia (ISR), un widget que necesita el navegador (isla) o navegación similar a una aplicación (CSR).

<!-- router:modular -->
> [!NOTE]
> El enrutador modular representa todas las vistas en el servidor, con islas donde las contiene una vista. ISR y CSR son modos de páginas de archivos: necesitan el enrutador basado en archivos.
<!-- /router -->

## como funciona

```diagram filename="¿Quién produce el HTML y cuándo?"
SSR       request ──► server renders ────────────────► HTML ──► browser
ISR       request ──► cached HTML? ──► browser, regenerated in the background
CSR       request ──► document rendered by the server ──► browser takes over navigation
Islands   request ──► server renders the page ──► one widget hydrates on demand
```

## Los cuatro modos

| | RSS | ISR | RSE | Islas |
|---|---|---|---|---|
| Se leen los datos | en cada solicitud | en cada regeneración | en el navegador | en cada solicitud |
| El HTML proviene de | el servidor | el servidor, luego un caché | el servidor para el primer documento, el navegador después | el servidor |
| JavaScript | solo para islas | solo para islas | el paquete de marco | solo la isla |
| Hidratación | ninguno | ninguno | todo el documento | la isla |
| caché | ninguno | por URL, en memoria | ninguno | ninguno |
| Decidido por | predeterminado | `revalidate = N` en la página | `useCSR = True` o un marcador de ruta | `directive` en el componente |
| grano | página | página | proyecto o ruta marcada | componente |

## Ciclo de vida de renderizado

Dos hechos explican la mayoría de las sorpresas.

1. **Un proyecto tiene un modo predeterminado.** `useCSR` elige entre el modo servidor (SSR, ISR, islas, `.nexy`, `.md`, `.mdx` rutas) y el modo cliente (rutas de marco y un enrutador cliente). El modo servidor aún puede optar por una ruta hacia CSR: consulte [modo servidor y modo cliente](../routing/fbr/modes.md).
2. **Dentro del modo de servidor, el modo es por página.** Una página se puede almacenar en caché con `revalidate`, otra puede contener una isla y una tercera puede optar por CSR.

El modo cliente aún envía un documento real: Nexy lo representa en Node para la primera respuesta, luego el navegador se hace cargo de la navegación. Una página de CSR no es una página en blanco esperando un paquete.

<!-- router:fbr -->
## Una ruta CSR en un proyecto de servidor

Un proyecto de servidor puede entregar un grupo de rutas al navegador mientras sus otras páginas permanecen representadas en el servidor. Marque la página, mantenga `useCSR = False` y Nexy iniciará el enrutador del cliente solo en esa ruta.

Para una página `.nexy`:

```nexy filename="src/rutas/dashboard/index.nexy"
---
csr = True
---
<h1>Dashboard</h1>
```

Para una ruta marco:

```tsx filename="src/rutas/dashboard/index.tsx"
// @nexy csr
export default function Dashboard() {
  return <h1>Dashboard</h1>
}
```

El primer HTML de una ruta marcada es contenido real, no un documento vacío. En el modo de servidor, un diseño de marco en el grupo de rutas es propietario del documento, mientras que la raíz `layout.nexy` aún posee todas las páginas del servidor sin marcar. Nexy escribe una entrada de cliente para cada grupo de rutas marcado y mantiene acciones, enlaces y `useBasePath` consistentes en todos los límites.
<!-- /router -->

## cuando usar

- **Contenido, marketing, documentación**: SSR, más ISR cuando el contenido rara vez cambia.
- **Una página mayoritariamente estática con un widget interactivo**: SSR con una isla.
- **Paneles de control, editores, navegación tipo aplicación**: RSE.
- **Una página leída constantemente y rara vez cambiada**: ISR.

## Configuración

| Modo | donde |
|---|---|
| RSS | en ninguna parte: es el valor predeterminado |
| ISR | `revalidate = 60` en la portada de una página `.nexy` |
| RSE | `useCSR = True` en `nexyconfig.py` con `useFF` configurado, o `csr = True` / `// @nexy csr` en una ruta en un proyecto de servidor |
| Islas | `directive="client:visible"` en la etiqueta del componente |

## Ejemplo

<!-- router:fbr,custom -->
```nexy filename="src/rutas/blog/index.nexy"
---
revalidate = 60
---
<h1>Rendered at most once per minute</h1>
```

La misma página sin la primera línea es SSR.
<!-- /router -->

<!-- router:modular -->
```nexy filename="src/apps/sales_view.nexy"
---
from "@/components/Chart.tsx" import Chart
---
<h1>Rendered on every request</h1>
<Chart directive="client:visible" />
```

La vista es SSR y el gráfico es una isla que se hidrata cuando aparece en la vista.
<!-- /router -->

## Limitaciones

- **No hay modo SSG.** Nexy preprocesa HTML en el momento de la compilación (componentes HTML, documentos del cliente), pero siempre lo lee a través del servidor: sin comando de exportación, sin carpeta independiente para alojar estáticamente. Para contenido congelado, utilice ISR con una ventana larga.
- **ISR no es una CDN.** El caché reside en el proceso que representa la página; varios trabajadores mantienen varios cachés. Véase [ISR](isr.md).
- **CSR es el valor predeterminado del proyecto, con una excepción a nivel de ruta.** En modo servidor, una ruta puede optar por CSR con `csr = True` o `@nexy csr`; el resto del proyecto permanece renderizado en el servidor. Consulte [modo servidor y modo cliente](../routing/fbr/modes.md).
- **Las islas hidratan la isla, no la página.** Una página cuyas islas dependen unas de otras es una página de RSC disfrazada.

## Próximos pasos

- [SSR](ssr.md): el valor predeterminado
- [ISR](isr.md): almacena en caché una página por URL
- [CSR](csr.md): navegación manual al navegador
- [Islas](islands.md): hidratar un widget
- [Rendimiento](../deployment/performance.md)
