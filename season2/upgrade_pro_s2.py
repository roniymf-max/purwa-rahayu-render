# upgrade_pro_s2.py — Season 2 Film-Grade Engine:
# Optimal PBR Materials + 32-bit HDR Emissive Bloom + Bounded Volumetric Fog + Anti-Clipping Hood/Agal + AgX Punchy
import bpy, math

def _find_bsdf(nt):
    return next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)

def _add_micro_bump(nt, bsdf, scale=300.0, detail=5.0, strength=0.09, dist=0.0012, stretch_z=1.0):
    tc = nt.nodes.new('ShaderNodeTexCoord')
    vec = tc.outputs['Object']
    if stretch_z != 1.0:
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (1.0, 1.0, stretch_z)
        nt.links.new(vec, mp.inputs['Vector'])
        vec = mp.outputs['Vector']
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = scale
    nz.inputs['Detail'].default_value = detail
    nz.inputs['Roughness'].default_value = 0.6
    nt.links.new(vec, nz.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = strength
    bp.inputs['Distance'].default_value = dist
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
    if bsdf.inputs['Normal'].is_linked:
        prev = bsdf.inputs['Normal'].links[0].from_socket
        nt.links.new(prev, bp.inputs['Normal'])
    nt.links.new(bp.outputs['Normal'], bsdf.inputs['Normal'])

def fix_hoods_and_headgear(R, COLS):
    """Locks agal to head bone via ARMATURE (relative 1.05x scale!), strips facial weights from hoods, clean clearance."""
    face_kw = ('risorius', 'orbicularis', 'oculi', 'jaw', 'oris', 'levator', 'tongue')
    bpy.context.view_layer.update()
    for n, rig in R.items():
        col = COLS.get(n)
        if not col:
            continue
        for o in list(col.objects):
            if o.type != 'MESH':
                continue
            nm = o.name.lower()
            if nm.startswith('agal') and 'head' in rig.pose.bones:
                vg = o.vertex_groups.get('head') or o.vertex_groups.new(name='head')
                vg.add([v.index for v in o.data.vertices], 1.0, 'REPLACE')
                am = o.modifiers.new('AgalArm', 'ARMATURE')
                am.object = rig
                o.scale = (o.scale.x * 1.05, o.scale.y * 1.05, o.scale.z)

            if nm.startswith('hood') or 'hijab' in nm:
                head_vg = o.vertex_groups.get('head') or o.vertex_groups.new(name='head')
                bad_vgs = [vg for vg in o.vertex_groups if any(k in vg.name.lower() for k in face_kw)]
                if bad_vgs:
                    bad_idx = {vg.index for vg in bad_vgs}
                    for v in o.data.vertices:
                        extra = sum(g.weight for g in v.groups if g.group in bad_idx)
                        if extra > 0.0:
                            cur = sum(g.weight for g in v.groups if g.group == head_vg.index)
                            head_vg.add([v.index], min(1.0, cur + extra), 'REPLACE')
                    for vg in bad_vgs:
                        o.vertex_groups.remove(vg)

                disp = o.modifiers.new('HoodClear', 'DISPLACE')
                disp.direction = 'NORMAL'
                disp.mid_level = 0.0
                disp.strength = 0.0060 if 'hijab' in nm else 0.0040
                sol = o.modifiers.new('HoodThick', 'SOLIDIFY')
                sol.thickness = 0.0025
                sol.offset = -1.0

def upgrade_materials():
    """Optimal PBR materials for characters & village (crisp micro-bump, lifelike eyes, woven cloth, zero muddiness)."""
    cloth_kw = ('jacket', 'shirt', 'jeans', 'pants', 'tee', 'sarung', 'hijab', 'khimar', 'vest', 'skirt', 'tunic', 'peci', 'keffiyeh', 'agal', 'cloth', 'fabric', 'blouse', 'dress', 'hood', 'suit', 'blazer', 'celana', 'baju', 'batik')
    hair_kw = ('short0', 'hair', 'beard', 'mustache', 'brow', 'lash')
    shoe_kw = ('shoe', 'boot', 'sandal', 'slipper')
    eye_kw = ('high-poly', 'eye', 'cornea')

    for m in bpy.data.materials:
        if not m or not m.use_nodes or not m.node_tree:
            continue
        nm = m.name.lower()
        nt = m.node_tree

        # 1. Warm lifelike skin with subtle pores & balanced SSS
        if 'human.body' in nm or 'skin' in nm:
            for nd in nt.nodes:
                if nd.type == 'GROUP':
                    inp = nd.inputs
                    if 'Roughness' in inp: inp['Roughness'].default_value = 0.54
                    if 'Clearcoat' in inp: inp['Clearcoat'].default_value = 0.03
                    if 'Clearcoat Roughness' in inp: inp['Clearcoat Roughness'].default_value = 0.48
                    if 'Pore scale' in inp: inp['Pore scale'].default_value = 920.0
                    if 'Pore detail' in inp: inp['Pore detail'].default_value = 4.0
                    if 'Pore strength' in inp: inp['Pore strength'].default_value = 0.25
                    if 'SSS strength' in inp: inp['SSS strength'].default_value = 0.30
                    if 'SSS radius scale' in inp: inp['SSS radius scale'].default_value = 0.13
                    if 'SSS radius R' in inp: inp['SSS radius R'].default_value = 1.0
                    if 'SSS radius G' in inp: inp['SSS radius G'].default_value = 0.30
                    if 'SSS radius B' in inp: inp['SSS radius B'].default_value = 0.16
            continue

        bs = _find_bsdf(nt)
        if not bs:
            continue

        # 2. Glossy wet-cornea eye catchlights
        if any(k in nm for k in eye_kw) and 'eyebrow' not in nm and 'eyelash' not in nm:
            bs.inputs['Roughness'].default_value = 0.03
            bs.inputs['Specular IOR Level'].default_value = 0.88
            if 'Coat Weight' in bs.inputs:
                bs.inputs['Coat Weight'].default_value = 1.0
                bs.inputs['Coat Roughness'].default_value = 0.012
            continue

        # 3. Natural matte hair with fine anisotropic-feel bump
        if any(k in nm for k in hair_kw) and 'scalp' not in nm:
            if not bs.inputs['Roughness'].is_linked:
                bs.inputs['Roughness'].default_value = 0.78
            bs.inputs['Specular IOR Level'].default_value = 0.12
            if 'eyebrow' not in nm and 'eyelash' not in nm:
                _add_micro_bump(nt, bs, scale=240.0, detail=4.0, strength=0.12, dist=0.002, stretch_z=0.32)
            continue

        # 4. Shoes & leather
        if any(k in nm for k in shoe_kw):
            if not bs.inputs['Roughness'].is_linked:
                bs.inputs['Roughness'].default_value = 0.48
            bs.inputs['Specular IOR Level'].default_value = 0.36
            continue

        # 5. Soft woven cloth PBR with sheen + micro-weave bump
        if any(k in nm for k in cloth_kw):
            if not bs.inputs['Roughness'].is_linked:
                bs.inputs['Roughness'].default_value = 0.84
            bs.inputs['Specular IOR Level'].default_value = 0.18
            if 'Sheen Weight' in bs.inputs:
                bs.inputs['Sheen Weight'].default_value = 0.26
                bs.inputs['Sheen Roughness'].default_value = 0.52
            _add_micro_bump(nt, bs, scale=320.0, detail=4.0, strength=0.10, dist=0.0012)
            continue

def enable_cinematic_bloom():
    """Disabled in Blender headless (avoids GPU/Vulkan compositor segfault on GitHub runners); Bloom+Halation applied in finish19.sh."""
    bpy.context.scene.render.use_compositing = False

_FOG_OBJ = None
_FOG_MAT = None

def setup_volumetric_fog(C):
    """Creates a bounded background volumetric mist box over the distant sawah/hills (fast, zero foreground haze)."""
    global _FOG_OBJ, _FOG_MAT
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=C(10.0, 5.5, 42.0))
    fog = bpy.context.active_object
    fog.name = 'S2_VOL_FOG'
    fog.scale = (56.0, 32.0, 12.0)
    m = bpy.data.materials.new('s2_vol_fog')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    pv = nt.nodes.new('ShaderNodeVolumePrincipled')
    pv.inputs['Color'].default_value = (1.0, 0.94, 0.84, 1.0)
    pv.inputs['Density'].default_value = 0.0042
    pv.inputs['Anisotropy'].default_value = 0.65
    nt.links.new(pv.outputs['Volume'], out.inputs['Volume'])
    fog.data.materials.append(m)
    _FOG_OBJ = fog
    _FOG_MAT = m
    return fog

