# s2_opening.py — Season 2 Cinematic 2.5-Second Drone Opening Shot
# Smoothly sweeps from above Desa Purwa Rahayu down into the village gang (clear of all poles & roofs).

def opening_cam_s2(t, t0, dur, end_pos, end_look, camv, lv, W, ss, lerp, focus_pt=None):
    """Cinematic Season 2 aerial drone swoop over Desa Purwa Rahayu into Scene A."""
    k = ss(t0, t0 + dur, t)
    # High aerial start cleanly between tiang0 (x=5.1) and tiang1 (x=12.4), gliding down to Scene A
    start_pos = W(7.8, 5.8, 7.4)
    start_look = W(6.2, 1.35, 14.8)
    pos = lv(start_pos, end_pos, k)
    look = lv(start_look, end_look, k)
    fov = lerp(52.0, 38.0, k)
    fstop = lerp(8.0, 4.0, k)
    camv(pos, look, fov, fstop, focus_pt or look)
