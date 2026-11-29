// Runs the generated entry builder with stubbed glob and esbuild, then reports the files it wrote.
//   node entries.mjs <mixed|global>
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { registerHooks } from "node:module";
import { pathToFileURL } from "node:url";

const kind = process.argv[2];
const SOURCES = new URL("../../nexy/modules/frontend/scripts/", import.meta.url);
const sourceFiles = [
  "src/routes/dashboard/layout.tsx",
  "src/routes/dashboard/index.tsx",
  "src/routes/index.tsx",
  "src/components/card.tsx",
];

const STUBS = {
  glob: `export const glob = { sync: () => globalThis.__nexyEntriesFiles }`,
  esbuild: `
import fs from "node:fs";
const esbuild = {
  build: async ({ outfile }) => {
    fs.writeFileSync(outfile, "export default function Component() {}\\n");
  }
};
export default esbuild;
`,
};

registerHooks({
  resolve(specifier, context, next) {
    if (specifier in STUBS) return { url: `nexy-stub:${specifier}`, shortCircuit: true };
    if (specifier === './utils') return next('./utils.ts', context);
    if (specifier === './excludes') return next('./excludes.ts', context);
    return next(specifier, context);
  },
  load(url, context, next) {
    const name = url.startsWith("nexy-stub:") ? url.slice("nexy-stub:".length) : null;
    if (name) return { format: "module", source: STUBS[name], shortCircuit: true };
    return next(url, context);
  },
});

const project = fs.mkdtempSync(path.join(os.tmpdir(), "nexy-entries-"));
const nexyDir = path.join(project, "__nexy__");
const scriptsDir = path.join(nexyDir, "scripts");
fs.mkdirSync(scriptsDir, { recursive: true });
for (const name of ["entries.ts", "utils.ts", "excludes.ts"]) {
  fs.copyFileSync(new URL(name, SOURCES), path.join(scriptsDir, name));
}
fs.mkdirSync(path.join(project, "node_modules", "react"), { recursive: true });
for (const file of sourceFiles) {
  const target = path.join(project, file);
  fs.mkdirSync(path.dirname(target), { recursive: true });
  fs.writeFileSync(target, "export default function Page() { return null }\n");
}
const mixed = kind === "mixed";
fs.writeFileSync(
  path.join(nexyDir, "mode.auto.json"),
  JSON.stringify({
    csr: !mixed,
    framework: "react",
    basePath: "",
    csrRoutes: mixed ? ["/src/routes/dashboard/index.tsx"] : ["/src/routes/dashboard/index.tsx"],
    csrLayouts: mixed ? ["/src/routes/dashboard/layout.tsx"] : ["/src/routes/dashboard/layout.tsx"],
  })
);
globalThis.__nexyEntriesFiles = sourceFiles;
process.chdir(project);

let finished = false;
const report = { files: [], groupImports: [], exitCode: null };
const realExit = process.exit;
process.exit = (code) => {
  if (finished) return realExit(code);
  finished = true;
  const root = path.join(nexyDir, "client", "entries");
  if (fs.existsSync(root)) {
    for (const entry of fs.readdirSync(root, { recursive: true })) {
      const name = String(entry).split(path.sep).join("/");
      if (fs.statSync(path.join(root, String(entry))).isFile()) report.files.push(name);
      if (name === "src/routes/dashboard/entry.ts") {
        report.groupImports = fs
          .readFileSync(path.join(root, name), "utf8")
          .split("\n")
          .filter(line => line.startsWith("import "));
      }
    }
  }
  report.files.sort();
  report.exitCode = code;
  process.stdout.write("@@" + JSON.stringify(report) + "@@");
  return realExit(code);
};

await import(pathToFileURL(path.join(scriptsDir, "entries.ts")).href);
