import { readFileSync, writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { transformSync } from 'esbuild';

/**
 * Three r187 no longer publishes minified browser modules. Generate the same
 * two-module layout from the locked upstream build using a pinned minifier.
 */
export function buildThreeBundles() {
  const read = (name) =>
    readFileSync(
      new URL(`../node_modules/three/build/${name}`, import.meta.url),
      'utf8'
    );
  const core = read('three.core.js');
  const originalModule = read('three.module.js');
  const specifier = "from './three.core.js'";
  // The WebGL module imports and re-exports core. Reject an upstream layout
  // change instead of generating any browser module with a missing import.
  if (originalModule.split(specifier).length !== 3) {
    throw new Error('Unexpected Three.js core module import/re-export layout');
  }
  const module = originalModule.replaceAll(
    specifier,
    "from './three.core.min.js'"
  );
  const minify = (source) =>
    transformSync(source, {
      format: 'esm',
      minify: true,
      legalComments: 'inline',
      target: 'esnext',
      // Escape shader template newlines without changing their string values.
      supported: { 'template-literal': false },
    }).code;
  return {
    'three.core.min.js': minify(core),
    'three.module.min.js': minify(module),
  };
}

// Use a normal command rather than generating assets automatically when npm
// installs; the committed bytes are reviewed and checked by the test suite.
if (
  process.argv[1] &&
  import.meta.url === pathToFileURL(process.argv[1]).href
) {
  for (const [name, source] of Object.entries(buildThreeBundles())) {
    writeFileSync(
      new URL(`../webapp/static/js/${name}`, import.meta.url),
      source
    );
  }
}
