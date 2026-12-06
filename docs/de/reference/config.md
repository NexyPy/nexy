# Konfig

Konfiguration ist eine Klasse in `nexyconfig.py` im Projektstamm. Nexy lädt es aus dem Verzeichnis, in dem es ausgeführt wird; Ein Projekt ohne die Datei verwendet die Standardeinstellungen.

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel
from nexy.frontend import react


class NexyConfig(NexyConfigModel):
    useFF = react()
    usePort = 3000
    useTitle = "My App"
    useAliases = {"@": "src"}
```

## Server

| Feld | Standard | Bedeutung |
|---|---|---|
| `usePort` | `3000` | Port für `dev` und `start` |
| `useHost` | `"0.0.0.0"` | Bindungsadresse |
| `useSslKeyfile`, `useSslCertfile` | `None` | HTTPS direkt bereitstellen |
| `useDevTools` | `True` | die Symbolleiste `nexy dev` fügt zu jeder Seite hinzu (Seiteninformationen, Routen, Fehler, Konfiguration); `False` entfernt es. Niemals in der Produktion vorhanden |
| `usePoweredByHeader` | `True` | `x-powered-by: Nexy <version>` zu jeder HTTP-Antwort hinzufügen; `False` lässt den Header weg. Ein von der Anwendung selbst festgelegter Header wird beibehalten |
| `useHealth` | `False` | dienen `GET /health/live` und `GET /health/ready` für Load Balancer und Kubernetes-Probes; siehe [Bereitstellen](../deployment/README.md#built-in-endpoints) |
| `useMaxBodySize` | `1048576` | der größte Anforderungstext, den ein Worker liest, in Bytes (1 MiB); ein größerer Wert ist ein `413`, und `0` schaltet die Begrenzung aus. Erhöhen Sie es für eine Route, die Datei-Uploads ermöglicht |
| `useSiteUrl` | `None` | die öffentliche Herkunft der Website, z. B. `"https://example.com"`; Einmal gesetzt, bedient Nexy `/sitemap.xml` und `/robots.txt`. Siehe [Sitemap und robots.txt](../guides/sitemap.md) |
| `useWorkers` | `0` | Prozesse `nx start` läuft; `0` ist einer pro CPU unter Linux und macOS, einer unter Windows |
| `useCSR` | `False` | Client-seitiger Routing-Modus; `.nexy` Routen sind deaktiviert |
| `useBasePath` | `None` | öffentliches Präfix für die gesamte Anwendung, z. B. `"/app"`; Anfragen außerhalb antworten mit 404 und generierte Links, Client-Routen, Aktionsaufrufe und Assets tragen das Präfix. Siehe [Bereitstellen](../deployment/README.md#serve-under-a-sub-path) |
| `useImageWidths` | `[320, 640, 960, 1280]` | Pixelbreiten `nx build` werden für lokale Bilder generiert; Die Konvertierung erfordert `Pillow`, und ohne diese Konvertierung behalten Bilder ihre ursprüngliche URL. Siehe [Bild](../routing/fbr/navigation/linking-and-navigating.md#image) |
| `useISRCache` | `None` | ISR-Speicher: `None` oder `"memory"` für einen Prozess, `"file"` für einen Host, `"redis"` für mehrere Worker, eine Zuordnung mit `type` und Optionen oder ein Objekt mit `get`, `set` und `invalidate`. Siehe [ISR](../rendering/isr.md#choose-a-store) |

## Module

| Feld | Standard | Bedeutung |
|---|---|---|
| `useModuleRegistry` | `"https://registry.nexypy.dev"` | Basis-URL `nx add` wird bei der Installation von `@scope/name` gelesen; Nur https, mit Loopback-http für eine lokale Registrierung |
| `useRequireSignedModules` | `False` | eine Freigabe ohne beglaubigte Unterschrift verweigern; siehe [Module installieren](../guides/install-modules.md#set-the-registry-and-its-trust-rules) |

## Datenbank

| Feld | Standard | Bedeutung |
|---|---|---|
| `useORM` | `None` | das ORM des Projekts: `"SQLModel"`, `"SQLAlchemy"` oder `"Tortoise-ORM"`. `nx new` schreibt es und `nx migrate` wählt Alembic oder Aerich daraus aus; ohne es nimmt `nx migrate` den ersten installierten ORM. Siehe [Datenbanken](../guides/databases.md#migrations) |

## Routen

| Feld | Standard | Bedeutung |
|---|---|---|
| `useRouter` | `None` | eine `APIRouter` Instanz oder Klasse, die neben den dateibasierten Routen gemountet ist; `None` bedeutet nur dateibasiert |
| `excludeDirs` | `["templates", "extension", "docs"]` | Beim Scannen von Routen werden Verzeichnisse übersprungen |
| `useAliases` | `None` | Aliase importieren, z.B. `{"@": "src"}` (`@/components/Counter.tsx` bedeutet `src/components/Counter.tsx`); `nx new` schreibt die von Ihnen gewählte, und Vite und `tsconfig.json` folgen ihr |

## Frontend

| Feld | Standard | Bedeutung |
|---|---|---|
| `useFF` | `None` | Client-Framework-Fabrik: `react()`, `vue()`, `svelte()`, `solid()`, `preact()` |
| `useVite` | `True` | Erstellen und Bereitstellen von Client-Bundles mit Vite |
| `useMarkdownExtensions` | `[]` | Zusätzliche Erweiterungen für das Rendern von `.md`/`.mdx`. |
| `useWatchExtensions` | `None` | Zusätzliche Erweiterungen, die der Entwicklungsserver überwacht |
| `useWatchExcludePatterns` | `None` | Glob-Muster, die der Entwicklungsserver ignoriert |

> **Gut zu wissen**: `NexyConfigModel` erklärt `useVite = False`; Der Standardwert für die Laufzeit `Config` ist `True`.

## Reservierte Dateinamen

Jedes Feld fügt einer reservierten Rolle Erweiterungen hinzu. `useLayoutExtensions = ["md"]` macht `layout.md` reserviert, genau wie `layout.nexy`.

| Feld | Fügt Erweiterungen hinzu |
|---|---|
| `useLayoutExtensions` | `layout.*` |
| `useNotFoundExtensions` | `notfound.*` |
| `useErrorsExtensions` | `errors.*` |
| `useForbiddenExtensions` | `forbidden.*` |
| `useUnauthorizedExtensions` | `unauthorized.*` |
| `useLoadingExtensions` | `loading.*` |

## API-Dokumentation

| Feld | Standard | Bedeutung |
|---|---|---|
| `useDocs` | `"dev"` | wo die Scalar-Referenzseite und `/openapi.json` bereitgestellt werden: `"dev"` nur auf `nx dev`, `True` auch in der Produktion (das Schema listet jede Route und Serveraktion auf), `False` nirgendwo |
| `useAutoescape` | `True` | HTML-Escape jedes `{{ value }}` in einer `.nexy`-Vorlage; Komponenten, `children` und `| safe` bleiben Markup. `False` stellt das alte Verhalten wieder her |
| `useDocsUrl` | `"/docs"` | Pfad der API-Referenzseite |
| `useRedocsUrl` | `"/redocs"` | deklariert, aber keine Route gemountet |
| `useTitle` | `"Nexy App"` | OpenAPI Titel und Seitentitel (`"Nexy"` in `NexyConfigModel`) |

### Kostenlos `/docs` für eine Seite des Projekts

Die API-Referenz antwortet `/docs` vor jeder Route, daher wird `src/routes/docs.nexy` oder `src/routes/docs/[[...slug]].nexy` dort nie bereitgestellt. `nx dev` und `nx start` benennen eine solche Seite beim Start. Verschieben Sie die Referenz mit `useDocsUrl`:

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useDocsUrl = "/api-reference"
```

