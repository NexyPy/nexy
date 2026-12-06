# Configuração

A configuração é uma classe em `nexyconfig.py` na raiz do projeto. Nexy carrega-o do diretório em que é executado; um projeto sem o arquivo usa os padrões.

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel
from nexy.frontend import react


class NexyConfig(NexyConfigModel):
    useFF = react()
    usePort = 3000
    useTitle = "My App"
    useAliases = {"@": "src"}
```

## Servidor

| Campo | Padrão | Significado |
|---|---|---|
| `usePort` | `3000` | porta para `dev` e `start` |
| `useHost` | `"0.0.0.0"` | endereço de ligação |
| `useSslKeyfile`, `useSslCertfile` | `None` | servir HTTPS diretamente |
| `useDevTools` | `True` | a barra de ferramentas `nexy dev` adiciona informações a cada página (informações da página, rotas, erros, configuração); `False` remove-o. Nunca presente na produção |
| `usePoweredByHeader` | `True` | adicione `x-powered-by: Nexy <version>` a cada resposta HTTP; `False` deixa o cabeçalho de fora. Um cabeçalho que o próprio aplicativo define é mantido |
| `useHealth` | `False` | servir `GET /health/live` e `GET /health/ready` para balanceadores de carga e testes do Kubernetes; consulte [Implantar](../deployment/README.md#built-in-endpoints) |
| `useMaxBodySize` | `1048576` | o maior corpo de solicitação que um trabalhador lê, em bytes (1 MiB); um maior é um `413` e `0` desativa o limite. Eleve-o para uma rota que faça upload de arquivos |
| `useSiteUrl` | `None` | a origem pública do site, como `"https://example.com"`; uma vez definido, Nexy serve `/sitemap.xml` e `/robots.txt`. Consulte [Sitemap e robots.txt](../guides/sitemap.md) |
| `useWorkers` | `0` | processos `nx start` executados; `0` é um por CPU no Linux e macOS, um no Windows |
| `useCSR` | `False` | modo de roteamento do lado do cliente; `.nexy` rotas estão desativadas |
| `useBasePath` | `None` | prefixo público para todo o aplicativo, como `"/app"`; solicitações fora dele respondem 404, e links gerados, rotas de clientes, chamadas de ação e ativos carregam o prefixo. Consulte [Implantar](../deployment/README.md#serve-under-a-sub-path) |
| `useImageWidths` | `[320, 640, 960, 1280]` | larguras de pixels `nx build` geradas para imagens locais; a conversão precisa de `Pillow`, e sem ela as imagens mantêm sua URL original. Veja [Imagem](../routing/fbr/navigation/linking-and-navigating.md#image) |
| `useISRCache` | `None` | Armazenamento ISR: `None` ou `"memory"` para um processo, `"file"` para um host, `"redis"` para vários trabalhadores, um mapeamento com `type` e opções, ou um objeto com `get`, `set` e `invalidate`. Veja [ISR](../rendering/isr.md#choose-a-store) |

## Módulos

| Campo | Padrão | Significado |
|---|---|---|
| `useModuleRegistry` | `"https://registry.nexypy.dev"` | URL base `nx add` lida durante a instalação `@scope/name`; somente https, com loopback http para um registro local |
| `useRequireSignedModules` | `False` | recusar uma liberação sem assinatura verificada; consulte [Instalar módulos](../guides/install-modules.md#set-the-registry-and-its-trust-rules) |

## Banco de dados

| Campo | Padrão | Significado |
|---|---|---|
| `useORM` | `None` | o ORM do projeto: `"SQLModel"`, `"SQLAlchemy"` ou `"Tortoise-ORM"`. `nx new` escreve e `nx migrate` escolhe Alembic ou Aerich dele; sem ele, `nx migrate` pega o primeiro ORM instalado. Consulte [Bancos de dados](../guides/databases.md#migrations) |

## Rotas

| Campo | Padrão | Significado |
|---|---|---|
| `useRouter` | `None` | uma instância ou classe `APIRouter` montada próxima às rotas baseadas em arquivo; `None` significa apenas baseado em arquivo |
| `excludeDirs` | `["templates", "extension", "docs"]` | diretórios ignorados ao verificar rotas |
| `useAliases` | `None` | aliases de importação, por ex. `{"@": "src"}` (`@/components/Counter.tsx` significa `src/components/Counter.tsx`); `nx new` escreve o que você escolheu e Vite e `tsconfig.json` seguem-no |

## Interface

| Campo | Padrão | Significado |
|---|---|---|
| `useFF` | `None` | fábrica de estrutura do cliente: `react()`, `vue()`, `svelte()`, `solid()`, `preact()` |
| `useVite` | `True` | construir e servir pacotes de clientes com Vite |
| `useMarkdownExtensions` | `[]` | extensões extras para renderização `.md`/`.mdx` |
| `useWatchExtensions` | `None` | extensões extras que o servidor de desenvolvimento observa |
| `useWatchExcludePatterns` | `None` | padrões glob que o servidor de desenvolvimento ignora |

> **É bom saber**: `NexyConfigModel` declara `useVite = False`; o tempo de execução `Config` padrão é `True`.

## Nomes de arquivos reservados

Cada campo adiciona extensões a uma função reservada. `useLayoutExtensions = ["md"]` torna `layout.md` reservado, exatamente como `layout.nexy`.

| Campo | Adiciona extensões a |
|---|---|
| `useLayoutExtensions` | `layout.*` |
| `useNotFoundExtensions` | `notfound.*` |
| `useErrorsExtensions` | `errors.*` |
| `useForbiddenExtensions` | `forbidden.*` |
| `useUnauthorizedExtensions` | `unauthorized.*` |
| `useLoadingExtensions` | `loading.*` |

## Documentação da API

| Campo | Padrão | Significado |
|---|---|---|
| `useDocs` | `"dev"` | onde a página de referência escalar e `/openapi.json` são veiculadas: `"dev"` apenas em `nx dev`, `True` em produção também (o esquema lista todas as rotas e ações do servidor), `False` em nenhum lugar |
| `useAutoescape` | `True` | Escape HTML de cada `{{ value }}` em um modelo `.nexy`; componentes, `children` e `| safe` permanecem marcação. `False` restaura o comportamento antigo |
| `useDocsUrl` | `"/docs"` | caminho da página de referência da API |
| `useRedocsUrl` | `"/redocs"` | declarada mas nenhuma rota está montada |
| `useTitle` | `"Nexy App"` | OpenAPI título e título da página (`"Nexy"` em `NexyConfigModel`) |

### Grátis `/docs` para uma página do projeto

A referência da API responde `/docs` antes de qualquer rota, então `src/routes/docs.nexy` ou `src/routes/docs/[[...slug]].nexy` nunca é servido lá. `nx dev` e `nx start` nomeiam essa página na inicialização. Mova a referência com `useDocsUrl`:

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useDocsUrl = "/api-reference"
```

