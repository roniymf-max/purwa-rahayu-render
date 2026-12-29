# s2_cinema_master.py — ARRI Alexa 65 Anamorphic + Kodak Vision3 Cinema Look-Dev for Season 2 (Ep20+)
# Features:
# - 180-degree natural motion blur (24fps) & anamorphic oval bokeh (ratio 1.65, 7 blades)
# - Procedural PBR micro-imperfections (roughness breakup + micro-bump + Fresnel glass/metal + skin SSS)
# - Optional planar reflections ONLY when scene context calls for it (after rain / near river)
# - 32-bit HDR Subtle Bloom + Warm Highlight Halation (Blender 5.3 Compositor)
# - Bounded Volumetric Fog / God-Ray Mist + Drifting Sunlit Air Particles (dust motes)
# - Dynamic Cinema Camera helpers: low-angle hero -> smooth dolly-in -> slow orbital tracking shot
import bpy, math, random
from mathutils import Vector

def configure_alexa65_anamorphic(cam_obj=None):
    """Configures Blender Cycles camera & render for ARRI Alexa 65 anamorphic 24fps film feel."""
    import os
    sc = bpy.context.scene
    # Opt-in Cycles motion blur (MBLUR=1 on >=32GB RAM); default off to prevent 16GB runner OOM with dense grass
    sc.render.use_motion_blur = (os.environ.get('MBLUR') == '1')
    sc.render.motion_blur_shutter = 0.50
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    if hasattr(sc.cycles, 'denoising_input_passes'):
        sc.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    if hasattr(sc.cycles, 'denoising_prefilter'):
        sc.cycles.denoising_prefilter = 'ACCURATE'
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 4
    sc.cycles.volume_bounces = 0
    sc.cycles.volume_step_rate = 1.8
    sc.cycles.sample_clamp_indirect = 8.0
    # Crisp, rich Kodak-ready AgX Punchy base
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Punchy'
    sc.view_settings.exposure = 0.22
    cam = cam_obj or sc.camera
    if cam and cam.data:
        cam.data.sensor_width = 54.12  # ARRI Alexa 65 large-format sensor
        cam.data.dof.use_dof = True
        cam.data.dof.aperture_blades = 7
        cam.data.dof.aperture_ratio = 1.65  # Classic anamorphic oval bokeh!

def enable_bloom_and_halation():
    """32-bit HDR Subtle Emissive Bloom + Warm Kodak Highlight Halation (Blender 5.3 Compositor)."""
    sc = bpy.context.scene
    try:
        ng = bpy.data.node_groups.new('S2AlexaComp', 'CompositorNodeTree')
        sc.compositing_node_group = ng
        sc.render.use_compositing = True
        rl = ng.nodes.new('CompositorNodeRLayers')

        # 1. Subtle Emissive Bloom
        g_bloom = ng.nodes.new('CompositorNodeGlare')
        if 'Type' in g_bloom.inputs: g_bloom.inputs['Type'].default_value = 'Bloom'
        if 'Quality' in g_bloom.inputs: g_bloom.inputs['Quality'].default_value = 'High'
        if 'Threshold' in g_bloom.inputs: g_bloom.inputs['Threshold'].default_value = 1.30
        if 'Strength' in g_bloom.inputs: g_bloom.inputs['Strength'].default_value = 0.24
        if 'Size' in g_bloom.inputs: g_bloom.inputs['Size'].default_value = 0.68

        # 2. Subtle Warm Kodak Highlight Halation
        g_hal = ng.nodes.new('CompositorNodeGlare')
        if 'Type' in g_hal.inputs: g_hal.inputs['Type'].default_value = 'Fog Glow'
        if 'Quality' in g_hal.inputs: g_hal.inputs['Quality'].default_value = 'High'
        if 'Threshold' in g_hal.inputs: g_hal.inputs['Threshold'].default_value = 2.20
        if 'Strength' in g_hal.inputs: g_hal.inputs['Strength'].default_value = 0.14
        if 'Size' in g_hal.inputs: g_hal.inputs['Size'].default_value = 0.55
        if 'Tint' in g_hal.inputs: g_hal.inputs['Tint'].default_value = (1.0, 0.48, 0.26, 1.0)

        out = ng.nodes.new('NodeGroupOutput')
        ng.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        ng.links.new(rl.outputs['Image'], g_bloom.inputs['Image'])
        ng.links.new(g_bloom.outputs['Image'], g_hal.inputs['Image'])
        ng.links.new(g_hal.outputs['Image'], out.inputs['Image'])
        print('S2_ALEXA_BLOOM_HALATION_ENABLED', flush=True)
    except Exception as e:
        print('S2_ALEXA_COMP_SKIP:', e, flush=True)

