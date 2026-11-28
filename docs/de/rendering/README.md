# Rendern

Das Rendern beantwortet eine Frage: **Wer produziert den HTML-Code und wann**. Nexy hat vier Antworten und eine Standardantwort.

**Nicht sicher? Behalten Sie SSR bei.** Ändern Sie eine Seite nur, wenn Sie den Grund nennen können: Inhalt, der sich selten ändert (ISR), ein Widget, das den Browser benötigt (Insel) oder App-ähnliche Navigation (CSR).

<!-- router:modular -->
> [!NOTE]
> Der modulare Router rendert jede Ansicht auf dem Server, mit Inseln, auf denen eine Ansicht sie hält. ISR und CSR sind Modi von Dateiseiten: Sie benötigen den dateibasierten Router.
<!-- /router -->

## Wie es funktioniert

```diagram filename="Wer erstellt den HTML-Code und wann?"
SSR       request ──► server renders ────────────────► HTML ──► browser
ISR       request ──► cached HTML? ──► browser, regenerated in the background
CSR       request ──► document rendered by the server ──► browser takes over navigation
Islands   request ──► server renders the page ──► one widget hydrates on demand
```

## Die vier Modi

| | SSR | ISR | CSR | Inseln |
|---|---|---|---|---|
| Daten werden gelesen | auf jede Anfrage | bei jeder Regeneration | im Browser | auf jede Anfrage |
| Der HTML-Code stammt von | Der Server | der Server, dann ein Cache | Der Server für das erste Dokument, der Browser danach | Der Server |
| JavaScript | nur für Inseln | nur für Inseln | das Framework-Bundle | nur die Insel |
| Flüssigkeitszufuhr | keine | keine | das gesamte Dokument | die Insel |
| Cache | keine | pro URL, im Speicher | keine | keine |
| Beschlossen von | Standard | `revalidate = N` auf der Seite | `useCSR = True` oder eine Routenmarkierung | `directive` auf der Komponente |
| Getreide | Seite | Seite | Projekt oder markierte Route | Komponente |

## Rendering-Lebenszyklus

Zwei Fakten erklären die meisten Überraschungen.

1. **Ein Projekt hat einen Standardmodus.** `useCSR` wählt zwischen Servermodus (SSR, ISR, Inseln, `.nexy`, `.md`, `.mdx` Routen) und Clientmodus (Framework-Routen und ein Client-Router). Der Servermodus kann immer noch eine Route in CSR wählen: siehe [Servermodus und Clientmodus](../routing/fbr/modes.md).
2. **Im Servermodus ist der Modus pro Seite.** Eine Seite kann mit `revalidate` zwischengespeichert werden, eine andere kann eine Insel enthalten, eine dritte kann sich für CSR entscheiden.

Im Client-Modus wird immer noch ein echtes Dokument gesendet: Nexy rendert es in Node für die erste Antwort, dann übernimmt der Browser die Navigation. Eine CSR-Seite ist keine leere Seite, die auf ein Paket wartet.

<!-- router:fbr -->
## Eine CSR-Route in einem Serverprojekt

Ein Serverprojekt kann eine Routengruppe an den Browser übergeben, während die anderen Seiten vom Server gerendert bleiben. Markieren Sie die Seite, behalten Sie `useCSR = False` bei und Nexy startet den Client-Router nur auf dieser Route.

Für eine `.nexy`-Seite:

```nexy filename="src/routes/dashboard/index.nexy"
---
csr = True
---
<h1>Dashboard</h1>
```

Für eine Rahmenroute:

```tsx filename="src/routes/dashboard/index.tsx"
// @nexy csr
export default function Dashboard() {
  return <h1>Dashboard</h1>
}
```

Der erste HTML-Code einer markierten Route ist echter Inhalt, kein leeres Dokument. Im Servermodus besitzt ein Framework-Layout in der Route-Gruppe das Dokument, während das Stammverzeichnis `layout.nexy` weiterhin jede nicht markierte Serverseite besitzt. Nexy schreibt einen Client-Eintrag für jede markierte Routengruppe und hält Aktionen, Links und `useBasePath` über die Grenze hinweg konsistent.
<!-- /router -->

## Wann zu verwenden

- **Inhalt, Marketing, Dokumentation**: SSR plus ISR, wenn sich der Inhalt selten ändert.
- **Eine überwiegend statische Seite mit einem interaktiven Widget**: SSR mit einer Insel.
- **Dashboards, Editoren, App-ähnliche Navigation**: CSR.
- **Eine Seite, die ständig gelesen und selten geändert wird**: ISR.

## Konfiguration

| Modus | Wo |
|---|---|
| SSR | nirgendwo: Es ist die Standardeinstellung |
| ISR | `revalidate = 60` im Titelblatt einer `.nexy`-Seite |
| CSR | `useCSR = True` in `nexyconfig.py` mit `useFF` gesetzt, oder `csr = True` / `// @nexy csr` auf einer Route in einem Serverprojekt |
| Inseln | `directive="client:visible"` auf dem Komponenten-Tag |

## Beispiel

<!-- router:fbr,custom -->
```nexy filename="src/routes/blog/index.nexy"
---
revalidate = 60
---
<h1>Rendered at most once per minute</h1>
```

Die gleiche Seite ohne die Frontmatter-Zeile ist SSR.
<!-- /router -->

<!-- router:modular -->
```nexy filename="src/apps/sales_view.nexy"
---
from "@/components/Chart.tsx" import Chart
---
<h1>Rendered on every request</h1>
<Chart directive="client:visible" />
```

Die Ansicht ist SSR und die Karte ist eine Insel, die beim Scrollen in die Ansicht hydratisiert.
<!-- /router -->

## Einschränkungen

- **Es gibt keinen SSG-Modus.** Nexy rendert HTML zur Erstellungszeit vor (Komponenten-HTML, Clientdokumente), liest es jedoch immer über den Server zurück: kein Exportbefehl, kein eigenständiger Ordner zum statischen Hosten. Für eingefrorene Inhalte verwenden Sie ISR mit einem langen Fenster.
- **ISR ist kein CDN.** Der Cache befindet sich in dem Prozess, der die Seite rendert; Mehrere Arbeiter halten mehrere Caches. Siehe [ISR](isr.md).
- **CSR ist der Projektstandard, mit einer Ausnahme auf Routenebene.** Im Servermodus kann sich eine Route mit `csr = True` oder `@nexy csr` für CSR entscheiden; Der Rest des Projekts bleibt vom Server gerendert. Siehe [Servermodus und Clientmodus](../routing/fbr/modes.md).
- **Inseln befeuchten die Insel, nicht die Seite.** Eine Seite, deren Inseln alle voneinander abhängen, ist eine getarnte CSR-Seite.

## Nächste Schritte

- [SSR](ssr.md): die Standardeinstellung
- [ISR](isr.md): Eine Seite pro URL zwischenspeichern
- [CSR](csr.md): Handnavigation zum Browser
- [Inseln](islands.md): Hydrat ein Widget
- [Leistung](../deployment/performance.md)
