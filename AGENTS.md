# Clay cloud render worker

**This repository is public.** It is the GitHub Actions shell that renders SalesSquad/clay-world-kit off the owner's Mac:
the kit goes in as an encrypted payload and the renders come out as an encrypted artifact. Never commit kit source, renders
or the key. It also carries a fixed Blender Linux download bridge and two Blender smoke scripts.

## Check

```sh
bash .dot/check.sh
```

From the root, a second or so. It verifies that the payload is still ciphertext, that no tracked file is named like an
image, model, video, sound, archive, page or key (kit source in `.py` is for you to notice), that the Python scripts and
workflow shell blocks parse, and that the Blender archive hash agrees between the installer, the bridge workflow and its
document. It renders nothing: the smoke scripts need Blender.

## Where things are

- `clay-payload.tar.gz.enc` and `.github/workflows/cloud-worker.yml` are written here by `tools/cloud_sync.py push` in
  SalesSquad/clay-world-kit, which commits and pushes to this repository. Edit the workflow in that repository
  (`cloud/cloud-worker.yml`); an edit here is overwritten by the next push.
- The payload is only as new as the last push, not the kit's current source.
- `.github/workflows/blender-artifact-bridge.yml`, `scripts/` and `docs/BLENDER_ARTIFACT_BRIDGE.md`: the Blender bridge,
  maintained here. Version and SHA-256 are pinned in the workflow, the installer and the document; change all three together.

## How a change goes out

Nothing runs on merge. Both workflows are started by hand (`workflow_dispatch`); the render one needs the repository secret
`CLAY_PAYLOAD_KEY`.

<!-- agent-layout:entry:v1 -->
Read the [project agent guide](docs/agent/README.md) for ownership, implementation paths, checks and research handoff.
<!-- agent-layout:entry:end sha256=60ce9be3bafb1a943322cf7408e80073d1a46ad240d13fa86437f6a760d408c3 -->
