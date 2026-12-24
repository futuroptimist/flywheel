import { readFileSync } from 'node:fs';
import { expect, test } from '@jest/globals';

const workflow = readFileSync(
  new URL('../.github/workflows/docs-site.yml', import.meta.url),
  'utf8'
);

test('docs site builds for pull requests and uploads the Pages artifact', () => {
  const build = workflow.split('\n  build:\n')[1]?.split('\n  deploy:\n')[0];
  expect(workflow).toMatch(
    /^ {2}pull_request:\n {4}paths:\n {6}- 'docs-site\/\*\*'\n {6}- '\.github\/workflows\/docs-site\.yml'/m
  );
  expect(build).toContain('test -s dist/index.html');
  expect(build).toMatch(/actions\/upload-pages-artifact@v5/);
  expect(build).not.toMatch(/github-pages|actions\/deploy-pages/);
});

test('docs site publishes only on a push to main', () => {
  const deploy = workflow.split('\n  deploy:\n')[1];
  expect(workflow).toMatch(/^ {2}push:\n {4}branches: \[main\]/m);
  expect(deploy).toMatch(
    /^ {4}if: github\.event_name == 'push' && github\.ref == 'refs\/heads\/main'$/m
  );
  expect(deploy).toMatch(/^ {4}needs: build$/m);
  expect(deploy).toMatch(/actions\/deploy-pages@v5/);
});

test('artifact-only builds cannot cancel pending main publications', () => {
  expect(workflow).toContain(
    "group: ${{ github.event_name == 'push' && github.ref == 'refs/heads/main' && 'pages' || format('pages-artifact-{0}', github.run_id) }}"
  );
  expect(workflow).toContain('cancel-in-progress: false');
});
