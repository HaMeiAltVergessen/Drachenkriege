"""Mehrere Leute auf einem Bild: jeder hat eigene Gelenke, Stoffe und alles andere teilen sie sich."""
import copy


class Names(dict):
    """Linien eines Mannes: gleiche Namen, eigene Nummern."""

    def __init__(self, all_, tag):
        super().__init__()
        self.all, self.tag = all_, tag

    def setdefault(self, name, _=None):
        return self.all.setdefault(name + self.tag, len(self.all) + 1)

    def __len__(self):
        return len(self.all)

    def __getitem__(self, name):
        return self.all[name + self.tag]


def man(k, i, x, y):
    """Baukasten mit eigenen Gelenken unter einem versetzten Wurzelgelenk."""
    m = copy.copy(k)
    m.lines, m.mats = Names(k.lines, '#%d' % i), dict(k.mats)
    k.joint('mann%d' % i, 'root', (x, y, 0))
    m.joints = {'root': k.joints['mann%d' % i]}
    return m
