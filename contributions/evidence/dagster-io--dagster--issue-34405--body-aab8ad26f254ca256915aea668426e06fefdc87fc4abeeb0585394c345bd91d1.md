## Summary & Motivation

Fixes #34405 by rendering the daemon and webserver `command` lists as YAML block sequences. Strict YAML parsers can reject the previous multiline flow sequences because the closing bracket was aligned with `command`. The shared webserver template also covers the optional read-only Deployment.

## Test Plan

- With Helm 4.3.1 on Windows, YAMLrocks 0.7.0 rejects the baseline daemon and webserver manifests at the closing bracket and accepts the updated manifests, including the read-only webserver.
- PyYAML 6.0.3 confirms identical `command` arrays between revisions for the daemon, webserver, and read-only webserver.
- Helm 4.3.1 strict lint fails on both revisions with the same `engine` metadata warnings in the bundled PostgreSQL and RabbitMQ charts.
- Buildkite is waiting at its manual `Unblock?` step. Its test jobs have yet to run. [Buildkite #3971](https://buildkite.com/dagster/unit-tests/builds/3971)

Codex assisted with local verification and this description update.

## Changelog

The Helm chart now emits YAML block sequences for daemon and webserver container commands so strict YAML parsers can read them.
