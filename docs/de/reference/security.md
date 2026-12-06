# Sicherheit

Wie Nexy die eigene Angriffsfläche klein hält, welche Versionen es benötigt und wie man ein Projekt überprüft.

## Versionsböden

Nexy hängt von FastAPI, Starlette, Jinja2, Vite und React ab. Ein Boden ist die niedrigste Version, die Nexy zulässt; Jeder beantwortet einen veröffentlichten Ratgeber.

| Paket | Boden | Warum |
|---|---|---|
| `starlette` | 1.3.1 | CVE-2026-48710 (BadHost, behoben in 1.0.1): Ein manipulierter `Host`-Header ändert den Pfad, den Starlette an die Middleware meldet, wodurch die auf `request.url.path` geschriebene Autorisierung umgangen wird; als von CISA ausgenutzt aufgeführt. CVE-2026-48817 und CVE-2026-48818 (Anforderungsversand, `StaticFiles` unter Windows, behoben in 1.1.0), CVE-2026-54282 (Anforderungspfad nicht validiert, 1.3.0) und CVE-2026-54283 (`request.form()` Grenzwerte, 1.3.1). |
| `python-dotenv` | 1.2.2 | CVE-2026-28684, im Reader wird die Datei `.env` `nx migrate` geladen |
| `fastapi` | 0,133,0 | die erste Version, die ein festes Starlette akzeptiert |
| `jinja2` | 3.1.6 | Sandbox-Flucht durch den `attr`-Filter (CVE-2025-27516) |
| `vite` (Gerüstprojekte) | 6.4.5 | `server.fs.deny` umgeht (CVE-2026-53571 auf alternativen Windows-Pfaden; GHSA-rq7h-c2jc-7f22, behoben in 6.4.4; GHSA-8g5g-mxqh-grgj, eine Abfrageumgehung, die 6.4.4 selbst mit sich brachte, behoben in 6.4.5) und die `launch-editor`-Hinweise, die in 6.4.4 behoben wurden |
| `svelte` (Gerüstprojekte) | 5.55.7 | sechs Server-Rendering-XSS-Hinweise über Spread-Attribute, dynamische Tag-Namen und `bind:innerText` |
| `esbuild` (Gerüstprojekte) | 0,28,1 | beliebige Datei über den Entwicklungsserver gelesen (GHSA-g7r4-m6w7-qqqr) |
| `react`, `react-dom` | 19.2.5 | die 2026 React-Advisories betreffen die `react-server-dom-*`-Pakete, die Nexy nicht verwendet; Der Boden hält die Linie geflickt |

`python scripts/audit_dependencies.py` prüft nach der Sperre jedes Stockwerk anhand des OSV, auch in CI: Ein neuer Hinweis auf einem Stockwerk besteht die Prüfung nicht.

Überprüfen Sie Ihre gelösten Versionen:

```bash
uv pip list | grep -i -E "starlette|fastapi|jinja2"
npm ls vite
```

## Regeln, denen Nexy folgt

- **Vertrauen Sie niemals dem Host-Header für Pfade.** Nexy liest `scope["path"]`, nicht `request.url.path`, in seiner eigenen Middleware (Verzeichnis-Middleware). Machen Sie dasselbe bei Ihnen.
- **Escape, was HTML erreicht.** Props an Client-Komponenten übergeben, `Link`-Attribute, `Image`-, `Audio`- und `Video`-Attribute, Inhaltsverzeichnis-Anker und `HTTPException`-Details sind alle HTML-escaped. Eine `.nexy`-Vorlage maskiert `{{ value }}` selbstständig (`useAutoescape`, standardmäßig aktiviert); Schreiben Sie niemals `| safe` auf einen Wert, der von einem Besucher oder der Datenbank stammt.
- **Entwicklerendpunkte sind nur Loopback und eng.** Der Dev-Renderendpunkt (`/__nexy__/render`) akzeptiert nur Dateien unter `src/routes/` mit der Erweiterung `.tsx` oder `.jsx` und ist nur über den Dev-Server erreichbar, der fremde `Host`-Header ablehnt.
- **Fehlerdetails gehen nicht verloren.** Eine Fehlerseite, die selbst fehlschlägt, zeigt nur den Statuscode an.
- **Produktionsantworten tragen sichere Header.** Sofern Ihr Code keine eigenen festlegt:

  | Kopfzeile | Wert | Was es stoppt |
  |---|---|---|
  | `X-Content-Type-Options` | `nosniff` | ein als Skript gelesener Upload |
  | `Referrer-Policy` | `strict-origin-when-cross-origin` | Andere Websites sehen die vollständige Adresse |
  | `X-Frame-Options` | `SAMEORIGIN` | eine andere Website, die eine Seite einrahmt, um einen Klick auszutricksen |
  | `Permissions-Policy` | `camera=(), microphone=(), geolocation=()` | eine Seite, die sie verwendet, bevor Ihre Bewerbung danach fragt |
  | `Cross-Origin-Opener-Policy` | `same-origin-allow-popups` | eine Seite, die von einer anderen Website geöffnet wurde und einen Link zu dieser Seite enthält |
  | `Strict-Transport-Security` | `max-age=31536000` | einfaches HTTP nach einem ersten HTTPS-Besuch; Wird nur bei HTTPS-Anfragen gesendet |

  Der Header `Server` wird nicht gesendet. Ein `Strict-Transport-Security` hinter einem Proxy, der TLS beendet, erfordert, dass die Proxy-Header vertrauenswürdig sind, sonst sieht die Anfrage wie HTTP aus: Legen Sie sie stattdessen im Proxy fest. Fügen Sie ein `Content-Security-Policy` in Ihrem Proxy oder einer Middleware hinzu: Dies hängt von Ihrer Domain ab.
