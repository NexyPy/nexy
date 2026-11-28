# Servermodus und Clientmodus

Ein Nexy-Projekt wird entweder **vom Server gerendert** oder **vom Client weitergeleitet**, so wie ein Next.js-Projekt entweder auf dem Server gerenderte Seiten oder eine Client-App ist. `useCSR` in `nexyconfig.py` wählt. Im Servermodus können auch einzelne Routen in die Client-Navigation integriert werden.

## Servermodus (`useCSR = False`)

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel
from nexy.frontend import react


class NexyConfig(NexyConfigModel):
    useFF = react()
```

- Seiten sind `.nexy`-, `.md`- oder `.mdx`-Dateien unter `src/routes/`.
- Die Wurzel `layout.nexy` besitzt `<!DOCTYPE html>`, `<html>`, `<head>` und `<body>`.
- Client-Komponenten (React, Vue, Svelte, Solid oder Preact) sind als **Inseln** zulässig: Sie importieren eine von einer `.nexy`-Seite und sie wird im Browser angezeigt. Siehe [Inseln](../../rendering/islands.md).
- Eine Client-Komponente ist niemals eine Route, es sei denn, sie trägt die Markierung `@nexy csr`. Bewahren Sie nicht markierte Komponenten in `src/components/` auf.
- Jeweils ein Client-Framework.

```text
src/
├─ routes/
│  ├─ layout.nexy         document
│  ├─ index.nexy          page
│  └─ api/users.py        API handler
└─ components/Counter.tsx island
```

## Client-Modus (`useCSR = True`)

```python filename="nexyconfig.py"
class NexyConfig(NexyConfigModel):
    useFF = react()
    useCSR = True
```

- Seiten sind die Dateien Ihres Client-Frameworks: `.tsx` für React, `.vue`, `.svelte`.
- `.md`- und `.mdx`-Dateien bleiben gültige Routen: Nexy rendert sie auf dem Server im Client-Layout und der Client-Router übernimmt von dort aus die Navigation.
- Das Root-Layout eines beliebigen Frameworks (`layout.tsx`, `layout.vue`, `layout.svelte`) besitzt `<!DOCTYPE html>`, `<html>`, `<head>` und `<body>`, wie das Root-Layout des Next.js App Routers. Nexy rendert es in Node für die erste Antwort und das Framework hydratisiert das gesamte Dokument. Siehe [layout.tsx](../../views/react/differences.md).
- `.py`-Dateien sind API-Handler, die von FastAPI neben den Client-Routen bereitgestellt werden.
- Es gibt überhaupt keine `.nexy`-Datei und keine `layout.nexy`.
- Die Navigation zwischen den Seiten erfolgt im Browser.

```text
src/routes/
├─ layout.tsx             document
├─ index.tsx              page
├─ users.tsx              page
└─ api/users.py           API handler
```

## Eine CSR-Route in einem Serverprojekt

Ja, ein Projekt im Servermodus kann eine Routengruppe an den Client-Router übergeben, während alle anderen Seiten vom Server gerendert bleiben. Behalten Sie `useCSR = False` und markieren Sie die Route.

Fügen Sie auf einer `.nexy`-Seite `csr = True` in die Titelzeile ein:

```nexy filename="src/routes/dashboard/index.nexy"
---
csr = True
---
<h1>Dashboard</h1>
```

Fügen Sie in einer Framework-Route `// @nexy csr` als erste Zeile hinzu:

```tsx filename="src/routes/dashboard/index.tsx"
// @nexy csr
export default function Dashboard() {
  return <h1>Dashboard</h1>
}
```

Der Root `layout.nexy` besitzt weiterhin das Dokument für Serverseiten. Eine markierte Framework-Route kann ein Framework-Layout in ihrem eigenen Verzeichnis als Dokumentbesitzer verwenden:

```text
src/routes/layout.nexy              document for server pages
src/routes/index.nexy               server page
src/routes/dashboard/layout.tsx     document for the CSR group
src/routes/dashboard/index.tsx      CSR page
```

Nexy veröffentlicht den Routenmodus in `meta.json` und die Routentabelle. Der Browser startet den Client-Router nur auf markierten Routen. Nexy schreibt einen Client-Eintrag pro CSR-Routengruppe, sodass eine Serverseite ihren eigenen HTML-Code behält und eine CSR-Seite an Ort und Stelle bleibt. Links, Aktionen und `useBasePath` behalten auf beiden Seiten die gleichen öffentlichen URLs.

Die Prüfungen auf unmögliche Dateien gelten weiterhin: Eine nicht markierte Client-Datei unter `src/routes/` wird abgelehnt, ein vollständiges Client-Projekt lehnt jede `.nexy`-Route ab und eine `.nexy`-Seite kann kein Verzeichnis mit einer markierten CSR-Route teilen. Verschieben Sie nicht markierte Komponenten nach `src/components/`.

## Was wird abgelehnt

Nexy prüft das Projekt vor `nx dev`, `nx start` und `nx build` und stoppt mit der Liste der Dateien:

| Modus | Abgelehnt | Nachricht |
|---|---|---|
| Server | unmarkiert `.tsx`, `.jsx`, `.vue` oder `.svelte` unter `src/routes/` | Markieren Sie die Route mit `@nexy csr`, verschieben Sie die Komponente auf `src/components/` oder stellen Sie `useCSR = True` ein. |
| Server | eine `.nexy`-Seite im selben Verzeichnis wie eine markierte CSR-Route | Verschieben Sie die Seite `.nexy` oder schreiben Sie die Route als Seite `.nexy`. |
| Kunde | jede `.nexy`-Datei unter `src/routes/` | Schreiben Sie sie als Framework-Komponenten oder legen Sie fest `useCSR = False` |
| beides | mehr als ein Frontend-Framework in `useFF` | `useFF must configure exactly one frontend framework` |
| Kunde | `useRouter` (modularer Router) | `useCSR requires file-based routing` |
| Kunde | nein `useFF` | `useCSR requires a client framework` |

Dateien und Ordner, die mit `_` oder `.` beginnen, werden bei dieser Prüfung ignoriert.

## Welches

- **Inhalt, Marketing, Dokumente, SEO-First-Sites**: Servermodus mit Inseln.
- **Dashboards und Apps mit Rich-Client-Navigation**: Client-Modus.
- **Eine Content-Site mit einem App-ähnlichen Abschnitt**: Servermodus mit einer markierten CSR-Routengruppe.
- **Eine Python API mit einer Client-App oben**: Client-Modus, mit `.py` Handlern neben den Seiten.

## Nächste Schritte

- [Layouts](layouts/README.md)
- [Rendern](../../rendering/README.md)
- [Konfiguration](../../reference/config.md)
