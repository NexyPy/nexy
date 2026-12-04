# Segurança

Como o Nexy mantém sua própria superfície de ataque pequena, quais versões ele requer e como verificar um projeto.

## Pisos de versão

Nexy depende de FastAPI, Starlette, Jinja2, Vite e React. Um piso é a versão mais baixa que o Nexy permite; cada um responde a um comunicado publicado.

| Pacote | Piso | Por que |
|---|---|---|
| `starlette` | 1.3.1 | CVE-2026-48710 (BadHost, corrigido em 1.0.1): um cabeçalho `Host` criado altera o caminho Starlette dos relatórios para o middleware, que ignora a autorização escrita em `request.url.path`; listado como explorado pela CISA. CVE-2026-48817 e CVE-2026-48818 (envio de solicitação, `StaticFiles` no Windows, corrigido em 1.1.0), CVE-2026-54282 (caminho de solicitação não validado, 1.3.0) e CVE-2026-54283 (`request.form()` limites, 1.3.1). |
| `python-dotenv` | 1.2.2 | CVE-2026-28684, no leitor do arquivo `.env` `nx migrate` carrega |
| `fastapi` | 0,133,0 | a primeira versão que aceita um fixo Starlette |
| `jinja2` | 3.1.6 | escape da sandbox através do filtro `attr` (CVE-2025-27516) |
| `vite` (projetos de andaimes) | 6.4.5 | `server.fs.deny` bypasses (CVE-2026-53571 em caminhos alternativos do Windows; GHSA-rq7h-c2jc-7f22, corrigido em 6.4.4; GHSA-8g5g-mxqh-grgj, um bypass de consulta 6.4.4 trazido, corrigido em 6.4.5), e os avisos `launch-editor` corrigidos em 6.4.4 |
| `svelte` (projetos de andaimes) | 5.55.7 | seis avisos XSS de renderização de servidor por meio de atributos de propagação, nomes de tags dinâmicos e `bind:innerText` |
| `esbuild` (projetos de andaimes) | 0.28.1 | arquivo arbitrário lido através do servidor de desenvolvimento (GHSA-g7r4-m6w7-qqqr) |
| `react`, `react-dom` | 19.2.5 | os avisos de 2026 React dizem respeito aos pacotes `react-server-dom-*`, que Nexy não usa; o chão mantém a linha remendada |

`python scripts/audit_dependencies.py` verifica cada andar em relação ao OSV após o bloqueio, também no CI: um novo aviso em um andar falha na auditoria.

Verifique suas versões resolvidas:

```bash
uv pip list | grep -i -E "starlette|fastapi|jinja2"
npm ls vite
```

## Regras que Nexy segue

- **Nunca confie no cabeçalho Host para caminhos.** Nexy lê `scope["path"]`, não `request.url.path`, em seu próprio middleware (middleware de diretório). Faça o mesmo no seu.
- **Escape do que chega ao HTML.** Props passado para componentes do cliente, `Link` atributos, `Image`, `Audio` e `Video` atributos, âncoras de índice e `HTTPException` detalhes são todos escapados de HTML. Um modelo `.nexy` não escapa por si só: escreva `{{ value | e }}` para qualquer valor que venha de um visitante ou do banco de dados, e nunca `| safe` na entrada do usuário.
- **Os endpoints do desenvolvedor são somente loopback e estreitos.** O endpoint de renderização de desenvolvimento (`/__nexy__/render`) aceita apenas arquivos em `src/routes/` com uma extensão `.tsx` ou `.jsx` e é acessível apenas através do servidor de desenvolvimento, que recusa cabeçalhos `Host` estrangeiros.
- **Os detalhes do erro não vazam.** Uma página de erro que falha mostra apenas o código de status.
- **As respostas de produção carregam cabeçalhos seguros.** A menos que seu código defina o seu próprio:

  | Cabeçalho | Valor | O que para |
  |---|---|---|
  | `X-Content-Type-Options` | `nosniff` | um upload lido como um script |
  | `Referrer-Policy` | `strict-origin-when-cross-origin` | outros sites vendo o endereço completo |
  | `X-Frame-Options` | `SAMEORIGIN` | outro site enquadrando uma página para enganar um clique |
  | `Permissions-Policy` | `camera=(), microphone=(), geolocation=()` | uma página usando-os antes que seu aplicativo pergunte |
  | `Cross-Origin-Opener-Policy` | `same-origin-allow-popups` | uma página aberta por outro site mantendo um link para ela |
  | `Strict-Transport-Security` | `max-age=31536000` | HTTP simples após uma primeira visita HTTPS; enviado apenas em solicitações HTTPS |

  O cabeçalho `Server` não é enviado. Um `Strict-Transport-Security` atrás de um proxy que termina o TLS precisa que os cabeçalhos do proxy sejam confiáveis, ou a solicitação se parece com HTTP: configure-a no proxy. Adicione um `Content-Security-Policy` no seu proxy ou middleware: depende do seu domínio.
