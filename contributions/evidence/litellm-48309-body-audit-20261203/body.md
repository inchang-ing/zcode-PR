## Summary

The `UI_BUILD_IMAGE` pin predates the 2026-10-21 Node.js security releases: `node:24.19-alpine3.24` is below the patched minimum `24.22.1` on the 24.x line.

Bump the pin to `node:24.22.1-alpine3.24` with its manifest digest, cross-verified against the official `node:24.22.1-alpine3.24` manifest (the same digest other projects quote after bumping for the same advisory).

Part of #48299

## Scope note

The runtime image's Wolfi-provided `nodejs` is pulled at build time; bringing a running container to `v26.12.1` needs a base-image rebuild on the release side. This change covers the UI build stage that the Dockerfile pins explicitly (the comment there says the digest is bumped on Node upgrades - this is that bump).

## Disclosure

The original patch used ZCode/GLM assistance. This description audit used OpenAI Codex and does not attest to personal review by the account owner.

## Current validation status

At head `8daa0bf66c600c9840693286e3d299e7eb398e5c`, the observed GitHub status is a passing CLA check with no CheckRuns. The [official Docker Hub listing](https://hub.docker.com/layers/library/node/24.22.1-alpine/images/sha256-398bcf38afb035ae76feb9ad3c7493a93feff4751351c65310811761e37bbfc7) lists the `24.22.1-alpine3.24` alias with the index digest used by this patch. This audit did not run a Docker build or establish complete security coverage.
