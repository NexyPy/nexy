# Como faço para implantar um aplicativo Nexy no Dockhold?

Use o Dockerfile de [Implantação](README.md#docker) com duas alterações, defina `useWorkers`, envie o projeto para GitHub e crie o aplicativo a partir do repositório. Dockhold cria a imagem e a veicula em uma URL HTTPS.

## Prepare o Dockerfile

Dockhold constrói o `Dockerfile` na raiz do repositório e não inicia o contêiner como root. Quando `nx start` é executado, Nexy grava em `__nexy__/` e cria uma pasta `.nexy` no diretório inicial, portanto ambos devem ser graváveis por outro usuário. Faça duas alterações no Dockerfile em [Implantação](README.md#docker):

```dockerfile filename="Dockerfile"
# build stage: give the group the owner's permissions on /app
RUN uv sync --frozen && uv run nx build && rm -rf node_modules && chmod -R g=u /app

# runtime stage, after ENV PATH: a home directory the server can write to
ENV HOME=/tmp
```

Sem eles o servidor para na inicialização com `PermissionError: [Errno 13] Permission denied: '/.nexy'`.

Dockhold define `PORT` e o comando start do Dockerfile o lê.

## Defina o número de trabalhadores

`nx start` executa um processo por CPU da máquina por padrão. Em um contêiner, essa é a contagem de CPU do host, não o compartilhamento dado ao aplicativo, e cada processo carrega o aplicativo inteiro. Defina o número em `nexyconfig.py`:

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useWorkers = 1
```

Aumente quando você der mais memória ao aplicativo.

## Crie o aplicativo

Envie o projeto com `Dockerfile`, `uv.lock` e `package-lock.json`. Em seguida, abra o formulário de implantação com o repositório preenchido, revise os campos e crie o app:

```text
https://app.dockhold.eu/new?repo=https://github.com/<owner>/<repo>&ref=oss-nexy
```

Os arquivos gravados em tempo de execução não sobrevivem à implantação. Consulte [armazenamento de aplicativos](https://dockhold.eu/docs/concepts/app-storage) para mantê-los.

## Verifique a implantação

Antes de enviar, construa a imagem e execute-a como um usuário diferente de root:

```bash
docker build -t my-app .
docker run --rm -p 8000:8000 --user 12345:0 my-app
```

Abra `http://localhost:8000/`. A página deve responder 200 e incluir sua folha de estilo e tags de script. Em seguida, compare-o com a página no URL do Dockhold.
