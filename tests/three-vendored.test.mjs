import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { expect, test } from '@jest/globals';

const digest = (url) =>
  createHash('sha256').update(readFileSync(url)).digest('hex');

test.each(['three.core.min.js', 'three.module.min.js'])(
  'serves the locked Three.js byte-for-byte: %s',
  (filename) => {
    expect(
      digest(new URL(`../webapp/static/js/${filename}`, import.meta.url))
    ).toBe(
      digest(
        new URL(`../node_modules/three/build/${filename}`, import.meta.url)
      )
    );
  }
);
