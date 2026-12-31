"""Malstufe: Render + Teilepass -> gemaltes Bild. Pinselflaechen (Kuwahara mit 8 Sektoren), Striche laengs der Formen, gedeckte Farben, dunkle Kontur."""
import math
import os

import bpy
import numpy as np

INK = np.array([0.052, 0.040, 0.036], np.float32)  # warmes Fast-Schwarz (Umbra)
LUMA = np.array([0.30, 0.59, 0.11], np.float32)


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
    img.pixels.foreach_set(np.clip(a, 0, 1)[::-1].astype(np.float32).ravel())
    img.filepath_raw = path
    img.file_format = 'PNG'
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save()
    bpy.data.images.remove(img)


def _gauss(shape, s):
    y = np.fft.fftfreq(shape[0])[:, None]
    x = np.fft.rfftfreq(shape[1])[None]
    return np.exp(-2 * (math.pi * s) ** 2 * (x * x + y * y))


def blur(a, s):
    if a.ndim == 3:
        return np.stack([blur(a[..., i], s) for i in range(a.shape[2])], -1)
    return np.fft.irfft2(np.fft.rfft2(a) * _gauss(a.shape, s), a.shape).astype(np.float32)


def kuwahara(rgb, alpha, r, sharp=8.0):
    """Jeder Punkt nimmt die Farbe des ruhigsten von 8 Sektoren um ihn: Flaechen wie mit dem Pinsel gesetzt, Kanten bleiben stehen."""
    h, w = alpha.shape
    y = np.fft.fftfreq(h, 1 / h)[:, None]
    x = np.fft.fftfreq(w, 1 / w)[None]
    disc = np.exp(-(x * x + y * y) / (2 * (r / 2) ** 2)) * (x * x + y * y <= r * r)
    ang = np.arctan2(y, x)
    data = [np.fft.rfft2(alpha)] + [np.fft.rfft2(rgb[..., i] * alpha) for i in range(3)] + [np.fft.rfft2((rgb ** 2).sum(2) * alpha)]
    out, total = np.zeros_like(rgb), np.zeros((h, w), np.float32)
    for i in range(8):
        d = np.abs((ang - i * math.pi / 4 + math.pi) % (2 * math.pi) - math.pi)
        k = disc * np.clip(1.35 - d / (math.pi / 8), 0, 1)
        k[0, 0] = 1.0
        fk = np.fft.rfft2(k / k.sum())
        a, *c, sq = [np.fft.irfft2(f * fk, (h, w)) for f in data]
        a = np.maximum(a, 1e-4)
        mean = np.stack(c, -1) / a[..., None]
        var = np.maximum(sq / a - (mean ** 2).sum(2), 0)
        q = np.minimum(a * 4, 1) / (1 + (255 * np.sqrt(var)) ** (sharp / 2))
        out += (mean * q[..., None]).astype(np.float32)
        total += q.astype(np.float32)
    return out / np.maximum(total, 1e-12)[..., None]


