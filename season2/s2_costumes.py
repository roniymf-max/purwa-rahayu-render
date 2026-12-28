# s2_costumes.py — Non-destructive Season 2 Costume Preset System for Desa Purwa Rahayu
# Presets: 'harian' (classic), 'rapi' (Pengajian / Jumat / Acara Desa), 'malam' (Ronda / Santai Malam)
# Works safely on BOTH textured (TEX) and flat-color (RGB) clothing materials without touching skin/eyes/hair.
import bpy

# Per-character costume recipes:
#   TEX materials: {'hue': 0..1 (0.5=unchanged), 'sat': float, 'val': float, 'tint': (r,g,b), 'tint_k': 0..1}
#   RGB materials: {'rgb': (r, g, b)}
COSTUMES = {
    'rapi': {
        'agus':   {'agus_jacket': {'hue': 0.36, 'sat': 0.85, 'val': 1.05, 'tint': (0.18, 0.44, 0.34), 'tint_k': 0.55}},
        'darto':  {'darto_batik': {'hue': 0.62, 'sat': 0.95, 'val': 0.92, 'tint': (0.14, 0.24, 0.42), 'tint_k': 0.48},
                   'peci':        {'rgb': (0.04, 0.04, 0.05)}},
        'ujang':  {'ujang_jacket':{'hue': 0.02, 'sat': 0.90, 'val': 0.88, 'tint': (0.52, 0.14, 0.18), 'tint_k': 0.60}},
        'rafi':   {'rafi_tee':    {'hue': 0.55, 'sat': 0.95, 'val': 1.04, 'tint': (0.20, 0.54, 0.66), 'tint_k': 0.52}},
        'siti':   {'hijab':       {'rgb': (0.24, 0.46, 0.34)},
                   'siti_blouse': {'hue': 0.46, 'sat': 0.85, 'val': 1.02, 'tint': (0.86, 0.74, 0.52), 'tint_k': 0.45},
                   'skirt':       {'rgb': (0.20, 0.28, 0.22)}},
        'laila':  {'hijab':       {'rgb': (0.94, 0.66, 0.72)},
                   'laila7_tunic':{'hue': 0.52, 'sat': 0.85, 'val': 1.08, 'tint': (0.96, 0.92, 0.82), 'tint_k': 0.45},
                   'skirt':       {'rgb': (0.18, 0.26, 0.46)}},
        'harun':  {'harun_jacket':{'hue': 0.48, 'sat': 0.55, 'val': 1.18, 'tint': (0.82, 0.78, 0.68), 'tint_k': 0.48},
                   'sarung':      {'hue': 0.38, 'sat': 1.05, 'val': 0.96, 'tint': (0.12, 0.42, 0.26), 'tint_k': 0.42}},
        'rahmat': {'rahmat_shirt':{'hue': 0.50, 'sat': 0.30, 'val': 1.10, 'tint': (0.95, 0.94, 0.88), 'tint_k': 0.45},
                   'peci':        {'rgb': (0.03, 0.03, 0.04)}},
    },
    'malam': {
        'agus':   {'agus_jacket': {'hue': 0.58, 'sat': 0.95, 'val': 0.82, 'tint': (0.14, 0.22, 0.42), 'tint_k': 0.58}},
        'darto':  {'darto_batik': {'hue': 0.46, 'sat': 1.08, 'val': 0.95, 'tint': (0.48, 0.26, 0.14), 'tint_k': 0.35}},
        'ujang':  {'ujang_jacket':{'hue': 0.42, 'sat': 0.85, 'val': 0.80, 'tint': (0.12, 0.34, 0.22), 'tint_k': 0.55}},
        'rafi':   {'rafi_tee':    {'hue': 0.12, 'sat': 1.00, 'val': 0.96, 'tint': (0.76, 0.54, 0.16), 'tint_k': 0.52}},
        'siti':   {'hijab':       {'rgb': (0.76, 0.48, 0.54)},
                   'siti_blouse': {'hue': 0.85, 'sat': 0.85, 'val': 0.88, 'tint': (0.44, 0.22, 0.34), 'tint_k': 0.48},
                   'skirt':       {'rgb': (0.18, 0.18, 0.22)}},
        'laila':  {'hijab':       {'rgb': (0.58, 0.82, 0.78)},
                   'laila7_tunic':{'hue': 0.16, 'sat': 0.90, 'val': 1.04, 'tint': (0.92, 0.84, 0.52), 'tint_k': 0.45},
                   'skirt':       {'rgb': (0.24, 0.28, 0.38)}},
        'harun':  {'harun_jacket':{'hue': 0.50, 'sat': 0.80, 'val': 0.82, 'tint': (0.28, 0.22, 0.18), 'tint_k': 0.45},
                   'sarung':      {'hue': 0.96, 'sat': 1.05, 'val': 0.88, 'tint': (0.44, 0.14, 0.16), 'tint_k': 0.45}},
        'rahmat': {'rahmat_shirt':{'hue': 0.56, 'sat': 0.65, 'val': 0.95, 'tint': (0.64, 0.74, 0.84), 'tint_k': 0.48}},
    },
}

