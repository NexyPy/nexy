# Rendimiento

Qué hace `nx start` de forma predeterminada, qué activar y qué tan rápido comienza y responde un proyecto.

## Valores predeterminados

| Preocupación | Predeterminado | cambiarlo |
|---|---|---|
| Procesos | un Uvicorn trabajador por CPU en Linux y macOS, uno en Windows | `nx start` ejecuta la aplicación a través de Uvicorn |
| Compresión | apagado | `useGZip = {"minimum_size": 1000}` en [Configuración](../reference/config.md), o comprimir en el proxy inverso |
| Archivos estáticos | servido con `ETag` y `Last-Modified`, no `Cache-Control` | configurar el almacenamiento en caché de larga duración en el proxy inverso o CDN para paquetes hash |
| páginas HTML | renderizado por solicitud, sin caché | [ISR](../rendering/isr.md) con `revalidate = N` |
| Documentos API | solo desarrollo | `useDocs = True` también les sirve en producción. |
| Nodo en tiempo de ejecución | ninguno | `nx build` pre-renderiza componentes del cliente |

El interruptor de compresión de la tabla en `nexyconfig.py` y el ISR en una página:

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useGZip = {"minimum_size": 1000}
```

<!-- router:fbr,custom -->
```nexy filename="src/rutas/blog/index.nexy"
---
revalidate = 60
---
<h1>Rendered at most once per minute</h1>
```
<!-- /router -->

<!-- router:modular -->
ISR es un modo de páginas de archivos: en cada solicitud se representa una vista que devuelve un controlador.
<!-- /router -->

## Inicio, primera página y recompilar.

Cuánto tiempo lleva un proyecto con una `.nexy` página, mediana de 5 ejecuciones, cada una en un nuevo proceso Python:

| Medida | mediana | lo que cubre |
|---|---|---|
| Inicio | 460 ms | de un nuevo proceso a una aplicación lista para responder: importaciones, escaneo de rutas, compilación |
| Primera pagina | 554 ms | lo mismo, más la primera solicitud a `/` y su HTML |
| Recompilar una página | 1,8 ms | compilar la página nuevamente después de una edición, en un proceso que ya se ejecuta |

Medido en un AMD Ryzen 5 4500U, Linux, 6 CPU, Python 3.13.15. Recompilar es lo que hace `nx dev` para el lado Python de un cambio; la recarga a continuación agrega el observador, el mensaje HMR y el navegador.

Mide tu propia máquina con el script que escribió la tabla:

```bash
python scripts/measure_speed.py --runs 5
```

El flujo de trabajo `Speed` lo ejecuta en cada envío a `main` y escribe la misma tabla en el resumen de la ejecución, en un ejecutor Ubuntu alojado en GitHub.

### Recargar después de guardar

Cuánto tiempo tarda `nx dev` en mostrar una edición, desde que se escribe el archivo hasta el nuevo texto en el navegador, mediana de 5 ediciones:

| Medida | mediana | lo que cubre |
|---|---|---|
| Recargar una página `.nexy` | 98 ms | el observador, la compilación, el mensaje HMR, luego la página recupera su nuevo cuerpo |
| Recargar una página `.tsx` | 43 ms | Vigilante de Vite y React Actualización rápida, en un proyecto de cliente (`useCSR = True`) |

Medido en un Intel Core i5-10300H, Windows 11, 8 CPU, Python 3.13.2, Nodo 22.23.5. Cada edición se cronometra en una pestaña que ha cargado la página una vez. La recarga `.nexy` incluye los 50 ms que el observador espera hasta que se establezca un guardado.

Mida su propia máquina con el paquete de navegadores, que necesita Chromium, Node y pnpm:

```bash
python -m pytest tests/e2e/test_reload_budget.py -m e2e -s
```

La prueba falla cuando una mediana es superior a 1 segundo.

## Solicitudes por segundo

Una ejecución local, un Uvicorn trabajador, Windows, Python 3.13, conexiones de mantenimiento de actividad desde un Python generador de carga en la misma máquina. Trate las cifras como una base para comparar los cambios, no como un punto de referencia con respecto a otros marcos.

La ruta Nexy JSON de la tabla es este archivo:

<!-- router:fbr,custom -->
```python filename="src/rutas/api/ping.py"
async def GET():
    return {"ok": True}
```
<!-- /router -->

<!-- router:modular -->
```python filename="src/apps/ping_controller.py"
from nexy.decorators import Controller


@Controller("/api/ping")
class PingController:
    async def get(self):
        return {"ok": True}
```

Las cifras siguientes se midieron con la ruta del archivo. Mida un controlador de la misma manera antes de confiar en él.
<!-- /router -->

| Ruta | concurrencia | Solicitudes por segundo | p50 | p99 |
|---|---|---|---|---|
| Ruta JSON desnuda FastAPI | 16 | ~4,500 | 3,4 ms | 5,1 ms |
| Ruta Nexy JSON (`src/routes/api/ping.py`) | 16 | ~2,900 | 5,2 ms | 9,8 ms |
| Página Nexy SSR (16 KB, 16 componentes) | 1 | ~500 | 1,9 ms | 3,0 ms |
| Página Nexy SSR (16 KB, 16 componentes) | 64 | ~670 | 94 ms | 126 ms |

Leyendo la tabla:

- Las propias capas de Nexy (contexto de ruta, middleware) cuestan aproximadamente un tercio del rendimiento de una ruta simple FastAPI.
- Una página renderizada por un servidor cuesta alrededor de 2 ms de CPU, repartidos en aproximadamente 16 renderizaciones de plantillas (una por componente). Las páginas con menos componentes son proporcionalmente más baratas.
- El rendimiento aumenta con los trabajadores. En Linux, `nx start` ya inicia uno por CPU.

## Consejos prácticos

1. Coloque Nginx, Caddy o la ventaja de su plataforma al frente: TLS, HTTP/2, Brotli y el almacenamiento en caché de larga duración para `/__nexy__/client/` activos son sus puntos fuertes. Consulte [Implementar](README.md).
2. Utilice [ISR](../rendering/isr.md) para páginas que cambian menos de una vez por minuto.
3. Hidrátate lentamente con [islas](../rendering/islands.md) para que la primera carga envíe menos JavaScript.
4. Mantenga un número razonable de `.nexy` componentes por página: cada uno es una plantilla de representación independiente.
5. Mide tus propias rutas. Un generador de carga local que mantenga vivas las conexiones es suficiente para comparar dos versiones de una página.

Consejo 1 con Nginx: los paquetes de clientes con hash se almacenan en caché durante un año, el resto va a Nexy.

```nginx filename="/etc/nginx/conf.d/my-app.conf"
server {
    listen 443 ssl http2;
    server_name example.com;

    location /__nexy__/client/ {
        proxy_pass http://127.0.0.1:3000;
        add_header Cache-Control "public, max-age=31536000, immutable";
    }

    location / {
        proxy_pass http://127.0.0.1:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## Próximos pasos

- [Implementar](README.md)
- [Representación](../rendering/README.md)
- [Configuración](../reference/config.md)