- **Uma falha mostra uma referência, não o erro.** Consulte [Páginas de erro](../routing/fbr/errors/README.md#unhandled-exceptions).
- **Nenhum `eval` e nenhum `shell=True` no código Python do Nexy.** Programas externos são executados com uma lista de argumentos.

## O que é testado com entrada hostil

Cada linha é um teste que envia o ataque e verifica a resposta. Execute-os com `python -m pytest tests/unit/nexy/routers -k "hostile or body_limit or security_headers"`.

| O que | O que o teste envia | Resposta esperada |
|---|---|---|
| Arquivos em `public/` | `..`, `%2e%2e`, `..%2f`, uma barra invertida, um link simbólico fora da pasta, um arquivo de ponto, um byte nulo | o arquivo não é servido |
| Uma ação chamada de outro site | um `Origin` de outro site, `null`, um domínio semelhante, `Sec-Fetch-Site: cross-site` | `403`, e a ação não é executada |
| A página para a qual um formulário retorna | um `Referer` de outro site, `//host`, uma barra invertida | um redirecionamento para `/` |
| Um corpo de ação que está quebrado | JSON aninhado com 100.000 profundidade, uma matriz, JSON truncado, bytes inválidos | `400` ou `422`, nunca um `500` |
| Um corpo acima do limite | um corpo corpulento, também com um pequeno `Content-Length` ao lado | `413` |
| Cabeçalhos de produção | uma página, uma página que define seu próprio cabeçalho, uma solicitação por HTTPS e por HTTP | a tabela acima |

Uma recusa que costumava ser um `500` (um byte nulo em um caminho `public/`, um corpo de ação aninhado muito profundamente) e um limite de corpo que uma solicitação fragmentada com um pequeno `Content-Length` poderia ignorar foram encontrados por esses testes e corrigidos.

## Não coberto

Nexy não adiciona tokens CSRF a rotas que não são ações: verifique `Origin` você mesmo lá. A limitação de taxa fica desativada até que você defina `useRateLimit`. As sessões usam o `secret_key` que você fornece.

## Executando as auditorias

```bash
python scripts/audit_dependencies.py        # Python dependencies against the lock
npm audit                                    # in a scaffolded project
uv run bandit -r nexy -c .bandit             # static analysis of Nexy itself
```

O próprio repositório do Nexy executa a primeira e a terceira em suas verificações. Um novo aviso em um andar acima é tratado elevando o piso em `pyproject.toml` ou no andaime `package.json`, e então regenerando a fechadura.

## Implantando com segurança

- Defina `useTrustedHost` para seus domínios: ele rejeita cabeçalhos `Host` inesperados antes de qualquer rota.
- Não exponha o servidor de desenvolvimento Vite: `nx dev` o mantém em loopback atrás da origem Nexy.
- `useDocs` é `"dev"` por padrão: o esquema da API é servido por `nx dev` e não em produção. Defina-o como `False` para ocultá-lo também no desenvolvimento.

Consulte [Middleware e segurança](../guides/middleware-and-security.md).

## Fontes

- [CVE-2026-48710 (BadHost) em Starlette](https://www.penligent.ai/hackinglabs/cve-2026-48710/)
- [Vite consultivo GHSA-fx2h-pf6j-xcff](https://github.com/advisories/GHSA-fx2h-pf6j-xcff) e [GHSA-v2wj-q39q-566r](https://github.com/advisories/GHSA-v2wj-q39q-566r)
- [Jinja2 CVE-2025-27516](https://advisories.gitlab.com/pypi/jinja2/CVE-2025-27516/)
- [React pacotes de servidores CVE-2026-44907](https://www.wiz.io/vulnerability-database/cve/cve-2026-44907)

## Próximas etapas

- [Middleware e segurança](../guides/middleware-and-security.md)
- [Implantar](../deployment/README.md)
- [Configuração](config.md)
