# Wie stelle ich eine Nexy-App auf Dockhold bereit?

Verwenden Sie die Docker-Datei von [Deployment](README.md#docker) mit zwei Änderungen, legen Sie `useWorkers` fest, übertragen Sie das Projekt auf GitHub und erstellen Sie die App aus dem Repository. Dockhold erstellt das Bild und stellt es unter einer HTTPS-URL bereit.

## Bereiten Sie die Docker-Datei vor

Dockhold erstellt `Dockerfile` im Stammverzeichnis des Repositorys und startet den Container nicht als Root. Wenn `nx start` ausgeführt wird, schreibt Nexy in `__nexy__/` und erstellt einen Ordner `.nexy` im Home-Verzeichnis, daher müssen beide von einem anderen Benutzer beschreibbar sein. Nehmen Sie zwei Änderungen an der Docker-Datei von [Deployment](README.md#docker) vor:

```dockerfile filename="Docker-Datei"
# build stage: give the group the owner's permissions on /app
RUN uv sync --frozen && uv run nx build && rm -rf node_modules && chmod -R g=u /app

# runtime stage, after ENV PATH: a home directory the server can write to
ENV HOME=/tmp
```

Ohne sie stoppt der Server beim Start mit `PermissionError: [Errno 13] Permission denied: '/.nexy'`.

Dockhold setzt `PORT` und der Startbefehl der Docker-Datei liest es.

## Legen Sie die Anzahl der Arbeiter fest

`nx start` führt standardmäßig einen Prozess pro CPU der Maschine aus. In einem Container ist dies die CPU-Anzahl des Hosts, nicht der der App zugewiesene Anteil, und jeder Prozess lädt die gesamte Anwendung. Stellen Sie die Zahl in `nexyconfig.py` ein:

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useWorkers = 1
```

Erhöhen Sie den Wert, wenn Sie der App mehr Speicher geben.

## Erstellen Sie die App

Schieben Sie das Projekt mit den Tasten `Dockerfile`, `uv.lock` und `package-lock.json`. Öffnen Sie dann das Bereitstellungsformular mit ausgefülltem Repository, überprüfen Sie die Felder und erstellen Sie die App:

```text
https://app.dockhold.eu/new?repo=https://github.com/<owner>/<repo>&ref=oss-nexy
```

Zur Laufzeit geschriebene Dateien überleben eine Bereitstellung nicht. Siehe [App-Speicher](https://dockhold.eu/docs/concepts/app-storage), um sie zu behalten.

## Überprüfen Sie die Bereitstellung

Erstellen Sie vor dem Pushen das Image und führen Sie es als anderer Benutzer als Root aus:

```bash
docker build -t my-app .
docker run --rm -p 8000:8000 --user 12345:0 my-app
```

Öffnen Sie `http://localhost:8000/`. Die Seite sollte 200 antworten und ihre Stylesheet- und Skript-Tags enthalten. Vergleichen Sie es dann mit der Seite unter der Dockhold-URL.
