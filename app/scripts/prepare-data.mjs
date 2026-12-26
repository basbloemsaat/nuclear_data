// Copies the Python pipeline's output into the app and generates TypeScript types
// from the schema (ADR 0001, 0007). Run the pipeline first:
//   uv run nuclear-data-schema && uv run nubase-2020 && uv run nubase-2026
// Nothing here parses evaluator notation; it only moves files and lists sources.
import { compile } from 'json-schema-to-typescript';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const app = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const repo = path.resolve(app, '..');
const schemaDist = path.join(repo, 'packages/nuclear-data-schema/dist');
const sourcesRoot = path.join(repo, 'data_sources');
const staticData = path.join(app, 'static/data');
const generated = path.join(app, 'src/lib/generated');

function need(file) {
	if (!fs.existsSync(file)) {
		console.error(`Missing ${path.relative(repo, file)}. Run the Python pipeline first.`);
		process.exit(1);
	}
	return file;
}

fs.rmSync(staticData, { recursive: true, force: true });
fs.mkdirSync(staticData, { recursive: true });
fs.mkdirSync(generated, { recursive: true });

// Types: one schema, one module.
const schema = JSON.parse(fs.readFileSync(need(path.join(schemaDist, 'schema.json')), 'utf8'));
const ts = await compile(schema, 'Bundle', {
	bannerComment: '/* Generated from packages/nuclear-data-schema by scripts/prepare-data.mjs. Do not edit. */',
	additionalProperties: false,
	unreachableDefinitions: true
});
fs.writeFileSync(path.join(generated, 'schema.ts'), ts);

fs.copyFileSync(need(path.join(schemaDist, 'elements.json')), path.join(staticData, 'elements.json'));

// Every data source package writes dist/<source id>/<family>.json.
const sources = [];
for (const pkg of fs.readdirSync(sourcesRoot).sort()) {
	const dist = path.join(sourcesRoot, pkg, 'dist');
	if (!fs.existsSync(dist)) continue;
	for (const id of fs.readdirSync(dist).sort()) {
		const dir = path.join(dist, id);
		if (!fs.statSync(dir).isDirectory()) continue;
		const families = fs.readdirSync(dir).filter((f) => f.endsWith('.json')).sort();
		if (families.length === 0) continue;
		fs.mkdirSync(path.join(staticData, id));
		let meta;
		for (const file of families) {
			fs.copyFileSync(path.join(dir, file), path.join(staticData, id, file));
			meta ??= JSON.parse(fs.readFileSync(path.join(dir, file), 'utf8')).source;
		}
		sources.push({ ...meta, families: families.map((f) => f.replace(/\.json$/, '')) });
	}
}
if (sources.length === 0) {
	console.error('No data source output found under data_sources/*/dist.');
	process.exit(1);
}
fs.writeFileSync(path.join(staticData, 'sources.json'), JSON.stringify(sources, null, 1) + '\n');
console.log(`Prepared ${sources.map((s) => s.id).join(', ')} and generated src/lib/generated/schema.ts`);
