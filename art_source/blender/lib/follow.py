"""Nachschwingen: jedes Glied zieht zu seiner Ruhelage am Gelenk, zur Spitze hin traeger. Fest gerechnet (kein Zufall),
gleiche Posenfolge ergibt immer gleiche Bilder."""
import numpy as np

STEP = 1.0 / 120.0


class Chains:
    def __init__(self, rest, stiff=(90.0, 14.0), damp=5.0, gravity=2.0, wind=(-1.0, 0, 0), flutter=0.0, colliders=None, weave=0.0, limit=None, vary=0.0):
        """rest(): Ruhelage (n x glieder x 3) in Weltkoordinaten; stiff = Zug an Wurzel und Spitze (1/s^2);
        colliders(): Liste (a, b, ra, rb) von Kapseln, in die nichts eindringt (zur Wurzel hin schmaler);
        weave: Nachbarketten haengen wie Stoff zusammen (0..1, Ketten im Kreis); limit(p, ziel) begrenzt den Ausschlag;
        vary: jede Kette verschieden straff (0..1), damit sie im Schwung auffaechern."""
        self.vary = vary
        self.weave, self.limit = weave, limit
        self.rest, self.damp, self.colliders = rest, damp, colliders
        self.stiff, self.flutter = stiff, flutter
        self.force = np.array(wind, float) + np.array([0, 0, -gravity])
        self.p = self.v = None
        self.time = 0.0
        self.floor = None  # Hoehe des Bodens: darunter legt sich der Stoff flach hin
        self.gust = np.zeros(3)  # Fahrtwind der Pose, auf den Zug der Spitze bezogen

    def reset(self):
        self.p = self.v = None
        self.time = 0.0

    def advance(self, seconds, start=None):
        """Ruhelage wandert waehrend `seconds` von der letzten zur jetzigen Pose."""
        goal = self.rest()
        if self.p is None:
            self.p, self.v, self.prev = goal.copy(), np.zeros_like(goal), goal.copy()
        n = max(1, int(round(seconds / STEP)))
        t = np.linspace(0, 1, goal.shape[1])[None, :, None]
        k = self.stiff[0] * (self.stiff[1] / self.stiff[0]) ** t * 4
        if self.vary:
            k = k * np.exp(self.vary * np.random.default_rng(7).uniform(-1, 1, (goal.shape[0], 1, 1)))
        length = np.linalg.norm(np.diff(goal, axis=1), axis=2, keepdims=True)
        phase = np.arange(goal.shape[0])[:, None] * 0.7
        for i in range(n):
            u = (i + 1) / n
            target = self.prev + (goal - self.prev) * u
            self.time += STEP
            f = self.force + self.gust * self.stiff[1] * 4
            acc = (target - self.p) * k + f * t
            if self.flutter:
                w = np.sin(self.time * 2 * np.pi * 1.25 - 4 * t[..., 0] + phase) * self.flutter
                acc = acc + w[..., None] * t * np.array([0.6, 0.5, 1.0])
            self.v = (self.v + acc * STEP) * np.exp(-self.damp * STEP)
            self.p = self.p + self.v * STEP
            self.p[:, 0] = target[:, 0]
            for j in range(1, self.p.shape[1]):  # Gliederlaenge halten
                d = self.p[:, j] - self.p[:, j - 1]
                l = np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
                self.p[:, j] = self.p[:, j - 1] + d / l * length[:, j - 1]
            if self.weave:
                off = self.p - target
                mean = (np.roll(off, 1, 0) + np.roll(off, -1, 0) + np.roll(off, 2, 0) + np.roll(off, -2, 0)) / 4
                self.p = target + off + (mean - off) * self.weave
            if self.limit:
                self.p = self.limit(self.p, target)
            if self.colliders:
                for a, b, ra, rb in self.colliders():
                    ab = b - a
                    s = np.clip(((self.p - a) @ ab) / (ab @ ab), 0, 1)[..., None]
                    d = self.p - (a + ab * s)
                    dist = np.linalg.norm(d, axis=2, keepdims=True) + 1e-9
                    r = (ra + (rb - ra) * s) * np.minimum(1, 0.75 + t)
                    self.p = np.where((dist < r) & (t > 0.05), a + ab * s + d / dist * r, self.p)
            if self.floor is not None:
                self.p[:, 1:, 2] = np.maximum(self.p[:, 1:, 2], self.floor)
        self.prev = goal
        return self.p
