const { defineConfig } = require('@playwright/test');

const baseURL = process.env.DEMO_BASE_URL || 'http://127.0.0.1:8787';
module.exports = defineConfig({
  workers: 1,
  testMatch: 'site.spec.js',
  use: {
    baseURL,
    launchOptions: { args: ['--enable-unsafe-swiftshader'] },
  },
  webServer: process.env.DEMO_BASE_URL ? undefined : {
    command: 'npm run dev',
    url: baseURL,
    env: { WRANGLER_SEND_METRICS: 'false' },
  },
});
