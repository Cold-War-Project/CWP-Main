"""Battle rifle of the 1950s: long barrel, wooden stock and fore-end, straight box magazine. No particular maker's.

The game's poses set the measures: the right hand holds the grip at 0, the left one lies around the fore-end 0.15 to 0.2
before it, or on the magazine when he aims, and the butt meets the shoulder about 0.24 behind.
"""
from soldiers import Gun


def build():
    """The rifle and its muzzle (z, y)."""
    gun = Gun((0, 0, 512, 128))
    gun.rod(-0.472, -0.27, 0.027, 0.0068, "steel")
    gun.rod(-0.485, -0.43, 0.027, 0.0095, "black", keep=0)
    gun.rod(-0.365, -0.27, 0.043, 0.0062, "steel", keep=0, sides=4)
    gun.piece([(-0.408, 0.022), (-0.392, 0.022), (-0.396, 0.064), (-0.402, 0.064)], 0.007, "black", edge=1)
    gun.piece([(-0.372, 0.020), (-0.352, 0.020), (-0.352, 0.050), (-0.366, 0.050)], 0.014, "steel", keep=0, edge=1)
    gun.piece([(0.030, -0.003), (0.232, -0.055), (0.236, 0.015), (0.200, 0.021), (0.030, 0.031)], 0.024, "wood")
    gun.piece([(0.230, -0.057), (0.243, -0.055), (0.243, 0.016), (0.234, 0.017)], 0.0225, "black", keep=0, edge=1)
    gun.piece([(-0.100, -0.082), (-0.054, -0.076), (-0.050, 0.006), (-0.098, 0.006)], 0.019, "magazine", edge=0.8)
    gun.piece([(-0.052, -0.027), (-0.004, -0.027), (-0.004, -0.021), (-0.052, -0.021)], 0.007, "black", keep=0, edge=1)
    gun.piece([(-0.010, 0.006), (0.010, -0.064), (0.036, -0.060), (0.028, 0.006)], 0.021, "dark_wood", edge=1)
    gun.piece([(-0.300, -0.003), (-0.112, -0.028), (-0.108, 0.025), (-0.300, 0.031)], 0.0272, "wood")
    gun.piece([(-0.120, -0.002), (0.040, -0.004), (0.044, 0.034), (0.020, 0.048), (-0.120, 0.048)], 0.028, "steel")
    gun.piece([(0.006, 0.044), (0.026, 0.044), (0.026, 0.058), (0.012, 0.060)], 0.012, "black", keep=0, edge=1)
    for z in (-0.275, -0.250, -0.225, -0.200):  # cooling slots
        gun.mark("line", z, 0.016, z + 0.012, 0.016, 0.0028, 0.4)
    gun.mark("line", -0.300, 0.000, -0.300, 0.032, 0.002, 0.5)
    gun.mark("line", -0.105, 0.012, 0.035, 0.012, 0.0008, 0.6)      # where the halves of the receiver meet
    gun.mark("line", -0.075, 0.030, -0.030, 0.030, 0.0035, 0.45)    # ejection port
    gun.mark("line", -0.080, 0.038, -0.010, 0.038, 0.001, 1.5)
    for spot in ((0.030, 0.004), (-0.110, 0.004), (-0.030, 0.006)):
        gun.mark("dot", *spot, 0.0022, 1.5)
    for y in (-0.030, -0.045, -0.060):
        gun.mark("line", -0.094, y - 0.002, -0.058, y, 0.001, 0.65)
    for y in (-0.020, -0.030, -0.040, -0.050):
        gun.mark("line", 0.004, y, 0.026, y + 0.002, 0.001, 0.75)
    gun.mark("dot", 0.200, -0.020, 0.0030, 0.5)                     # sling swivels
    gun.mark("dot", -0.285, 0.002, 0.0025, 0.5)
    return gun, (-0.487, 0.027)
