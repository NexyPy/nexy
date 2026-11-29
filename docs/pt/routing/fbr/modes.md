# Modo servidor e modo cliente

Um projeto Nexy é **renderizado pelo servidor** ou **roteado pelo cliente**, assim como um projeto Next.js são páginas renderizadas no servidor ou em um aplicativo cliente. `useCSR` em `nexyconfig.py` escolhe. O modo servidor também pode incluir rotas individuais na navegação do cliente.

## Modo servidor (`useCSR = False`)

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel
from nexy.frontend import react


class NexyConfig(NexyConfigModel):
    useFF = react()
```

- As páginas são arquivos `.nexy`, `.md` ou `.mdx` em `src/routes/`.
- A raiz `layout.nexy` possui `<!DOCTYPE html>`, `<html>`, `<head>` e `<body>`.
- Componentes cliente (React, Vue, Svelte, Solid ou Preact) são permitidos como **ilhas**: você importa um de uma página `.nexy` e ele hidrata no navegador. Veja [Ilhas](../../rendering/islands.md).
- Um componente cliente nunca é uma rota a menos que carregue o marcador `@nexy csr`. Mantenha os componentes não marcados em `src/components/`.
- Uma estrutura de cliente por vez.

```text
src/
├─ routes/
│  ├─ layout.nexy         document
│  ├─ index.nexy          page
│  └─ api/users.py        API handler
└─ components/Counter.tsx island
```

## Modo cliente (`useCSR = True`)

```python filename="nexyconfig.py"
class NexyConfig(NexyConfigModel):
    useFF = react()
    useCSR = True
```

- As páginas são os arquivos da sua estrutura cliente: `.tsx` para React, `.vue`, `.svelte`.
- Os arquivos `.md` e `.mdx` permanecem rotas válidas: Nexy os renderiza no servidor dentro do layout do cliente, e o roteador do cliente assume a navegação a partir daí.
- O layout raiz de qualquer estrutura (`layout.tsx`, `layout.vue`, `layout.svelte`) possui `<!DOCTYPE html>`, `<html>`, `<head>` e `<body>`, como o layout raiz do Next.js App Router. Nexy renderiza em Node para a primeira resposta e o framework hidrata todo o documento. Consulte [layout.tsx](../../views/react/differences.md).
- Os arquivos `.py` são manipuladores de API servidos por FastAPI, próximos às rotas do cliente.
- Não existe nenhum arquivo `.nexy` e nenhum `layout.nexy`.
- A navegação entre as páginas acontece no navegador.

```text
src/routes/
├─ layout.tsx             document
├─ index.tsx              page
├─ users.tsx              page
└─ api/users.py           API handler
```

## Uma rota CSR em um projeto de servidor

Sim, um projeto em modo servidor pode entregar um grupo de rotas ao roteador do cliente enquanto todas as outras páginas permanecem renderizadas pelo servidor. Mantenha `useCSR = False` e marque o percurso.

Em uma página `.nexy`, coloque `csr = True` no frontmatter:

```nexy filename="src/rotas/dashboard/index.nexy"
---
csr = True
---
<h1>Dashboard</h1>
```

Em uma rota de estrutura, adicione `// @nexy csr` como a primeira linha:

```tsx filename="src/rotas/dashboard/index.tsx"
// @nexy csr
export default function Dashboard() {
  return <h1>Dashboard</h1>
}
```

O root `layout.nexy` ainda possui o documento das páginas do servidor. Uma rota de estrutura marcada pode usar um layout de estrutura em seu próprio diretório como proprietário do documento:

```text
src/routes/layout.nexy              document for server pages
src/routes/index.nexy               server page
src/routes/dashboard/layout.tsx     document for the CSR group
src/routes/dashboard/index.tsx      CSR page
```

Nexy publica o modo de rota em `meta.json` e a tabela de rotas. O navegador inicializa o roteador cliente apenas em rotas marcadas. Nexy grava uma entrada de cliente por grupo de rotas CSR, de modo que uma página do servidor mantém seu próprio HTML e uma página CSR é hidratada. Links, Actions e `useBasePath` mantêm as mesmas URLs públicas em ambos os lados.

As verificações de arquivos impossíveis ainda se aplicam: um arquivo de cliente não marcado em `src/routes/` é rejeitado, um projeto totalmente cliente rejeita todas as rotas `.nexy` e uma página `.nexy` não pode compartilhar um diretório com uma rota CSR marcada. Mova os componentes não marcados para `src/components/`.

## O que é rejeitado

Nexy verifica o projeto antes de `nx dev`, `nx start` e `nx build` e para com a lista de arquivos:

| Modo | Rejeitado | Mensagem |
|---|---|---|
| servidor | desmarcado `.tsx`, `.jsx`, `.vue` ou `.svelte` em `src/routes/` | marque a rota com `@nexy csr`, mova o componente para `src/components/` ou defina `useCSR = True` |
| servidor | uma página `.nexy` no mesmo diretório de uma rota CSR marcada | mova a página `.nexy` ou escreva a rota como uma página `.nexy` |
| cliente | qualquer arquivo `.nexy` em `src/routes/` | escreva-os como componentes da estrutura ou defina `useCSR = False` |
| ambos | mais de uma estrutura de front-end em `useFF` | `useFF must configure exactly one frontend framework` |
| cliente | `useRouter` (roteador modular) | `useCSR requires file-based routing` |
| cliente | não `useFF` | `useCSR requires a client framework` |

Arquivos e pastas começando com `_` ou `.` são ignorados por esta verificação.

## Qual deles

- **Conteúdo, marketing, documentos, sites SEO-first**: modo servidor com ilhas.
- **Painéis e aplicativos com navegação rich client**: modo cliente.
- **Um site de conteúdo com uma seção semelhante a um aplicativo**: modo de servidor com um grupo de rotas CSR marcado.
- **Uma Python API com um aplicativo cliente na parte superior**: modo cliente, com `.py` manipuladores próximos às páginas.

## Próximas etapas

- [Layouts](layouts/README.md)
- [Renderização](../../rendering/README.md)
- [Configuração](../../reference/config.md)