def set_volumetric_fog(mode='pagi'):
    if not _FOG_MAT:
        return
    pv = next((n for n in _FOG_MAT.node_tree.nodes if n.type == 'VOLUME_PRINCIPLED'), None)
    if not pv:
        return
    if mode == 'pagi':
        pv.inputs['Color'].default_value = (0.98, 0.95, 0.88, 1.0)
        pv.inputs['Density'].default_value = 0.0040
    elif mode == 'golden':
        pv.inputs['Color'].default_value = (1.0, 0.80, 0.54, 1.0)
        pv.inputs['Density'].default_value = 0.0052
    else:
        pv.inputs['Color'].default_value = (0.35, 0.48, 0.72, 1.0)
        pv.inputs['Density'].default_value = 0.0025

def upgrade_render_settings():
    sc = bpy.context.scene
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    if hasattr(sc.cycles, 'denoising_input_passes'):
        sc.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    if hasattr(sc.cycles, 'denoising_prefilter'):
        sc.cycles.denoising_prefilter = 'ACCURATE'
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 4
    sc.cycles.volume_bounces = 0
    sc.cycles.volume_step_rate = 2.0
    sc.cycles.sample_clamp_indirect = 8.0
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Punchy'
    sc.view_settings.exposure = 0.22
    enable_cinematic_bloom()

def apply_pro_lighting(mode, SUN, RIM, set_world, FILLK):
    set_volumetric_fog(mode)
    if mode == 'pagi':
        SUN.data.energy = 3.95
        SUN.data.color = (1.0, 0.92, 0.79)
        RIM.data.energy = 1.55
        RIM.data.color = (0.82, 0.91, 1.0)
        FILLK[0] = 1.0
    elif mode == 'golden':
        SUN.data.energy = 3.75
        SUN.data.color = (1.0, 0.80, 0.52)
        RIM.data.energy = 1.75
        RIM.data.color = (1.0, 0.86, 0.62)
        FILLK[0] = 0.96
    elif mode == 'malam':
        SUN.data.energy = 0.95
        SUN.data.color = (0.66, 0.78, 1.0)
        RIM.data.energy = 0.75
        RIM.data.color = (0.72, 0.84, 1.0)
        set_world((0.055, 0.085, 0.165), 1.0, 0.0)
        FILLK[0] = 0.55

def apply_fluid_acting(t, ACTIVE, R, LINES, SEED, HOODED, env_smooth, rotw, D):
    """Disabled: zero audio-envelope coupling to spine/clavicle so torso never vibrates while speaking."""
    return