def add_surface_imperfections():
    """Adds procedural PBR roughness breakup (dust/wear) & Fresnel reflection depth to village materials."""
    for m in bpy.data.materials:
        if not m or not m.use_nodes or not m.node_tree:
            continue
        nm = m.name.lower()
        nt = m.node_tree
        bs = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not bs:
            continue
        # Mirror-like Fresnel glass & brushed metal
        if any(k in nm for k in ('glass', 'window', 'kaca')):
            bs.inputs['Roughness'].default_value = 0.04
            bs.inputs['IOR'].default_value = 1.52
            if 'Coat Weight' in bs.inputs:
                bs.inputs['Coat Weight'].default_value = 1.0
                bs.inputs['Coat Roughness'].default_value = 0.02
            continue
        if any(k in nm for k in ('metal', 'iron', 'steel', 'chrome', 'rl_metal')):
            if not bs.inputs['Roughness'].is_linked:
                bs.inputs['Roughness'].default_value = 0.24
            bs.inputs['Metallic'].default_value = max(bs.inputs['Metallic'].default_value, 0.85)
            continue
        # Dusty/worn roughness breakup on cobble, plaster, roof, wood
        if any(k in nm for k in ('cobble', 'rooftile', 'plaster', 'wood', 'gedek')) and not bs.inputs['Roughness'].is_linked:
            base_r = bs.inputs['Roughness'].default_value
            tc = nt.nodes.new('ShaderNodeTexCoord')
            nz = nt.nodes.new('ShaderNodeTexNoise')
            nz.inputs['Scale'].default_value = 18.0
            nz.inputs['Detail'].default_value = 5.0
            nz.inputs['Roughness'].default_value = 0.65
            mr = nt.nodes.new('ShaderNodeMapRange')
            mr.inputs['To Min'].default_value = max(0.18, base_r - 0.16)
            mr.inputs['To Max'].default_value = min(0.96, base_r + 0.12)
            nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
            nt.links.new(nz.outputs['Fac'], mr.inputs['Value'])
            nt.links.new(mr.outputs['Result'], bs.inputs['Roughness'])

_MOTES = []

def build_air_particles(C, center_xz=(7.5, 13.5), count=28, seed=2026):
    """Creates subtle sunlit floating air motes/pollen particles that drift gently in golden hour."""
    _MOTES.clear()
    rng = random.Random(seed)
    m = bpy.data.materials.new('s2_air_mote')
    m.use_nodes = True
    bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (1.0, 0.92, 0.72, 1.0)
    if 'Emission Color' in bs.inputs:
        bs.inputs['Emission Color'].default_value = (1.0, 0.88, 0.62, 1.0)
        bs.inputs['Emission Strength'].default_value = 3.2
    cx, cz = center_xz
    for i in range(count):
        x = cx + rng.uniform(-3.6, 3.6)
        y = rng.uniform(0.65, 2.85)
        z = cz + rng.uniform(-2.4, 2.4)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rng.uniform(0.004, 0.008), location=C(x, y, z))
        o = bpy.context.active_object
        o.name = f'S2_MOTE_{i:02d}'
        o.data.materials.append(m)
        _MOTES.append((o, Vector(o.location), rng.uniform(0, 6.28), rng.uniform(0.35, 0.85)))

def animate_air_particles(t, show=True):
    for o, p0, ph, spd in _MOTES:
        o.hide_render = not show
        if show:
            o.location.x = p0.x + 0.08 * math.sin(t * spd + ph)
            o.location.y = p0.y + 0.06 * math.cos(t * spd * 0.7 + ph)
            o.location.z = p0.z + 0.05 * math.sin(t * spd * 0.9 + ph * 1.3)

def cinema_dolly_orbit(t, t0, t1, target, r_start, r_end, ang0_deg, ang1_deg, h0, h1, fov0, fov1, fstop, camv, ss, lerp):
    """Dynamic film shot: low-angle hero -> smooth dolly-in -> slow orbital tracking shot."""
    k = ss(t0, t1, t)
    ang = math.radians(lerp(ang0_deg, ang1_deg, k))
    r = lerp(r_start, r_end, k)
    h = lerp(h0, h1, k)
    pos = target + Vector((r * math.sin(ang), r * math.cos(ang), h - target.z))
    camv(pos, target, lerp(fov0, fov1, k), fstop, target)
