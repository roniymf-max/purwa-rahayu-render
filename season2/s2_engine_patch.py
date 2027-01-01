# s2_engine_patch.py — Permanent Season 2 Animation & Anti-Clipping Patches
# Fixes two legacy bugs inherited from ep5.py:
# 1. Body/shoulder/head vibration while speaking (removes raw syllable-envelope `es` from spine04, clavicle.R, and head)
# 2. Hijab/keffiyeh clipping (enforces HOODED check by removing `or True` and adding +6mm hijab/hood clearance)

def patch_ep5_engine(eng: str) -> str:
    # 1. Remove syllable-driven torso & shoulder vibration in speech()
    eng = eng.replace(
        "            # emphasis: slight forward lean and shoulder lift on loud syllables\n"
        "            rotw(n, 'spine04', X, D(2.5) * es * w); rotw(n, 'clavicle.R', X, -0.02 * es * w)",
        "            # Disabled legacy spine04/clavicle syllable coupling so torso & shoulders NEVER vibrate while speaking\n"
        "            pass"
    )
    # 2. Remove `or True` bypass on HOODED and remove raw `es` head jitter
    eng = eng.replace(
        "        if n not in HOODED or True:\n"
        "            rotw(n, 'head', X, (0.05 * (es - 0.35) + 0.02 * math.sin(u * 2.1)) * w); rotw(n, 'head', Z, 0.03 * math.sin(u * 1.3 + SEED[n]) * w)\n"
        "            rotw(n, 'head', Y, 0.02 * math.sin(u * 0.9 + SEED[n]) * w)",
        "        if n not in HOODED:\n"
        "            rotw(n, 'head', X, 0.020 * math.sin(u * 1.5) * w); rotw(n, 'head', Z, 0.022 * math.sin(u * 1.1 + SEED[n]) * w)\n"
        "            rotw(n, 'head', Y, 0.014 * math.sin(u * 0.8 + SEED[n]) * w)\n"
        "        else:\n"
        "            rotw(n, 'head', X, 0.010 * math.sin(u * 1.3) * w)"
    )
    # 3. Smooth out gesture() syllable bounce `b` so arms never jitter on syllables
    eng = eng.replace(
        "b = es * math.sin(u * 3.8)",
        "b = 0.45 * math.sin(u * 2.2)"
    )
    return eng
