"""Maps above journal entries that vanilla has no picture for, or that took over the place of another one."""
from build import tex
from pictures import AMBER, BERLIN, JE, Slice, ends, light_towns, lit, rings, wire


@tex(JE + "international_situations.dds", both=True)
def international(w, h, name):
    """Where the two camps meet after 1945: Berlin, Vienna, Athens, Tehran, Nanjing and the 38th parallel."""
    t = Slice(w, h, 70, 43.6, 162, borders=0.20)
    light_towns(t, 0, 0.30, (1.0, 1.8))
    places = t.at([BERLIN, (16.4, 48.2), (23.7, 38.0), (51.4, 35.7), (118.8, 32.1), (127.0, 37.6)])
    wire(t, [t.at([(124.6, 38.0), (128.6, 38.0)])], 3.0, AMBER, 0.95, (9, 5))
    for x, y in places:
        rings(t, x, y, (13,), AMBER, 0.45, 1.8)
    return ends(lit(t, places, 5.0, AMBER, 1.0, 0.40, 15))