Oder schalten Sie es mit `useDocs = False` aus, wodurch auch die Bereitstellung von `/openapi.json` beendet wird. Halten Sie die Routen des Projekts bei aktivierter Referenz von diesem Pfad fern.

## Middleware

| Feld | Standard | Bedeutung |
|---|---|---|
| `useMiddlewares` | `[]` | ASGI-Middleware-Klassen |
| `useCORS` | `None` | Kwargs für `CORSMiddleware` |
| `useGZip` | `None` | Kwargs für `GZipMiddleware` |
| `useTrustedHost` | `None` | Kwargs für `TrustedHostMiddleware` |
| `useSession` | `None` | Kwargs für `SessionMiddleware` |
| `useAuth` | `None` | Authentifizierungs-Middleware-Konfiguration |
| `useHTTPSRedirect` | `False` | HTTP auf HTTPS umleiten |
| `useRateLimit` | `None` | die Anfragen, die eine Client-Adresse pro Fenster senden kann, z. B. `{"requests": 60, "per": 60}`; eine weitere ist ein `429` mit `Retry-After`, und `"paths": ["/api/"]` beschränkt nur diese Präfixe. Jeder Arbeiter zählt für sich. Siehe [Ratenbegrenzung](../guides/middleware-and-security.md#rate-limiting) |

## Markdown

| Feld | Standard | Bedeutung |
|---|---|---|
| `useTocDepth` | `"2-6"` | Überschriftenebenen im Inhaltsverzeichnis |
| `useTocTitle` | `"Table of Contents"` | Inhaltsverzeichnis-Titel |
| `useTocAuto` | `True` | Generieren Sie das Inhaltsverzeichnis für Markdown Seiten |

## Routen außerhalb des Dateibaums

Baue ein FastAPI `APIRouter` und montiere es mit `useRouter`. Es wird neben den dateibasierten Routen bereitgestellt:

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

Die oben genannten Standardwerte werden aus `nexy/core/config.py` gelesen.

## Deklariert, noch nicht gelesen

Diese Felder sind in `NexyConfigModel` vorhanden, aber kein Code nutzt sie. Das Festlegen hat keine Auswirkung:

`useViteDevUrl`, `useRTL`.

## Nächste Schritte

- [i18n](../guides/i18n.md): Internationalisierung
- [Frontend](../guides/frontend.md): `useFF` und der Client-Build
- [Deployment](../deployment/README.md): Produktionsoptionen