def strokes(rgb, alpha, length=22, seed=4):
    """Rauschen, laengs der Formen verwischt (-1..1): die Borstenspur im Farbauftrag."""
    h, w = alpha.shape
    g = blur((rgb @ LUMA) * alpha, 2.0)
    gy, gx = np.gradient(g)
    xx, yy, xy = blur(gx * gx, 7.0), blur(gy * gy, 7.0), blur(gx * gy, 7.0)
    a = 0.5 * np.arctan2(2 * xy, xx - yy) + math.pi / 2  # quer zum Verlauf
    tx, ty = np.cos(a), np.sin(a)
    noise = np.random.default_rng(seed).normal(size=(h, w)).astype(np.float32)
    noise = blur(noise, 1.1)
    out = noise.copy()
    base_y, base_x = np.mgrid[0:h, 0:w].astype(np.float32)
    for way in (1, -1):
        px, py = base_x.copy(), base_y.copy()
        dx, dy = tx * way, ty * way
        for _ in range(length // 2):
            px, py = px + dx, py + dy
            i, j = np.clip(py, 0, h - 1).astype(int), np.clip(px, 0, w - 1).astype(int)
            nx, ny = tx[i, j], ty[i, j]
            s = np.where(nx * dx + ny * dy < 0, -1, 1)
            dx, dy = nx * s, ny * s
            out += noise[i, j]
    firm = np.sqrt((xx - yy) ** 2 + 4 * xy ** 2) / (xx + yy + 2e-5)  # auf ebenen Flaechen ohne Richtung keine Wirbel
    return np.clip(out / (2.2 * out.std() + 1e-9), -1, 1) * (0.12 + 0.88 * np.clip(firm, 0, 1) ** 1.5)


def grade(rgb, mute=0.16, contrast=1.10, ink=INK):
    """Gedeckte Erdfarben: etwas entsaettigt, Schatten in Umbra, Lichter in warmes Weiss."""
    l = (rgb @ LUMA)[..., None]
    rgb = rgb + (l - rgb) * mute
    dark, light = np.array([0.085, 0.058, 0.045]), np.array([1.0, 0.94, 0.82])
    rgb = rgb + (dark - rgb) * 0.30 * np.clip(1 - l * 3.2, 0, 1)
    rgb = rgb * (1 + (light - 1) * np.clip(l * 1.2 - 0.3, 0, 1))
    return np.clip((rgb - 0.42) * contrast + 0.42, 0, 1).astype(np.float32)


def grow(alpha, r):
    """Maske um r Punkte erweitern, mit weicher Kante."""
    soft = blur(alpha, r * 0.75)
    return np.clip(soft * 5.0, 0, 1)


def finish(color, parts, brush=10.0, bristle=0.10, outline=4.0, lines=0.45, mute=0.16, contrast=1.10, ink=INK,
           fine=None, quiet=(), touch=3.0, rest=0.20, form=0.0, sharp=0.0, deep=None, glow=(), halo=0.0):
    """color = Render (doppelte Groesse), parts = Teilnummern; -> Bild in halber Groesse (rgb, alpha).
    fine = Teilnummern mit feinem Pinsel `touch` (Gesicht, Haende, Leuchten), quiet = Teile ohne harte Innenlinie (Haar, Stickerei), rest = Anteil Feinzeichnung,
    form = gemaltes Licht (Kopf hell, Fuesse dunkel, helle Kante), sharp = Nachschaerfen in Spielgroesse, deep = Farbe, in die Schatten auslaufen,
    glow = leuchtende Teile: ohne dunkle Kontur, mit Schein der Staerke halo."""
    pad = 32  # Rand gegen das Umlaufen der Fourier-Filter
    color = np.pad(color, ((pad, pad), (pad, pad), (0, 0)), 'edge' if outline == 0 else 'constant')
    parts = np.pad(parts, pad, 'edge')
    alpha = color[..., 3]
    rgb = np.where(alpha[..., None] > 1e-3, color[..., :3], 0)
    flat = kuwahara(rgb, alpha, brush)
    ids = np.round(parts)
    flat = (1 - rest) * flat + rest * rgb  # ein Rest Feinzeichnung fuer Gesicht und Metall
    if fine is not None:
        near = np.clip(blur(np.isin(ids, list(fine)).astype(np.float32), 2.5) * 1.6, 0, 1)[..., None]
        flat = flat * (1 - near) + (0.55 * kuwahara(rgb, alpha, touch) + 0.45 * rgb) * near
    if deep is not None:
        l = (flat @ LUMA)[..., None]
        flat = flat + (np.array(deep, np.float32) - flat) * 0.55 * np.clip(1 - l * 5.0, 0, 1)
    if form:
        flat = shape_light(flat, alpha, form)
    edge = np.zeros_like(alpha)
    hush = np.isin(ids, list(quiet)) if len(quiet) else np.zeros(ids.shape, bool)
    for ax in (0, 1):
        edge = np.maximum(edge, (np.abs(ids - np.roll(ids, 1, ax)) > 0.5) * np.where(hush | np.roll(hush, 1, ax), 0.30, 1.0).astype(np.float32))
    edge = np.clip(blur(edge, 1.3) * 2.2, 0, 1) * lines
    flat = grade(flat, mute, contrast)
    flat = flat * (1 + bristle * strokes(flat, alpha)[..., None] * (0.6 + 0.8 * (flat @ LUMA))[..., None])
    flat = flat * (1 - edge[..., None]) + ink * edge[..., None]
    shine = np.isin(ids, list(glow)).astype(np.float32) * alpha if len(glow) else np.zeros_like(alpha)
    whole = np.maximum(alpha, grow(alpha - shine, outline) * 0.92) if outline else alpha
    rgb = (flat * alpha[..., None] + ink * (whole - alpha)[..., None]) / np.maximum(whole, 1e-4)[..., None]
    if halo:  # Schein hinter und ueber der Figur
        near, far = blur(shine, 9.0), blur(shine, 26.0)
        tint = blur(flat * shine[..., None], 26.0) / np.maximum(far, 1e-4)[..., None]
        light = np.clip(halo * (0.45 * near + 1.1 * far), 0, 0.75) * (1 - shine)
        rgb = rgb + (1 - rgb) * (tint * light[..., None]) * whole[..., None]
        total = whole + light * (1 - whole)
        rgb = (rgb * whole[..., None] + tint * (light * (1 - whole))[..., None]) / np.maximum(total, 1e-4)[..., None]
        whole = total
    cell = half(np.dstack([np.clip(rgb, 0, 1), whole])[pad:-pad, pad:-pad])
    if sharp:
        a = cell[..., 3:]
        soft = blur(cell[..., :3] * a, 1.1) / np.maximum(blur(cell[..., 3], 1.1), 1e-3)[..., None]
        cell[..., :3] = np.clip(cell[..., :3] + sharp * (cell[..., :3] - soft) * a, 0, 1)
    return cell


def shape_light(rgb, alpha, power):
    """Gemaltes Licht: oben heller, unten dunkler und satter, schmale warme Kante auf der Lichtseite (oben links)."""
    rows = np.nonzero(alpha.max(1) > 0.5)[0]
    y = np.clip((np.arange(len(alpha)) - rows[0]) / max(rows[-1] - rows[0], 1), 0, 1)[:, None, None]
    rgb = rgb * (1 + power * (0.26 - 0.62 * y ** 1.4))
    l = (rgb @ LUMA)[..., None]
    rgb = l + (rgb - l) * (1 + 0.35 * power * y)
    inner = np.clip(alpha - np.roll(blur(alpha, 1.5), (7, 6), (0, 1)), 0, 1)
    rgb = rgb + (blur(inner, 1.5) * 0.22 * power)[..., None] * np.array([1.0, 0.93, 0.80], np.float32) * (0.35 + rgb)
    return np.clip(rgb, 0, 1).astype(np.float32)


def half(a):
    p = a.copy()
    p[..., :3] *= p[..., 3:]
    p = (p[::2, ::2] + p[1::2, ::2] + p[::2, 1::2] + p[1::2, 1::2]) / 4
    p[..., :3] /= np.maximum(p[..., 3:], 1e-4)
    return p


def backdrop(cell, tint=(0.20, 0.155, 0.12), seed=9):
    """Dunkler Grund wie bei einem alten Portraet: Lichtschein hinter dem Kopf, grobe Pinselstriche."""
    h, w = cell.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    glow = np.exp(-(((x / w - 0.42) / 0.42) ** 2 + ((y / h - 0.40) / 0.42) ** 2))
    n = np.random.default_rng(seed).normal(size=(h, w))
    n = blur(n, 9.0) / blur(n, 9.0).std() * 0.6 + blur(n, 2.5) / blur(n, 2.5).std() * 0.4
    back = np.array(tint)[None, None] * (0.22 + 0.95 * glow + 0.10 * n)[..., None]
    a = cell[..., 3:]
    return np.dstack([cell[..., :3] * a + np.clip(back, 0, 1) * (1 - a), np.ones((h, w))]).astype(np.float32)
