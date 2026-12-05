# Frontend PWA Runtime Dependency Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Restore startup of the GPT Researcher frontend production image after development dependencies are pruned.

**Architecture:** Keep the current Next.js configuration and Docker stages. Move its statically imported PWA plugin to runtime dependencies, preserving the locked resolution; validate at the real configuration and container entrypoints.

**Tech Stack:** npm lockfile, Next.js, Node 18 Alpine, Docker on Linux.

**Spec:** E:/zcode-PR/work/mail-pr-20261203/gpt2400/design.md

## Global Constraints

Preserve plugin version, PWA behavior, and development dependency pruning. No provider credentials or backend execution. No registry publish in diagnostics. New PR requires live collision and capacity checks, exact-head evidence, truthful AI disclosure, and independent review.

## Review Focus

- The lockfile must retain the exact resolved versions and integrity values.
- Production configuration must import after real npm pruning, not just pass a JSON assertion.
- The actual Docker entrypoint must stay running and return HTTP successfully.
- Startup validation must not require real LLM or search API credentials.
- Report any unrelated build/platform failure accurately; do not weaken the test to force success.

### Task 1: Runtime dependency correction

**Files:** `frontend/nextjs/package.json`, `frontend/nextjs/package-lock.json`; choose the smallest regression guard after inspecting existing CI.

- [x] Complete current policy, full open-PR file pagination, searches, and isolated checkout.
- [x] Run the original production configuration smoke check and confirm missing-plugin failure.
- [x] Move only the plugin classification and regenerate equivalent lock metadata.
- [x] Repeat the smoke check and build/start the real Linux frontend Docker image.
- [x] Review exact diff and evidence independently; run the contribution evidence gate.
- [x] Recheck live collisions/capacity, publish the PR, register it, and observe its first checks.
