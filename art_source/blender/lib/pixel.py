"""Pixel-Stufe: Render + Linienpass -> harte Kanten, begrenzte Palette, dunkle Kontur."""
import json
import os

import bpy
import numpy as np

OUTLINE = np.array([14, 11, 18], np.float32) / 255.0


def load(path):
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(h, w, 4)[::-1].copy()


def save(path, a):
    h, w = a.shape[:2]
    img = bpy.data.images.new('out', w, h, alpha=True)
    img.pixels.foreach_set(a[::-1].astype(np.float32).ravel())
    img.filepath_raw = path
    img.file_format = 'PNG'
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save()
    bpy.data.images.remove(img)


def _shift(a, dy, dx):
    out = np.zeros_like(a)
    h, w = a.shape[:2]
    out[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = a[max(-dy, 0):h + min(-dy, 0), max(-dx, 0):w + min(-dx, 0)]
    return out


SIDES = ((0, 1), (0, -1), (1, 0), (-1, 0))


def _blur(a, r):
    k = np.exp(-0.5 * (np.arange(-3, 4) / r) ** 2)
    k /= k.sum()
    for ax in (0, 1):
        a = sum(w * np.roll(a, i, ax) for w, i in zip(k, range(-3, 4)))
    return a


EYE = np.array([[190, 255, 205], [70, 240, 135], [22, 120, 62]], np.float32) / 255.0  # Kern, Iris, Rand


def eyes_glow(rgb, mask, part, depth, eyes, through, skin, iris=EYE):
    """Leuchtende Augen: scheinen durch Teile aus `through` (Haar), werden von allem anderen verdeckt.
    eyes: (x, y, Tiefe, Zuwendung 0..1) in Kunstpixeln."""
    h, w = mask.shape
    ys, xs = np.mgrid[0:h, 0:w]
    order = sorted(e[0] for e in eyes)
    space = order[-1] - order[0]
    for ex, ey, ez, turn in eyes:
        if turn < 0.12:
            continue
        x, y = int(np.floor(ex)), int(np.floor(ey))
        free = mask & (np.isin(part, through) | ((part == skin) & (depth > ez - 0.045)))
        dist = np.hypot((xs - x - 0.5) / 1.35, ys - y)
        halo = (np.clip(1 - dist / 3.6, 0, 1) ** 1.5 * 0.42 * free)[..., None]
        rgb = rgb * (1 - halo * 0.5) + iris[1] * halo * 0.55
        # aussen hoeher als innen (grimmig); das der Nase nahe Ende bleibt frei, damit zwei Augen lesbar bleiben
        out = -1 if ex <= order[0] + 0.01 else 1
        shape = {(0, 0): 0, (0, 1): 1, (out, 0): 1, (out, 1): 2}
        if space >= 4.5 and out < 0 or space >= 6.5:
            shape = {(0, 0): 0, (out, 0): 0, (0, 1): 1, (out, 1): 1, (2 * out, 0): 1, (2 * out, -1): 2}
        for (dx, dy), tone in shape.items():
            px, py = x + dx, y + dy
            if 0 <= px < w and 0 <= py < h and free[py, px]:
                rgb[py, px] = iris[tone]
    return np.clip(rgb, 0, 1)


def spots_glow(rgb, mask, part, depth, spots, tones, skin):
    """Kleine Augen, nur auf der Haut (Teil `skin`). spots: (x, y, Tiefe, Zuwendung, offen 0..1, gross); verdeckt, wenn etwas davor liegt."""
    h, w = mask.shape
    ys, xs = np.mgrid[0:h, 0:w]
    for sx, sy, sz, turn, lid, big in spots:
        x, y = int(np.floor(sx)), int(np.floor(sy))
        if turn < 0.25 or lid < 0.2 or not (0 <= x < w and 0 <= y < h):
            continue
        free = mask & np.isin(part, skin) & (np.abs(depth - sz) < 0.05)
        if not free[y, x]:
            continue
        halo = (np.clip(1 - np.hypot((xs - x) / 1.4, ys - y) / (3.4 if big else 2.4), 0, 1) ** 1.5 * 0.38 * lid * free)[..., None]
        rgb = rgb * (1 - halo * 0.4) + tones[1] * halo * 0.6
        if lid < 0.6:  # halb zu: schmaler Schlitz
            shape = {(0, 0): 1, (-1, 0): 2, (1, 0): 2}
        elif big:
            shape = {(0, 0): 3, (-1, 0): 0, (1, 0): 0, (0, -1): 0, (-1, -1): 1, (1, -1): 1, (-2, 0): 1, (2, 0): 1, (0, 1): 1, (-1, 1): 2, (1, 1): 2}
        else:
            shape = {(0, 0): 0, (-1, 0): 0, (1, 0): 1, (-2, 0): 2, (0, 1): 2, (0, -1): 2}
        for (dx, dy), tone in shape.items():
            px, py = x + dx, y + dy
            if 0 <= px < w and 0 <= py < h and free[py, px]:
                rgb[py, px] = tones[tone]
    return np.clip(rgb, 0, 1)


def finish(color, info, detail=0.0, soft_outline=0.0, form=0.0, step=0.0, calm=None, eyes=None, through=(), skin=-1, iris=EYE, spots=None, spot_tones=None, outline=OUTLINE, window=None):
    """color: RGBA (sRGB), info: R = Teil-Nummer, G = Tiefe, A = Deckung. Gibt RGB und Maske zurueck."""
    mask = color[..., 3] > 0.5
    if form:  # einzelne Punkte (Haarspitzen) neben der Figur weglassen
        near = sum(_shift(mask, y, x).astype(int) for y in range(-2, 3) for x in range(-2, 3))
        mask = mask & (near > 6)
    rgb = np.clip(color[..., :3], 0, 1)
    if detail:  # Kleinkontrast anheben (wirkt gemalt): Abweichung vom weichen Umfeld verstaerken
        m = mask[..., None].astype(np.float32)
        rgb = np.clip(rgb + detail * (rgb - _blur(rgb * m, 1.6) / np.maximum(_blur(m, 1.6), 1e-3)) * m, 0, 1)
    # Innenlinien: das hintere Teil bekommt an der Teilgrenze eine dunkle Linie
    part, depth = np.round(info[..., 0]), info[..., 1]
    line = np.zeros(mask.shape, bool)
    for dy, dx in SIDES:
        other = _shift(mask, dy, dx)
        line |= mask & other & (part != _shift(part, dy, dx)) & (depth > _shift(depth, dy, dx) + 0.012)
    if form or step:
        # Formlinien aus der Tiefe: Knicke nach innen (Falten, Muskelfurchen) dunkel, Grate hell; Stufen im selben Teil als Linie
        d = np.where(mask, depth, 0)
        bend, jump = np.zeros(mask.shape, np.float32), np.zeros(mask.shape, np.float32)
        for (ay, ax), (by, bx) in ((SIDES[0], SIDES[1]), (SIDES[2], SIDES[3])):
            ok = mask & _shift(mask, ay, ax) & _shift(mask, by, bx)
            a, b = d - _shift(d, ay, ax), d - _shift(d, by, bx)
            bend = np.where(ok & (abs(a + b) > abs(bend)), a + b, bend)
            jump = np.where(ok, np.maximum(jump, np.maximum(a, b)), jump)
        valley = np.clip((bend - 0.0015) / 0.010, 0, 1) * form
        ridge = np.clip((-bend - 0.002) / 0.014, 0, 1) * form
        valley = np.maximum(valley, np.clip((jump - 0.020) / 0.03, 0, 1) * step)
        for number, factor in (calm or {}).items():  # z. B. Haar: Straehnen sollen ineinander uebergehen
            valley = np.where(part == number, valley * factor, valley)
        rgb = rgb * (1 - 0.55 * valley[..., None]) * (1 + 0.22 * ridge[..., None] * (valley[..., None] < 0.05))
        rgb = np.clip(rgb, 0, 1)
    lum = rgb.max(axis=2)
    rgb[line & (lum < 0.93)] *= 0.42
    if window:  # Loch in der Welt: Sternenfeld fest am Bild, der Koerper bewegt sich darueber
        hole = mask & np.isin(part, window[0])
        rgb[hole] = stars(mask.shape, window[1])[hole]
    if spots:
        rgb = spots_glow(rgb, mask, part, depth, spots, spot_tones, skin)
    if eyes:
        rgb = eyes_glow(rgb, mask, part, depth, eyes, through, skin, iris)
    # Aussenkontur 1 Kunstpixel
    outer = np.zeros(mask.shape, bool)
    for dy, dx in SIDES:
        outer |= _shift(mask, dy, dx)
    outer &= ~mask
    rgb[outer] = outline
    if soft_outline:  # Kontur nimmt die abgedunkelte Farbe des Nachbarn an
        m = mask[..., None].astype(np.float32)
        near = _blur(rgb * m, 0.8) / np.maximum(_blur(m, 0.8), 1e-3)
        rgb[outer] = outline * (1 - soft_outline) + near[outer] * 0.45 * soft_outline
    return rgb, mask | outer


def stars(shape, tones, seed=11):
    """Sternenfeld in Kunstpixeln. tones: Stern, schwacher Stern, Hof, zwei Nebelstufen, Schwarz."""
    ys, xs = np.mgrid[0:shape[0], 0:shape[1]]
    n = 0.6 * _noise(xs / 11.0, ys / 9.0, 32, seed) + 0.4 * _noise(xs / 5.0 + 7, ys / 5.0, 64, seed + 1)
    out = tones[np.where(n > 0.66, 3, np.where(n > 0.54, 4, 5))].copy()
    rng = np.random.default_rng(seed)
    dice = rng.random(shape)
    big = dice < 0.006
    for dy, dx in SIDES:
        out[_shift(big, dy, dx)] = tones[2]
    out[dice > 0.975] = tones[1]
    out[big] = tones[0]
    return out


def make_palette(frames, count, seed=3, keep=None):
    """k-means ueber alle Bilder einer Figur (gewichtet, damit kleine Leuchtfarben erhalten bleiben)."""
    px = np.concatenate([rgb[m] for rgb, m in frames])
    q, n = np.unique((px * 63 + 0.5).astype(np.int32), axis=0, return_counts=True)
    pts, wgt = q / 63.0, n.astype(np.float64) ** 0.5
    rng = np.random.default_rng(seed)
    cen = pts[rng.choice(len(pts), min(count, len(pts)), replace=False, p=wgt / wgt.sum())]
    for _ in range(30):
        near = ((pts[:, None] - cen[None]) ** 2).sum(2).argmin(1)
        for i in range(len(cen)):
            hit = near == i
            if hit.any():
                cen[i] = np.average(pts[hit], axis=0, weights=wgt[hit])
    return cen if keep is None else np.concatenate([cen, keep])


def snap(rgb, mask, palette):
    out = np.zeros((*mask.shape, 4), np.float32)
    px = rgb[mask]
    out[mask, :3] = palette[((px[:, None] - palette[None]) ** 2).sum(2).argmin(1)]
    out[mask, 3] = 1.0
    return out


def _noise(x, y, period, seed):
    """Weiches Wertrauschen, in y nach `period` Feldern periodisch (Schleifen ohne Naht)."""
    grid = np.random.default_rng(seed).random((period, 64))
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - xi, y - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    g = lambda a, b: grid[b % period, a % 64]
    return (g(xi, yi) * (1 - fx) + g(xi + 1, yi) * fx) * (1 - fy) + (g(xi, yi + 1) * (1 - fx) + g(xi + 1, yi + 1) * fx) * fy


def haze(shape, puffs, phase, color, steps=5, most=0.78, floor=None):
    """Rauch als RGBA in Kunstpixeln: puffs = (x, y, Radius, Stauchung, Dichte); steigt mit `phase` (1 = Schleife zu) nach oben."""
    ys, xs = np.mgrid[0:shape[0], 0:shape[1]] + 0.5
    body = np.zeros(shape)
    for x, y, r, flat, power in puffs:
        body += power * np.exp(-(((xs - x) / r) ** 2 + ((ys - y) / (r * flat)) ** 2))
    body = 1 - np.exp(-1.1 * body)
    if floor is not None:
        body *= np.clip((floor - ys) / 3.0, 0, 1)
    bow = 3.0 * np.sin(ys / 7.0 + 2 * np.pi * phase)
    n = 0.62 * _noise((xs + bow) / 6.5, ys / 9.0 + phase * 4, 4, 1) + 0.38 * _noise((xs - bow) / 3.2, ys / 4.5 + phase * 8, 8, 2)
    a = np.clip(body * (0.10 + 2.0 * n) - 0.42, 0, 1) / 0.70
    a = np.minimum(np.ceil(a * steps - 0.35) / steps, 1.0) * most
    tone = np.clip((n - 0.40) * 3, 0, 1)[..., None]
    tone = np.round(tone * 2) / 2
    out = np.zeros((*shape, 4), np.float32)
    out[..., :3] = np.array(color[0]) * (1 - tone) + np.array(color[1]) * tone
    out[..., 3] = np.maximum(a, 0)
    out[out[..., 3] <= 0] = 0
    return out


def dissolve(mask, amount, phase, keep=()):
    """Figur loest sich in Fetzen auf: amount 0..1, von hinten nach vorn; keep = Punkte (x, y), die stehen bleiben (Augen)."""
    if amount <= 0:
        return mask
    ys, xs = np.mgrid[0:mask.shape[0], 0:mask.shape[1]] + 0.5
    n = 0.65 * _noise(xs / 9.0, ys / 5.0 + phase * 4, 4, 3) + 0.35 * _noise(xs / 4.0, ys / 2.5 + phase * 8, 8, 4)
    n = np.clip((n - 0.18) / 0.64, 0, 1)
    if mask.any():
        cols = np.nonzero(mask.any(0))[0]
        n = 0.7 * n + 0.3 * np.clip((xs - cols[0]) / max(np.ptp(cols), 1), 0, 1)
    out = mask & (n > amount)
    for x, y in keep:
        out |= mask & ((np.abs(xs - x) < 4) & (np.abs(ys - y) < 3))
    return out


def under(cell, back):
    """Rauch hinter die fertige Figur legen."""
    return cell if back is None else np.where(cell[..., 3:] > 0, cell, back)


def upscale(a, pixel):
    return a.repeat(pixel, 0).repeat(pixel, 1)


def palette_file(folder, figure):
    return os.path.join(folder, figure + '_palette.json')


def store_palette(path, pal):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(['#%02x%02x%02x' % tuple(int(round(c * 255)) for c in p) for p in sorted(pal.tolist(), key=sum)], f, indent=1)


def load_palette(path):
    with open(path, encoding='utf-8') as f:
        return np.array([[int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)] for h in json.load(f)])


