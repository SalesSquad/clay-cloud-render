import bpy
import hashlib
import json
import os
from pathlib import Path
from pxr import Sdf, Usd, UsdUtils

blend = Path(os.environ.get('BLENDER_SMOKE_BLEND', 'blender-smoke/clay-smoke.blend')).resolve()
out = Path(os.environ.get('BLENDER_USDZ_OUT', 'blender-usdz-smoke')).resolve()
out.mkdir(parents=True, exist_ok=True)
if not blend.is_file():
    raise FileNotFoundError(f'missing blend input: {blend}')

bpy.ops.wm.open_mainfile(filepath=str(blend))
usdc = out / 'clay-smoke.usdc'
usdz = out / 'clay-smoke.usdz'
bpy.ops.wm.usd_export(
    filepath=str(usdc),
    selected_objects_only=False,
    export_animation=False,
    export_materials=True,
    export_textures_mode='NEW',
    relative_paths=True,
)
result = UsdUtils.CreateNewARKitUsdzPackage(Sdf.AssetPath(str(usdc)), str(usdz))
if result is False:
    raise RuntimeError('CreateNewARKitUsdzPackage returned false')
stage = Usd.Stage.Open(str(usdz))
if not stage:
    raise RuntimeError('unable to open generated USDZ stage')
prims = sorted(str(prim.GetPath()) for prim in stage.Traverse())

def sha256(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()

receipt = {
    'schema': 'mikael.blender-usdz-smoke/v1',
    'blenderVersion': bpy.app.version_string,
    'buildHash': bpy.app.build_hash.decode() if isinstance(bpy.app.build_hash, bytes) else str(bpy.app.build_hash),
    'packager': 'pxr.UsdUtils.CreateNewARKitUsdzPackage',
    'sourceBlend': {'path': str(blend), 'sha256': sha256(blend)},
    'usdc': {'bytes': usdc.stat().st_size, 'sha256': sha256(usdc)},
    'usdz': {'bytes': usdz.stat().st_size, 'sha256': sha256(usdz)},
    'stage': {
        'defaultPrim': str(stage.GetDefaultPrim().GetPath()) if stage.GetDefaultPrim() else None,
        'primCount': len(prims),
        'prims': prims,
    },
}
(out / 'receipt.json').write_text(json.dumps(receipt, indent=2, sort_keys=True) + '\n')
print(json.dumps(receipt, sort_keys=True))
