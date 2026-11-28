import bpy, json, hashlib, os, time
from mathutils import Vector
from pathlib import Path

OUT = Path(os.environ.get('BLENDER_SMOKE_OUT', 'blender-smoke')).resolve()
OUT.mkdir(parents=True, exist_ok=True)
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)

# Clay-like hero geometry.
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1.05, location=(0, 0, 1.15))
hero = bpy.context.active_object
hero.name = 'ClayHero'
hero.scale = (1.0, 0.88, 1.08)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
displace = hero.modifiers.new('SoftClay', 'DISPLACE')
noise = bpy.data.textures.new('ClayNoise', type='CLOUDS')
noise.noise_scale = 0.22
noise.noise_depth = 2
displace.texture = noise
displace.strength = 0.035
displace.texture_coords = 'GLOBAL'
bpy.context.view_layer.objects.active = hero
bpy.ops.object.modifier_apply(modifier=displace.name)
bpy.ops.object.shade_smooth()
mat = bpy.data.materials.new('ClayRose')
mat.diffuse_color = (0.61, 0.23, 0.20, 1.0)
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get('Principled BSDF')
bsdf.inputs['Base Color'].default_value = (0.61, 0.23, 0.20, 1.0)
bsdf.inputs['Roughness'].default_value = 0.72
bsdf.inputs['Specular IOR Level'].default_value = 0.28
hero.data.materials.append(mat)

# Ground.
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=2.7, depth=0.28, location=(0, 0, 0.0))
ground = bpy.context.active_object
ground.name = 'ClayIsland'
bpy.ops.object.shade_smooth()
ground_mat = bpy.data.materials.new('ClayGround')
ground_mat.use_nodes = True
ground_bsdf = ground_mat.node_tree.nodes.get('Principled BSDF')
ground_bsdf.inputs['Base Color'].default_value = (0.31, 0.50, 0.24, 1.0)
ground_bsdf.inputs['Roughness'].default_value = 0.82
ground.data.materials.append(ground_mat)

for index, x in enumerate((-1.35, 1.3)):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=32,
        ring_count=16,
        radius=0.34,
        location=(x, 0.15 if index else -0.15, 0.42),
    )
    accent = bpy.context.active_object
    accent.name = f'Accent_{index}'
    accent.scale.z = 1.35
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.ops.object.shade_smooth()
    accent.data.materials.append(mat.copy())

def point_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

bpy.ops.object.camera_add(location=(5.4, -6.2, 4.4))
camera = bpy.context.active_object
camera.name = 'Camera'
bpy.context.scene.camera = camera
point_at(camera, (0, 0, 0.85))
camera.data.lens = 52

for light_type, location, energy, size, target in (
    ('AREA', (3.8, -3.0, 6.0), 900, 4.0, (0, 0, 0.6)),
    ('AREA', (-4.0, -1.0, 3.2), 500, 3.0, (0, 0, 1.0)),
    ('AREA', (0.5, 4.5, 4.8), 650, 2.5, (0, 0, 1.0)),
):
    bpy.ops.object.light_add(type=light_type, location=location)
    light = bpy.context.active_object
    light.data.energy = energy
    light.data.size = size
    point_at(light, target)

scene = bpy.context.scene
scene.render.resolution_x = 320
scene.render.resolution_y = 320
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.film_transparent = False
scene.world.color = (0.055, 0.045, 0.04)

scene.render.engine = 'BLENDER_EEVEE'
scene.render.filepath = str(OUT / 'clay-eevee.png')
started = time.perf_counter()
bpy.ops.render.render(write_still=True)
eevee_seconds = time.perf_counter() - started

blend_path = OUT / 'clay-smoke.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

for obj in bpy.context.selected_objects:
    obj.select_set(False)
for obj in bpy.context.scene.objects:
    if obj.type in {'MESH', 'EMPTY'}:
        obj.select_set(True)
glb_path = OUT / 'clay-smoke.glb'
bpy.ops.export_scene.gltf(
    filepath=str(glb_path), export_format='GLB', use_selection=True, export_yup=True
)

cycles_seconds = None
cycles_status = 'not_run'
try:
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 8
    scene.render.resolution_x = 192
    scene.render.resolution_y = 192
    scene.render.filepath = str(OUT / 'clay-cycles.png')
    started = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    cycles_seconds = time.perf_counter() - started
    cycles_status = 'passed'
except Exception as error:
    cycles_status = f'blocked:{type(error).__name__}:{error}'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(glb_path))
imported_meshes = sorted(obj.name for obj in bpy.context.scene.objects if obj.type == 'MESH')

def sha256(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()

receipt = {
    'schema': 'mikael.blender-toolchain-smoke/v1',
    'blenderVersion': bpy.app.version_string,
    'buildHash': bpy.app.build_hash.decode() if isinstance(bpy.app.build_hash, bytes) else str(bpy.app.build_hash),
    'platform': bpy.app.build_platform.decode() if isinstance(bpy.app.build_platform, bytes) else str(bpy.app.build_platform),
    'eevee': {
        'status': 'passed',
        'seconds': round(eevee_seconds, 3),
        'sha256': sha256(OUT / 'clay-eevee.png'),
    },
    'cycles': {
        'status': cycles_status,
        'seconds': round(cycles_seconds, 3) if cycles_seconds is not None else None,
        'sha256': sha256(OUT / 'clay-cycles.png') if (OUT / 'clay-cycles.png').exists() else None,
    },
    'blend': {'bytes': blend_path.stat().st_size, 'sha256': sha256(blend_path)},
    'glb': {
        'bytes': glb_path.stat().st_size,
        'sha256': sha256(glb_path),
        'reimportedMeshes': imported_meshes,
    },
}
(OUT / 'receipt.json').write_text(json.dumps(receipt, indent=2, sort_keys=True) + '\n')
print(json.dumps(receipt, sort_keys=True))
