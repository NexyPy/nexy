// Renders one dynamic client route through writeDocuments and reports the hrefs of its shell.
// A root layout reads the location exactly as usePathname() does during a server render.
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { registerHooks } from "node:module";
import { pathToFileURL } from "node:url";

const SOURCE = new URL("../../nexy/modules/frontend/document.ts", import.meta.url);
const { createElement } = await import("react");

const layout = () => {
  const location = globalThis.__NEXY_LOCATION__ ?? { pathname: "/" };
  return createElement("a", { href: `/en${location.pathname}` }, "EN");
};
const page = () => null;

registerHooks({
  resolve(specifier, context, next) {
    if (specifier === "vite") return { url: "nexy-stub:vite", shortCircuit: true };
    if (specifier.startsWith("react")) return next(specifier, { ...context, parentURL: import.meta.url });
    return next(specifier, context);
  },
  load(url, context, next) {
    if (url !== "nexy-stub:vite") return next(url, context);
    const source = `export const createServer = async () => ({
      ssrLoadModule: async file => ({ default: file.includes("/layout.tsx") ? globalThis.__nexyLayout : globalThis.__nexyPage }),
      close: async () => {}
    })`;
    return { format: "module", source, shortCircuit: true };
  },
});

globalThis.__nexyLayout = layout;
globalThis.__nexyPage = page;

const project = fs.mkdtempSync(path.join(os.tmpdir(), "nexy-shell-location-"));
const nexyDir = path.join(project, "__nexy__");
fs.mkdirSync(path.join(nexyDir, "src"), { recursive: true });
fs.writeFileSync(path.join(nexyDir, "mode.auto.json"), JSON.stringify({ csr: true, framework: "react" }));
const route = {
  path: "/{lang}/about",
  file: "/src/routes/[lang]/about.tsx",
  layouts: ["/src/routes/layout.tsx"],
  params: ["lang"],
};
fs.writeFileSync(
  path.join(nexyDir, "src", "routes.client.auto.ts"),
  `export const NEXY_ROUTES = ${JSON.stringify([route])}\n`
);
process.chdir(project);

const report = { hrefs: [], error: null };
try {
  const { writeDocuments } = await import(SOURCE.href);
  await writeDocuments();
  const shell = path.join(nexyDir, "client", "static", "src/routes/[lang]/about.shell.html");
  const html = fs.readFileSync(shell, "utf8");
  report.hrefs = [...html.matchAll(/href="([^"]*)"/g)].map(match => match[1]);
} catch (caught) {
  report.error = String(caught?.stack ?? caught);
} finally {
  fs.rmSync(project, { recursive: true, force: true });
}
process.stdout.write("@@" + JSON.stringify(report) + "@@");
