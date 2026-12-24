const { test, expect } = require('@playwright/test');
const { readFileSync } = require('node:fs');
const { createHash } = require('node:crypto');

const digest = bytes => createHash('sha256').update(bytes).digest('hex');
for (const name of ['conway', 'demo', 'doomfire']) {
  test(name + ' serves the original binary and renders inside an iframe', async ({ page, baseURL, request }) => {
    const response = await request.get('/' + name + '/wasm');
    expect(response.status()).toBe(200);
    expect(response.headers()['content-type']).toMatch(/^application\/wasm\b/);
    expect(digest(await response.body())).toBe(digest(readFileSync('dist/' + name + '.wasm')));

    const errors = [];
    page.on('pageerror', err => errors.push(err.message));
    page.on('console', msg => {
      if (msg.type() === 'error') errors.push(msg.text());
    });
    const src = new URL('/' + name + '?embed=1', baseURL);
    await page.setContent('<iframe width="800" height="600" src="' + src.href + '"></iframe>');
    const canvas = page.frameLocator('iframe').locator('canvas');
    await expect(canvas).toBeVisible({ timeout: 12000 });
    await canvas.click();
    if (name === 'demo') await page.keyboard.press('ArrowRight');
    // A blank canvas can be visible even when the Go runtime fails to start.
    const firstFrame = digest(await canvas.screenshot());
    await expect.poll(async () => digest(await canvas.screenshot()), {
      message: 'Expected the rendered pixels to change',
      timeout: 10000,
    }).not.toBe(firstFrame);
    expect(errors).toEqual([]);
    const slash = await request.get('/' + name + '/');
    expect(slash.status()).toBe(200);
    expect(new URL(slash.url()).pathname).toBe('/' + name);
  });
}

test('unknown paths are not treated as executable demos', async ({ request }) => {
  for (const url of ['/missing', '/missing/wasm', '/demo/wasm/extra']) {
    expect((await request.get(url)).status()).toBe(404);
  }
});
