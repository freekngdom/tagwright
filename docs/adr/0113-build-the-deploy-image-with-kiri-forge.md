# ADR 0113: Build the deploy image with Kiri Forge and check its CPU

- **Status**: Accepted
- **Date**: 2026-11-30
- **Supersedes in part**: [0084](0084-locally-built-image-deployment.md) (the build command `docker buildx build --platform linux/amd64 -t tagwright:latest --load .`)

## Context

The owner's Mac now runs its containers in Kiri. Under Kiri, `docker buildx build --platform linux/amd64` uses a BuildKit `docker-container` builder that offers only `linux/arm64` and has no amd64 emulator. It did not refuse the build: it pulled the arm64 base images and produced an image labelled amd64 whose programs are arm64 (`uname -m` in it said `aarch64`). Deployed, that image would not run on the amd64 server. On 2026-11-30 the release with ADR 0112 was therefore built once on the server itself.

Kiri Forge (`kiri-forge`, short `kfg`, installed with Kiri 0.3.0) builds the same Dockerfiles and hands `RUN` steps to Kiri's engine, which runs amd64 containers. A test build of Tagwright with `kiri-forge build --platform linux/amd64` gave an image whose `uname -m`, Python and the `drcalc` and `fpscan` binaries are x86-64, with `drcalc`, `rsgain` and `fpscan` present (about 4 minutes from a cold cache). The owner chose Forge as the build for the deploy.

## Decision

- `deploy-linux.sh` builds with `kiri-forge build --platform linux/amd64 -t tagwright:latest .` on the owner's Mac. The image lands in Kiri's Docker, where `docker save` takes it as before.
- **The script checks the CPU before anything leaves the Mac**: it runs `uname -m` in the new image and stops unless it prints `x86_64`. A mislabelled image never reaches the server, whatever builder made it.
- **Rollback tag**: on the server, before `docker load`, the running `tagwright:latest` is tagged `tagwright:previous` (what 0084 asked for and the script did not do). Rolling back is `docker tag tagwright:previous tagwright:latest` and `docker compose up -d` in the stack.
- Everything else in 0084 stays: the smoke test on scratch folders, `docker save`, `scp`, `docker load`, `docker compose up -d` in Dockge's stack directory, no pull on the server, the GHCR workflow for releases.

## Consequences

- Deploys from the Mac work again under Kiri; building on the server is not the normal path.
- The deploy needs `kiri-forge` on the Mac's `PATH` (Kiri installs it in `~/.kiri/bin`).
- Forge follows BuildKit's Dockerfile rules but not every BuildKit feature (other frontends, some cache backends); the Tagwright Dockerfile uses none of them.
