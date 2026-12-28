# s2_village.py — Season 2 Living Village Upgrade for Desa Purwa Rahayu
# Adds: Papan Pengumuman RT (dynamic easter egg), warm string lights & evening bokeh,
# terracotta bougainvillea flower pots, warm porch lamps, and enhanced village material micro-bump.
import bpy, math
from mathutils import Vector

_S2_EMIT_MATS = []
_S2_LIGHTS = []

def _s2_mat(name, col, rough=0.75, spec=0.35, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (*col, 1.0)
    bs.inputs['Roughness'].default_value = rough
    if 'Specular IOR Level' in bs.inputs:
        bs.inputs['Specular IOR Level'].default_value = spec
    if emit > 0 and 'Emission Color' in bs.inputs:
        bs.inputs['Emission Color'].default_value = (*col, 1.0)
        bs.inputs['Emission Strength'].default_value = emit
    return m

def _add_pot(name, x, z, C, ground_y, empty, cylo, blob, m_pot, m_soil, m_leaf, m_flower):
    gy = ground_y(x, z)
    root = empty(name, C(x, gy, z))
    cylo(name + '_p', 0.16, 0.28, (0, 0, 0.14), m_pot, root, verts=16, bev=0.01)
    cylo(name + '_r', 0.18, 0.04, (0, 0, 0.28), m_pot, root, verts=16)
    cylo(name + '_s', 0.15, 0.02, (0, 0, 0.275), m_soil, root, verts=14)
    # Lush rounded shrub + vibrant bougainvillea clusters
    for k, (dx, dy, dz, r) in enumerate([
        (0.0, 0.0, 0.42, 0.18), (-0.10, 0.06, 0.48, 0.14), (0.11, -0.05, 0.46, 0.15), (0.02, 0.08, 0.56, 0.13)
    ]):
        blob(f'{name}_l{k}', r, m_leaf, (1.1, 1.0, 0.88), root, (dx, dy, dz), 10)
    for k, (dx, dy, dz) in enumerate([
        (-0.13, 0.08, 0.54), (0.12, 0.07, 0.52), (0.0, -0.09, 0.60), (0.06, 0.12, 0.45), (-0.06, -0.06, 0.58)
    ]):
        blob(f'{name}_f{k}', 0.055, m_flower, (1.2, 0.9, 0.8), root, (dx, dy, dz), 8)
    return root

def build_s2_village(C, ground_y, empty, cube, cylo, blob, plane, imgmat, TX, notice_file='papan_rt_s2.png'):
    """Builds Season 2 living-village props cleanly clear of all walking paths & cameras."""
    _S2_EMIT_MATS.clear()
    _S2_LIGHTS.clear()

    m_wood = _s2_mat('s2_wood', (0.34, 0.20, 0.10), 0.78, 0.25)
    m_roof = _s2_mat('s2_roof', (0.52, 0.22, 0.12), 0.72, 0.30)
    m_pot = _s2_mat('s2_terracotta', (0.62, 0.28, 0.15), 0.74, 0.28)
    m_soil = _s2_mat('s2_soil', (0.16, 0.11, 0.07), 0.95, 0.10)
    m_leaf = _s2_mat('s2_leaf', (0.14, 0.36, 0.10), 0.62, 0.22)
    m_magenta = _s2_mat('s2_boug_mag', (0.86, 0.12, 0.44), 0.55, 0.25)
    m_coral = _s2_mat('s2_boug_cor', (0.94, 0.36, 0.14), 0.55, 0.25)
    m_wire = _s2_mat('s2_wire', (0.04, 0.04, 0.04), 0.60, 0.20)
    m_bulb = _s2_mat('s2_string_bulb', (1.0, 0.84, 0.54), 0.20, 0.50, emit=22.0)
    _S2_EMIT_MATS.append((m_bulb, 22.0))

    # 1. Papan Pengumuman RT (between Pos Ronda and Warung Bu Siti, facing south toward gang)
    px, pz = 5.42, 14.98
    pgy = ground_y(px, pz)
    PAPAN_RT = empty('PAPAN_RT', C(px, pgy, pz))
    for sx in (-0.42, 0.42):
        cylo('prt_post', 0.04, 1.95, (sx, 0, 0.975), m_wood, PAPAN_RT, verts=10)
    cube('prt_frame', (0.92, 0.045, 0.70), (0, 0, 1.38), m_wood, PAPAN_RT, bev=0.006)
    cube('prt_roof', (1.12, 0.36, 0.035), (0, 0.02, 1.92), m_roof, PAPAN_RT, bev=0.005, rot=(0.24, 0, 0))
    import os
    npath = os.path.join(TX, notice_file)
    if os.path.exists(npath):
        pm = imgmat('papan_rt_face', npath, 0.45)
        plane('prt_face', 0.84, 0.62, (0, 0.025, 1.38), pm, PAPAN_RT)

    # 2. Terracotta Bougainvillea Flower Pots (vibrant village life at safe corners)
    pot_spots = [
        ('S2_POT_POSW', 2.28, 14.72, m_magenta),
        ('S2_POT_PAPAN', 5.42, 14.65, m_coral),
        ('S2_POT_WARW', 6.18, 14.48, m_magenta),
        ('S2_POT_WARE', 10.65, 14.52, m_coral),
        ('S2_POT_AMIN', 14.15, 14.65, m_magenta),
    ]
    for nm, x, z, mf in pot_spots:
        _add_pot(nm, x, z, C, ground_y, empty, cylo, blob, m_pot, m_soil, m_leaf, mf)

    # 3. Warm Festive String Lights along Warung Bu Siti & Pos Ronda eaves (gorgeous evening bokeh!)
    STRING_ROOT = empty('S2_STRING_LIGHTS', (0, 0, 0))
    spans = [
        (2.70, 4.70, 14.46, 2.24, 6),   # Pos Ronda front eave
        (6.40, 10.30, 14.42, 2.48, 8),  # Warung Bu Siti front eave
    ]
    for x0, x1, z, y_top, nb in spans:
        gy = ground_y((x0 + x1) * 0.5, z)
        for k in range(nb):
            u = k / max(nb - 1, 1)
            bx = x0 + (x1 - x0) * u
            sag = 0.14 * 4.0 * u * (1.0 - u)
            by = gy + y_top - sag
            blob(f's2_sb_{int(x0)}_{k}', 0.028, m_bulb, (1.0, 1.0, 1.25), STRING_ROOT, C(bx, by, z), 10)
            cylo(f's2_sc_{int(x0)}_{k}', 0.004, 0.04, C(bx, by + 0.03, z), m_wire, STRING_ROOT, verts=6)
        # Soft warm fill light for this span (invisible to camera!)
        ld = bpy.data.lights.new(f's2_strl_{int(x0)}', 'AREA')
        ld.shape = 'RECTANGLE'; ld.size = (x1 - x0) * 0.85; ld.size_y = 0.35
        ld.color = (1.0, 0.78, 0.45); ld.energy = 0.0
        lo = bpy.data.objects.new(f'S2_STRL_{int(x0)}', ld)
        bpy.context.scene.collection.objects.link(lo)
        lo.location = C((x0 + x1) * 0.5, gy + y_top - 0.18, z - 0.05)
        lo.rotation_euler = (0.25, 0, 0)
        lo.visible_camera = False; lo.visible_glossy = False
        _S2_LIGHTS.append((lo, 55.0))

    return {'PAPAN_RT': PAPAN_RT, 'STRING_ROOT': STRING_ROOT}

def set_s2_night(is_night=True):
    """Automatically lights up Season 2 string lights & warm bokeh emitters at dusk/night."""
    for mat, base_e in _S2_EMIT_MATS:
        bs = mat.node_tree.nodes.get('Principled BSDF')
        if bs and 'Emission Strength' in bs.inputs:
            bs.inputs['Emission Strength'].default_value = base_e if is_night else 0.4
    for lo, base_e in _S2_LIGHTS:
        lo.data.energy = base_e if is_night else 0.0

def upgrade_village_s2():
    """Enhances village roof tiles, cobble road, and plaster with crisp micro-bump (zero darkening!)."""
    for m in bpy.data.materials:
        if not m or not m.use_nodes or not m.node_tree:
            continue
        nm = m.name.lower()
        nt = m.node_tree
        bs = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not bs or bs.inputs['Normal'].is_linked:
            continue
        if any(k in nm for k in ('rooftile', 'cobble', 'plaster', 'gedek', 'wood')):
            tc = nt.nodes.new('ShaderNodeTexCoord')
            nz = nt.nodes.new('ShaderNodeTexNoise')
            nz.inputs['Scale'].default_value = 35.0 if 'cobble' in nm else 65.0
            nz.inputs['Detail'].default_value = 5.0
            nz.inputs['Roughness'].default_value = 0.62
            bp = nt.nodes.new('ShaderNodeBump')
            bp.inputs['Strength'].default_value = 0.14 if 'cobble' in nm else 0.09
            bp.inputs['Distance'].default_value = 0.008
            nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
            nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
            nt.links.new(bp.outputs['Normal'], bs.inputs['Normal'])