def slices(rgb, mask, cut, seed):
    """Zerlegt die Figur in waagerechte Streifen: cut 0..1 versetzt sie zunehmend und laesst immer mehr davon weg."""
    rng = np.random.default_rng(seed)
    rgb_out, mask_out, y = rgb.copy(), np.zeros_like(mask), 0
    while y < mask.shape[0]:
        h = int(rng.integers(3, 9))
        thin = y + max(1, round(h * (1 - 0.75 * max(cut - 0.5, 0) * 2)))
        shift = int(rng.integers(-1, 2) * rng.integers(2, 5 + int(18 * cut)))
        if rng.random() > max(cut - 0.3, 0) * 0.8:
            rgb_out[y:thin] = np.roll(rgb[y:thin], shift, 1)
            mask_out[y:thin] = np.roll(mask[y:thin], shift, 1)
        y += h
    return rgb_out, mask_out


def tear(rgb, mask, amount, seed, color, x=None):
    """Reisst die Figur laengs auseinander: gezackte Naht, beide Haelften ruecken um `amount` Kunstpixel ab, Risskante leuchtet in `color`."""
    if amount <= 0 or not mask.any():
        return rgb, mask
    h, w = mask.shape
    cols = np.nonzero(mask.any(0))[0]
    mid = (cols[0] + cols[-1]) / 2 if x is None else x
    dice = np.random.default_rng(seed)
    at = np.cumsum(dice.integers(2, 14, h // 2))
    seam = mid + np.interp(np.arange(h), at, dice.normal(0, 2.2, len(at))) + 3 * np.sin(np.arange(h) / 17.0)
    left = (np.arange(w)[None] < seam[:, None])
    dist = np.abs(np.arange(w)[None] + 0.5 - seam[:, None])
    edge = np.where((dist < 1.6)[..., None], np.array(color), rgb)
    rgb_out, mask_out = np.zeros_like(rgb), np.zeros_like(mask)
    for part, side in ((left, -1), (~left, 1)):
        step = int(round(side * amount))
        m, c = _shift(mask & part, 0, step), _shift(edge, 0, step)
        rgb_out[m] = c[m]
        mask_out |= m
    return rgb_out, mask_out


def dust(color, info, parts, tones, phase, thin=0.0, most=0.92):
    """Teile aus Staub: aus der Figur herausnehmen und als weiche, waagerecht verwischte Schwaden zeichnen (RGBA wie `haze`).
    tones = Farben von dunkel nach hell; thin 0..1 = schon verweht. Gibt (color ohne Staub, Schwaden) zurueck."""
    on = (color[..., 3] > 0.5) & np.isin(np.round(info[..., 0]), parts)
    m = on.astype(np.float32)
    lum = np.clip(color[..., :3], 0, 1).mean(2) * m

    def smear(a, wide):
        k = np.hanning(2 * wide + 3)[1:-1]
        return sum(w * np.roll(a, i, 1) for w, i in zip(k / k.sum(), range(-wide, wide + 1)))
    cover = smear(m, 4)
    light = smear(lum, 4) / np.maximum(cover, 1e-3)
    if on.any():
        low, high = np.percentile(light[on], (4, 96))
        light = np.clip((light - low) / max(high - low, 1e-3), 0, 1)
    ys, xs = np.mgrid[0:m.shape[0], 0:m.shape[1]] + 0.5
    n = _noise(xs / 15.0 + phase * 16, ys / 2.6 + xs / 40.0, 16, 9)
    near = (_shift(on, 0, 2) | _shift(on, 0, -2) | on)
    a = np.clip(cover * 1.5 - 0.25 - 0.75 * n * (1 - cover) - thin * (0.35 + 0.9 * n), 0, 1) * near
    out = np.zeros((*m.shape, 4), np.float32)
    pick = np.clip(np.round((0.75 * light + 0.45 * (n - 0.4)) * (len(tones) - 1)), 0, len(tones) - 1).astype(int)
    out[..., :3] = np.array(tones, np.float32)[pick]
    out[..., 3] = np.ceil(a * 5 - 0.35) / 5 * most
    out[out[..., 3] <= 0] = 0
    color = color.copy()
    color[on, 3] = 0
    return color, out