def _ensure_unique_mat(obj, slot_idx, tag):
    m = obj.material_slots[slot_idx].material
    if not m:
        return None
    if tag not in m.name:
        mc = m.copy()
        mc.name = f'{m.name}_{tag}'
        obj.material_slots[slot_idx].material = mc
        return mc
    return m

def _apply_recipe(m, rec):
    if not m or not m.use_nodes or not m.node_tree:
        return
    nt = m.node_tree
    bs = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not bs:
        return
    bc = bs.inputs['Base Color']
    if 'rgb' in rec and not bc.is_linked:
        bc.default_value = (*rec['rgb'], 1.0)
        return
    if bc.is_linked:
        src = bc.links[0].from_socket
        hsv = nt.nodes.new('ShaderNodeHueSaturation')
        hsv.inputs['Hue'].default_value = rec.get('hue', 0.5)
        hsv.inputs['Saturation'].default_value = rec.get('sat', 1.0)
        hsv.inputs['Value'].default_value = rec.get('val', 1.0)
        nt.links.new(src, hsv.inputs['Color'])
        out_sock = hsv.outputs['Color']
        if 'tint' in rec and rec.get('tint_k', 0) > 0:
            mx = nt.nodes.new('ShaderNodeMix')
            mx.data_type = 'RGBA'
            mx.blend_type = 'COLOR'
            mx.inputs['Factor'].default_value = rec['tint_k']
            mx.inputs['B'].default_value = (*rec['tint'], 1.0)
            nt.links.new(out_sock, mx.inputs['A'])
            out_sock = mx.outputs['Result']
        nt.links.new(out_sock, bc)
    elif 'tint' in rec:
        bc.default_value = (*rec['tint'], 1.0)

def apply_costume(COLS, char_name, preset='harian'):
    """Applies a Season 2 costume preset ('harian', 'rapi', 'malam') to one character."""
    if preset == 'harian' or preset not in COSTUMES:
        return
    rules = COSTUMES[preset].get(char_name)
    col = COLS.get(char_name)
    if not rules or not col:
        return
    done = set()
    for o in col.objects:
        if o.type != 'MESH':
            continue
        for idx, slot in enumerate(o.material_slots):
            if not slot.material:
                continue
            mn = slot.material.name.lower()
            for kw, rec in rules.items():
                if kw in mn:
                    m = _ensure_unique_mat(o, idx, f's2_{char_name}_{preset}')
                    if m and m.name not in done:
                        _apply_recipe(m, rec)
                        done.add(m.name)
                    break

def apply_all_costumes(COLS, preset='rapi', overrides=None):
    """Applies a Season 2 costume preset to all loaded characters (with optional per-char overrides)."""
    ov = overrides or {}
    for n in COLS:
        apply_costume(COLS, n, ov.get(n, preset))
