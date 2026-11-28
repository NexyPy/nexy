// Runs writeDocuments with one CSR route in a server project, and with no CSR route at all.
//   node mixed_documents.mjs <marked|none>
// `vite` is a stub whose server loads the two routes below; the scenario prints the written files.
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { registerHooks } from "node:module";
import { pathToFileURL } from "node:url";

const kind = process.argv[2];
const SOURCE = new URL("../../nexy/modules/frontend/document.ts", import.meta.url);
const { createElement } = await import("react");

globalThis.__nexyRoute = {
  default: () => createElement("h1", null, "Page"),
};

registerHooks({
  resolve(specifier, context, next) {
    if (specifier === "vite") return { url: "nexy-stub:vite", shortCircuit: true };
    if (specifier.startsWith("react")) return next(specifier, { ...context, parentURL: import.meta.url });
    return next(specifier, context);
  },
  load(url, context, next) {
    if (url !== "nexy-stub:vite") return next(url, context);
    const source =
      "export const createServer = async () => ({ ssrLoadModule: async () => globalThis.__nexyRoute, close: async () => {} })";
    return { format: "module", source, shortCircuit: true };
  },
});

const project = fs.mkdtempSync(path.join(os.tmpdir(), "nexy-mixed-documents-"));
const nexyDir = path.join(project, "__nexy__");
fs.mkdirSync(path.join(nexyDir, "src"), { recursive: true });
fs.writeFileSync(
  path.join(nexyDir, "mode.auto.json"),
  JSON.stringify({
    csr: false,
    framework: "react",
    basePath: "",
    csrRoutes: kind === "marked" ? ["/src/routes/dashboard/index.tsx"] : [],
    csrLayouts: [],
  })
);
const routes = [
  { path: "/", file: "/src/routes/index.tsx", layouts: [] },
  { path: "/dashboard", file: "/src/routes/dashboard/index.tsx", layouts: [] },
];
fs.writeFileSync(
  path.join(nexyDir, "src", "routes.client.auto.ts"),
  `export const NEXY_ROUTES = ${JSON.stringify(routes)}\n`
);
process.chdir(project);

const written = [];
let error = null;
try {
  const { writeDocuments } = await import(SOURCE.href);
  await writeDocuments();
  const root = path.join(nexyDir, "client", "static");
  if (fs.existsSync(root)) {
    for (const entry of fs.readdirSync(root, { recursive: true })) {
      if (String(entry).endsWith(".html")) written.push(String(entry).split(path.sep).join("/"));
    }
  }
} catch (caught) {
  error = String(caught?.stack ?? caught);
} finally {
  fs.rmSync(project, { recursive: true, force: true });
}
process.stdout.write("@@" + JSON.stringify({ written: written.sort(), error }) + "@@");
