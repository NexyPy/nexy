# How do I deploy a Nexy app on Dockhold?

Use the Dockerfile from [Deploy](README.md#docker) with two changes, set `useWorkers`, push the project to GitHub, and create the app from the repository. Dockhold builds the image and serves it at an HTTPS URL.

## Prepare the Dockerfile

Dockhold builds the `Dockerfile` at the root of the repository and does not start the container as root. When `nx start` runs, Nexy writes to `__nexy__/` and creates a `.nexy` folder in the home directory, so both must be writable by another user. Make two changes to the Dockerfile from [Deploy](README.md#docker):

```dockerfile filename="Dockerfile"
# build stage: give the group the owner's permissions on /app
RUN uv sync --frozen && uv run nx build && rm -rf node_modules && chmod -R g=u /app

# runtime stage, after ENV PATH: a home directory the server can write to
ENV HOME=/tmp
```

Without them the server stops at startup with `PermissionError: [Errno 13] Permission denied: '/.nexy'`.

Dockhold sets `PORT`, and the start command of the Dockerfile reads it.

## Set the number of workers

`nx start` runs one process per CPU of the machine by default. In a container, that is the CPU count of the host, not the share given to the app, and each process loads the whole application. Set the number in `nexyconfig.py`:

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useWorkers = 1
```

Raise it when you give the app more memory.

## Create the app

Push the project with the `Dockerfile`, `uv.lock` and `package-lock.json`. Then open the deploy form with the repository filled in, review the fields and create the app:

```text
https://app.dockhold.eu/new?repo=https://github.com/<owner>/<repo>&ref=oss-nexy
```

Files written at runtime do not survive a deploy. See [app storage](https://dockhold.eu/docs/concepts/app-storage) to keep them.

## Check the deployment

Before pushing, build the image and run it as a user other than root:

```bash
docker build -t my-app .
docker run --rm -p 8000:8000 --user 12345:0 my-app
```

Open `http://localhost:8000/`. The page should answer 200 and include its stylesheet and script tags. Then compare it with the page at the Dockhold URL.
