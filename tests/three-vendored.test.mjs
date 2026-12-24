import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { expect, test } from '@jest/globals';
import { buildThreeBundles } from '../scripts/vendor-three.mjs';
import * as upstream from 'three';
import * as served from '../webapp/static/js/three.module.min.js';
import { OBJLoader } from '../webapp/static/js/OBJLoader.js';

const digest = (value) => createHash('sha256').update(value).digest('hex');
const expected = buildThreeBundles();

test.each(Object.keys(expected))(
  'serves the regenerated locked Three.js browser bundle byte-for-byte: %s',
  (filename) => {
    expect(
      digest(
        readFileSync(
          new URL(`../webapp/static/js/${filename}`, import.meta.url)
        )
      )
    ).toBe(digest(expected[filename]));
  }
);

test('preserves the upstream exports and the viewer OBJ loader entry point', () => {
  expect(served.REVISION).toBe(upstream.REVISION);
  expect(Object.keys(served).sort()).toEqual(Object.keys(upstream).sort());
  expect(served.ShaderChunk).toEqual(upstream.ShaderChunk);
  const model = new OBJLoader().parse('v 0 0 0\nv 1 0 0\nv 0 1 0\nf 1 2 3\n');
  expect(model).toBeInstanceOf(served.Group);
  expect(model.children[0].geometry.attributes.position.count).toBe(3);
});
