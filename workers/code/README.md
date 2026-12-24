# Blog demos

[code.sknk.ws](https://code.sknk.ws/) serves the WebAssembly demos embedded in the blog. Each project publishes its own Go binary. This directory contains the shared HTML, asset build, browser tests and Cloudflare Workers Static Assets configuration.

| Blog post | Demo | Source |
| --- | --- | --- |
| [Conway](https://blog.sknk.ws/code/conway/) | [/conway](https://code.sknk.ws/conway) | [conway](https://github.com/michaelmcallister/conway) |
| [Demo](https://blog.sknk.ws/code/demos/) | [/demo](https://code.sknk.ws/demo) | [demo](https://github.com/michaelmcallister/demo) |
| [Doom fire](https://blog.sknk.ws/code/doomfire/) | [/doomfire](https://code.sknk.ws/doomfire) | [doomfire](https://github.com/michaelmcallister/doomfire) |

## Test locally

Run these commands from this directory with Node 24, Python 3 and curl installed.

```sh
npm ci --ignore-scripts
npm run build
npx --no-install playwright install --only-shell chromium
npm test
npm run deploy -- --dry-run
```

Run `npm run dev` to browse the demos at http://127.0.0.1:8787/. To test production against the local build, run `DEMO_BASE_URL=https://code.sknk.ws npm test`.

The build verifies SHA-256 digests for all three binaries, the Go runtime and its license before replacing `dist/`. Internal rewrites preserve each demo’s `/wasm` URL. Playwright checks the served bytes and MIME types, canvas animation inside iframes, redirects and 404 responses.

## Publish a release

Review the new release against its source, update the tag and digest in [build.py](build.py) and check the Go runtime version. Open a pull request to run the [Code demos workflow](../../.github/workflows/code-demos.yml). Revert the version change to roll back.

Changes to the demos or their workflow on `master` publish `sknk-code` after validation. Blog posts and Markdown-only edits skip publication. To redeploy manually, run `gh workflow run code-demos.yml --ref master`. After deployment the workflow tests both the Worker URL and the production hostname.

The `code-demos` GitHub environment allows only `master`. It holds `CLOUDFLARE_ACCOUNT_ID` and `CLOUDFLARE_WORKERS_API_TOKEN`, scoped to publishing the existing Worker. DNS and the hostname route are managed separately.
