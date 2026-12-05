Fixes #2400.

`next.config.mjs` imports `@ducanh2912/next-pwa` when the production server starts, but the Docker build removes it with the development dependencies. Move the plugin to production dependencies and update the lockfile's runtime metadata. No locked package versions, download URLs, or integrity values change.

The Docker build also loads the production configuration after pruning, so a missing configuration import fails the build before an unusable image is published. The existing PWA configuration and dependency pruning stay in place.

Validation on Linux amd64 with Node 18.17.0 and npm 9.6.7:

- The same production install, prune, and configuration check fails with the missing PWA module on the test-only baseline and passes on the fixed commit.
- The actual frontend Dockerfile builds successfully, and its resulting container stays running while the home page returns HTTP 200.

[Linux comparison and build artifacts](https://github.com/inchang-ing/gpt-researcher/actions/runs/46926271806)

Validation covers the frontend on Linux amd64; backend/provider integrations and other architectures were not run. OpenAI Codex assisted with implementation and verification.
