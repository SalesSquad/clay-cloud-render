# Blender Linux artifact bridge

This public repository exposes the unmodified official Blender 5.2.5 LTS Linux
archive as a short-lived GitHub Actions artifact for isolated Chat Linux
executors that cannot use general network egress.

## Security and source contract

- Workflow: `.github/workflows/blender-artifact-bridge.yml`
- Official source: `download.blender.org/release/Blender5.2/`
- Archive: `blender-5.2.5-linux-x64.tar.xz`
- Expected bytes: `384243164`
- Expected SHA-256:
  `6a93f1316ea794dec3027129fbc05f48b368184be25a8f993dd0301a6020a204`
- Artifact retention: one day.
- The workflow uses only GitHub-owned actions and no repository secrets.
- No private ClayKit payload, source, render or credential enters this workflow.

The GitHub Actions artifact ZIP has its own provider digest. Verify both the
provider artifact digest and the inner official archive hash before extraction.

## Produce and receive

1. Dispatch `blender-artifact-bridge.yml` from exact `main`.
2. Require a successful run whose `head_sha` equals the expected repository
   revision.
3. Read the run's artifact metadata and download it through the authenticated
   GitHub artifact action.
4. Materialize the returned file reference in the isolated executor.
5. Extract the artifact ZIP and verify `receipt.json` and the official archive
   SHA-256.

Do not encode the archive into text tools, move credentials or substitute a
mirror without a separate reviewed source and digest.

## Install in an isolated Linux executor

```bash
scripts/install_blender_linux.sh /absolute/path/blender-5.2.5-linux-x64.tar.xz
$HOME/.local/bin/blender --version
```

The installer is user-scoped and create/replace-only under
`$HOME/.local/opt/blender-5.2.5`. It verifies the exact archive SHA before
extraction and links `$HOME/.local/bin/blender`. `BLENDER_INSTALL_ROOT` and
`BLENDER_BIN_DIR` may be set for another user-owned destination.

## Qualification smoke

```bash
BLENDER_SMOKE_OUT=/absolute/output \
  $HOME/.local/bin/blender --background --factory-startup \
  --python scripts/blender_smoke.py
```

The smoke creates an original clay-like scene, renders bounded Eevee and Cycles
CPU images, saves a `.blend`, exports a GLB, imports that GLB into a clean scene
and writes `receipt.json` with source version, hashes and observed timings.
This proves the local Blender runtime and GLB pipeline. It does not prove
RealityKit, USDZ, physical-device performance or artistic parity with ClayKit.