- **Ein Absturz zeigt eine Referenz, nicht den Fehler.** Siehe [Fehlerseiten](../routing/fbr/errors/README.md#unhandled-exceptions).
- **Kein `eval` und kein `shell=True` in Nexys Python Code.** Externe Programme werden mit einer Argumentliste ausgeführt.

## Was wird mit feindlichem Input getestet?

Jede Zeile ist ein Test, der den Angriff sendet und die Antwort prüft. Führen Sie sie mit `python -m pytest tests/unit/nexy/routers -k "hostile or body_limit or security_headers"` aus.

| Was | Was der Test sendet | Erwartete Antwort |
|---|---|---|
| Dateien in `public/` | `..`, `%2e%2e`, `..%2f`, ein Backslash, ein symbolischer Link aus dem Ordner, eine Dot-Datei, ein Nullbyte | Die Datei wird nicht bereitgestellt |
| Eine Aktion, die von einer anderen Site aufgerufen wird | ein `Origin` einer anderen Site, `null`, eine Lookalike-Domain, `Sec-Fetch-Site: cross-site` | `403` und die Aktion wird nicht ausgeführt |
| Die Seite, zu der ein Formular zurückkehrt | ein `Referer` einer anderen Site, `//host`, ein Backslash | eine Weiterleitung zu `/` |
| Ein Aktionskörper, der kaputt ist | JSON verschachtelt 100.000 tief, ein Array, abgeschnittenes JSON, ungültige Bytes | `400` oder `422`, niemals ein `500` |
| Ein Körper über dem Limit | ein zerstückelter Körper, ebenfalls mit einem kleinen `Content-Length` daneben | `413` |
| Produktionsköpfe | eine Seite, eine Seite, die ihren eigenen Header setzt, eine Anfrage über HTTPS und über HTTP | die Tabelle oben |

Eine Ablehnung, die früher ein `500` war (ein Nullbyte in einem `public/`-Pfad, ein zu tief verschachtelter Aktionskörper) und ein Körperlimit, das eine Chunk-Anfrage mit einem kleinen `Content-Length` überspringen konnte, wurden durch diese Tests gefunden und behoben.

## Nicht abgedeckt

Nexy fügt keine CSRF-Tokens zu Routen hinzu, die keine Aktionen sind: Überprüfen Sie `Origin` dort selbst. Die Ratenbegrenzung ist deaktiviert, bis Sie `useRateLimit` festlegen. Sitzungen verwenden die `secret_key`, die Sie ihnen geben.

## Durchführung der Audits

```bash
python scripts/audit_dependencies.py        # Python dependencies against the lock
npm audit                                    # in a scaffolded project
uv run bandit -r nexy -c .bandit             # static analysis of Nexy itself
```

Nexys eigenes Repository führt bei seinen Prüfungen den ersten und den dritten aus. Eine neue Beratung in einem Stockwerk darüber erfolgt durch Anheben des Bodens in `pyproject.toml` oder im Gerüst `package.json` und anschließendes Regenerieren der Sperre.

## Sichere Bereitstellung

- Legen Sie `useTrustedHost` auf Ihre Domains fest: Unerwartete `Host`-Header werden vor jeder Route abgelehnt.
- Machen Sie den Vite-Entwicklungsserver nicht verfügbar: `nx dev` hält ihn im Loopback hinter dem Nexy-Ursprung.
- `useDocs` ist standardmäßig `"dev"`: Das API-Schema wird von `nx dev` bereitgestellt und nicht in der Produktion. Setzen Sie es auf `False`, um es auch in der Entwicklung auszublenden.

Siehe [Middleware und Sicherheit](../guides/middleware-and-security.md).

## Quellen

- [CVE-2026-48710 (BadHost) in Starlette](https://www.penligent.ai/hackinglabs/cve-2026-48710/)
- [Vite Empfehlung GHSA-fx2h-pf6j-xcff](https://github.com/advisories/GHSA-fx2h-pf6j-xcff) und [GHSA-v2wj-q39q-566r](https://github.com/advisories/GHSA-v2wj-q39q-566r)
- [Jinja2 CVE-2025-27516](https://advisories.gitlab.com/pypi/jinja2/CVE-2025-27516/)
- [React Serverpakete CVE-2026-44907](https://www.wiz.io/vulnerability-database/cve/cve-2026-44907)

## Nächste Schritte

- [Middleware und Sicherheit](../guides/middleware-and-security.md)
- [Bereitstellen](../deployment/README.md)
- [Konfiguration](config.md)
