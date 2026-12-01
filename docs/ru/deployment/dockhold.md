# Как мне развернуть приложение Nexy в Dockhold?

Используйте Dockerfile из [Развёртывание](README.md#docker) с двумя изменениями, установите `useWorkers`, отправьте проект в GitHub и создайте приложение из репозитория. Dockhold создает изображение и передает его по URL-адресу HTTPS.

## Подготовьте Docker-файл

Dockhold собирает `Dockerfile` в корне репозитория и не запускает контейнер от имени пользователя root. Когда `nx start` запускается, Nexy записывает в `__nexy__/` и создает папку `.nexy` в домашнем каталоге, поэтому оба должны быть доступны для записи другому пользователю. Внесите два изменения в файл Dockerfile из [Развёртывание](README.md#docker):

```dockerfile filename="Докерфайл"
# build stage: give the group the owner's permissions on /app
RUN uv sync --frozen && uv run nx build && rm -rf node_modules && chmod -R g=u /app

# runtime stage, after ENV PATH: a home directory the server can write to
ENV HOME=/tmp
```

Без них сервер останавливается при запуске с `PermissionError: [Errno 13] Permission denied: '/.nexy'`.

Dockhold устанавливает `PORT`, и команда запуска Dockerfile считывает его.

## Установите количество рабочих

`nx start` по умолчанию запускает один процесс на каждый процессор машины. В контейнере это количество процессоров хоста, а не доля, предоставленная приложению, и каждый процесс загружает все приложение. Установите номер в `nexyconfig.py`:

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useWorkers = 1
```

Поднимите его, когда предоставите приложению больше памяти.

## Создать приложение

Нажмите на проект с помощью `Dockerfile`, `uv.lock` и `package-lock.json`. Затем откройте форму развертывания с заполненным репозиторием, просмотрите поля и создайте приложение:

```text
https://app.dockhold.eu/new?repo=https://github.com/<owner>/<repo>&ref=oss-nexy
```

Файлы, записанные во время выполнения, не сохраняются при развертывании. См. [хранилище приложений](https://dockhold.eu/docs/concepts/app-storage), чтобы сохранить их.

## Проверьте развертывание

Перед отправкой создайте образ и запустите его от имени пользователя, отличного от root:

```bash
docker build -t my-app .
docker run --rm -p 8000:8000 --user 12345:0 my-app
```

Откройте `http://localhost:8000/`. Страница должна ответить на 200 и включать таблицу стилей и теги скриптов. Затем сравните ее со страницей по URL-адресу Dockhold.
