# Renderização

A renderização responde a uma pergunta: **quem produz o HTML e quando**. Nexy tem quatro respostas e um padrão.

**Não tenho certeza? Mantenha o SSR.** Mude uma página apenas quando você puder nomear o motivo: conteúdo que raramente muda (ISR), um widget que precisa do navegador (ilha) ou navegação semelhante a um aplicativo (CSR).

<!-- router:modular -->
> [!NOTE]
> O roteador modular renderiza todas as visualizações no servidor, com ilhas onde uma visualização as contém. ISR e CSR são modos de páginas de arquivo: eles precisam do roteador baseado em arquivo.
<!-- /router -->

## Como funciona

```diagram filename="Quem produz o HTML e quando"
SSR       request ──► server renders ────────────────► HTML ──► browser
ISR       request ──► cached HTML? ──► browser, regenerated in the background
CSR       request ──► document rendered by the server ──► browser takes over navigation
Islands   request ──► server renders the page ──► one widget hydrates on demand
```

## Os quatro modos

| | RSS | ISR | RSE | Ilhas |
|---|---|---|---|---|
| Os dados são lidos | em cada pedido | em cada regeneração | no navegador | em cada pedido |
| O HTML vem de | o servidor | o servidor, depois um cache | o servidor para o primeiro documento, o navegador depois | o servidor |
| JavaScript | apenas para ilhas | apenas para ilhas | o pacote de estrutura | só a ilha |
| Hidratação | nenhum | nenhum | todo o documento | a ilha |
| Cache | nenhum | por URL, na memória | nenhum | nenhum |
| Decidido por | padrão | `revalidate = N` na página | `useCSR = True` ou um marcador de rota | `directive` no componente |
| Grão | página | página | projeto ou rota marcada | componente |

## Ciclo de vida de renderização

Dois fatos explicam a maioria das surpresas.

1. **Um projeto tem um modo padrão.** `useCSR` escolhe entre o modo servidor (SSR, ISR, ilhas, `.nexy`, `.md`, `.mdx` rotas) e modo cliente (rotas de estrutura e um roteador cliente). O modo servidor ainda pode optar por uma rota para CSR: consulte [modo servidor e modo cliente](../routing/fbr/modes.md).
2. **Dentro do modo servidor, o modo é por página.** Uma página pode ser armazenada em cache com `revalidate`, outra pode conter uma ilha, uma terceira pode optar pelo CSR.

O modo cliente ainda envia um documento real: Nexy o renderiza no Node para a primeira resposta, então o navegador assume a navegação. Uma página CSR não é uma página em branco aguardando um pacote.

<!-- router:fbr -->
## Uma rota CSR em um projeto de servidor

Um projeto de servidor pode entregar um grupo de rotas ao navegador enquanto suas outras páginas permanecem renderizadas pelo servidor. Marque a página, mantenha `useCSR = False` e o Nexy inicializa o roteador do cliente apenas nessa rota.

Para uma página `.nexy`:

```nexy filename="src/rotas/dashboard/index.nexy"
---
csr = True
---
<h1>Dashboard</h1>
```

Para uma rota de estrutura:

```tsx filename="src/rotas/dashboard/index.tsx"
// @nexy csr
export default function Dashboard() {
  return <h1>Dashboard</h1>
}
```

O primeiro HTML de uma rota marcada é um conteúdo real, não um documento vazio. No modo servidor, um layout de estrutura no grupo de rotas possui o documento, enquanto a raiz `layout.nexy` ainda possui todas as páginas do servidor não marcadas. Nexy escreve uma entrada de cliente para cada grupo de rotas marcado e mantém ações, links e `useBasePath` consistentes através da fronteira.
<!-- /router -->

## Quando usar

- **Conteúdo, marketing, documentação**: SSR, mais ISR quando o conteúdo raramente muda.
- **Uma página quase toda estática com um widget interativo**: SSR com uma ilha.
- **Painéis, editores, navegação semelhante a um aplicativo**: CSR.
- **Uma página lida constantemente e raramente alterada**: ISR.

## Configuração

| Modo | Onde |
|---|---|
| RSS | em lugar nenhum: é o padrão |
| ISR | `revalidate = 60` no cabeçalho de uma página `.nexy` |
| RSE | `useCSR = True` em `nexyconfig.py` com `useFF` definido ou `csr = True` / `// @nexy csr` em uma rota em um projeto de servidor |
| Ilhas | `directive="client:visible"` na tag do componente |

## Exemplo

<!-- router:fbr,custom -->
```nexy filename="src/rotas/blog/index.nexy"
---
revalidate = 60
---
<h1>Rendered at most once per minute</h1>
```

A mesma página sem a linha frontmatter é SSR.
<!-- /router -->

<!-- router:modular -->
```nexy filename="src/apps/sales_view.nexy"
---
from "@/components/Chart.tsx" import Chart
---
<h1>Rendered on every request</h1>
<Chart directive="client:visible" />
```

A visualização é SSR e o gráfico é uma ilha que se hidrata quando aparece.
<!-- /router -->

## Limitações

- **Não há modo SSG.** Nexy pré-renderiza HTML em tempo de construção (componente HTML, documentos do cliente), mas sempre o lê de volta através do servidor: nenhum comando de exportação, nenhuma pasta independente para hospedar estaticamente. Para conteúdo congelado, use ISR com uma janela longa.
- **ISR não é um CDN.** O cache reside no processo que renderiza a página; vários trabalhadores mantêm vários caches. Consulte [ISR](isr.md).
- **CSR é o padrão do projeto, com uma exceção em nível de rota.** No modo servidor, uma rota pode optar por CSR com `csr = True` ou `@nexy csr`; o resto do projeto permanece renderizado pelo servidor. Consulte [modo servidor e modo cliente](../routing/fbr/modes.md).
- **As ilhas hidratam a ilha, não a página.** Uma página cujas ilhas dependem umas das outras é uma página de RSC disfarçada.

## Próximas etapas

- [SSR](ssr.md): o padrão
- [ISR](isr.md): armazenar em cache uma página por URL
- [CSR](csr.md): navegação manual para o navegador
- [Ilhas](islands.md): hidratar um widget
- [Desempenho](../deployment/performance.md)