Ou desligue-o com `useDocs = False`, que também para de veicular `/openapi.json`. Enquanto a referência estiver ativada, mantenha as rotas do projeto fora desse caminho.

## Middleware

| Campo | Padrão | Significado |
|---|---|---|
| `useMiddlewares` | `[]` | Classes de middleware ASGI |
| `useCORS` | `None` | kwargs para `CORSMiddleware` |
| `useGZip` | `None` | kwargs para `GZipMiddleware` |
| `useTrustedHost` | `None` | kwargs para `TrustedHostMiddleware` |
| `useSession` | `None` | kwargs para `SessionMiddleware` |
| `useAuth` | `None` | configuração de middleware de autenticação |
| `useHTTPSRedirect` | `False` | redirecionar HTTP para HTTPS |
| `useRateLimit` | `None` | as solicitações que um endereço de cliente pode enviar por janela, como `{"requests": 60, "per": 60}`; mais um é um `429` com `Retry-After` e `"paths": ["/api/"]` limita apenas esses prefixos. Cada trabalhador conta por conta própria. Consulte [Limitação de taxa](../guides/middleware-and-security.md#rate-limiting) |

## Markdown

| Campo | Padrão | Significado |
|---|---|---|
| `useTocDepth` | `"2-6"` | níveis de títulos incluídos no índice |
| `useTocTitle` | `"Table of Contents"` | Título do sumário |
| `useTocAuto` | `True` | gerar o índice para Markdown páginas |

## Rotas fora da árvore de arquivos

Construa um FastAPI `APIRouter` e monte-o com `useRouter`. É servido próximo às rotas baseadas em arquivo:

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

Os padrões acima são lidos em `nexy/core/config.py`.

## Declarado, ainda não lido

Esses campos existem em `NexyConfigModel` mas nenhum código os consome. Configurá-los não tem efeito:

`useViteDevUrl`, `useRTL`.

## Próximas etapas

- [i18n](../guides/i18n.md): internacionalização
- [Frontend](../guides/frontend.md): `useFF` e a construção do cliente
- [Implantar](../deployment/README.md): opções de produção
