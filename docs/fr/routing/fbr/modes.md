# Mode serveur et mode client

Un projet Nexy est soit **rendu par le serveur**, soit **routé par le client**, comme un projet Next.js est soit des pages rendues sur le serveur, soit une application client. `useCSR` dans `nexyconfig.py` choisit. Le mode serveur peut également choisir des itinéraires individuels dans la navigation client.

## Mode serveur (`useCSR = False`)

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel
from nexy.frontend import react


class NexyConfig(NexyConfigModel):
    useFF = react()
```

- Les pages sont des fichiers `.nexy`, `.md` ou `.mdx` sous `src/routes/`.
- La racine `layout.nexy` possède `<!DOCTYPE html>`, `<html>`, `<head>` et `<body>`.
- Les composants clients (React, Vue, Svelte, Solid ou Preact) sont autorisés en tant qu'**îles** : vous en importez un à partir d'une page `.nexy` et il s'hydrate dans le navigateur. Voir [Îles](../../rendering/islands.md).
- Un composant client n'est jamais une route à moins qu'il ne porte le marqueur `@nexy csr`. Conservez les composants non marqués dans `src/components/`.
- Un framework client à la fois.

```text
src/
├─ routes/
│  ├─ layout.nexy         document
│  ├─ index.nexy          page
│  └─ api/users.py        API handler
└─ components/Counter.tsx island
```

## Mode client (`useCSR = True`)

```python filename="nexyconfig.py"
class NexyConfig(NexyConfigModel):
    useFF = react()
    useCSR = True
```

- Les pages sont les fichiers de votre framework client : `.tsx` pour React, `.vue`, `.svelte`.
- Les fichiers `.md` et `.mdx` restent des itinéraires valides : Nexy les restitue sur le serveur à l'intérieur de la configuration client, et le routeur client prend en charge la navigation à partir de là.
- La disposition racine de n'importe quel framework (`layout.tsx`, `layout.vue`, `layout.svelte`) possède `<!DOCTYPE html>`, `<html>`, `<head>` et `<body>`, comme la disposition racine du routeur d'application Next.js. Nexy le restitue dans Node pour la première réponse et le framework hydrate l'ensemble du document. Voir [layout.tsx](../../views/react/differences.md).
- Les fichiers `.py` sont des gestionnaires d'API servis par FastAPI, à côté des routes client.
- Il n'y a aucun fichier `.nexy` du tout, ni aucun `layout.nexy`.
- La navigation entre les pages s'effectue dans le navigateur.

```text
src/routes/
├─ layout.tsx             document
├─ index.tsx              page
├─ users.tsx              page
└─ api/users.py           API handler
```

## Une route CSR dans un projet de serveur

Oui, un projet en mode serveur peut transmettre un groupe de routage au routeur client tandis que toutes les autres pages restent rendues par le serveur. Gardez `useCSR = False` et marquez l'itinéraire.

Dans une page `.nexy`, mettez `csr = True` en début de page :

```nexy filename="src/routes/dashboard/index.nexy"
---
csr = True
---
<h1>Dashboard</h1>
```

Dans une route framework, ajoutez `// @nexy csr` comme première ligne :

```tsx filename="src/routes/dashboard/index.tsx"
// @nexy csr
export default function Dashboard() {
  return <h1>Dashboard</h1>
}
```

La racine `layout.nexy` est toujours propriétaire du document pour les pages du serveur. Un itinéraire de framework marqué peut utiliser une mise en page de framework dans son propre répertoire en tant que propriétaire de document :

```text
src/routes/layout.nexy              document for server pages
src/routes/index.nexy               server page
src/routes/dashboard/layout.tsx     document for the CSR group
src/routes/dashboard/index.tsx      CSR page
```

Nexy publie le mode de routage dans `meta.json` et la table de routage. Le navigateur démarre le routeur client uniquement sur les itinéraires balisés. Nexy écrit une entrée client par groupe de routes CSR, de sorte qu'une page de serveur conserve son propre code HTML et qu'une page CSR reste en place. Les liens, les actions et les `useBasePath` conservent les mêmes URL publiques des deux côtés.

Les vérifications de fichiers impossibles s'appliquent toujours : un fichier client non marqué sous `src/routes/` est rejeté, un projet entièrement client rejette chaque route `.nexy` et une page `.nexy` ne peut pas partager un répertoire avec une route CSR marquée. Déplacez les composants non marqués vers `src/components/`.

## Ce qui est rejeté

Nexy vérifie le projet avant `nx dev`, `nx start` et `nx build` et s'arrête avec la liste des fichiers :

| Mode | Rejeté | Message |
|---|---|---|
| serveur | non marqué `.tsx`, `.jsx`, `.vue` ou `.svelte` sous `src/routes/` | marquez l'itinéraire avec `@nexy csr`, déplacez le composant vers `src/components/` ou réglez `useCSR = True` |
| serveur | une page `.nexy` dans le même répertoire qu'un itinéraire CSR balisé | déplacer la page `.nexy` ou écrire l'itinéraire sous forme de page `.nexy` |
| client | n'importe quel fichier `.nexy` sous `src/routes/` | écrivez-les en tant que composants de framework, ou définissez `useCSR = False` |
| les deux | plus d'un framework frontend dans `useFF` | `useFF must configure exactly one frontend framework` |
| client | `useRouter` (routeur modulaire) | `useCSR requires file-based routing` |
| client | non `useFF` | `useCSR requires a client framework` |

Les fichiers et dossiers commençant par `_` ou `.` sont ignorés par cette vérification.

## Lequel

- **Contenu, marketing, documentation, sites SEO-first** : mode serveur avec îlots.
- **Tableaux de bord et applications avec navigation client riche** : mode client.
- **Un site de contenu avec une section de type application** : mode serveur avec un groupe de routes CSR marqué.
- **Une Python API avec une application client en haut** : mode client, avec des `.py` gestionnaires à côté des pages.

## Prochaines étapes

- [Mises en page](layouts/README.md)
- [Rendu](../../rendering/README.md)
- [Configuration](../../reference/config.md)
