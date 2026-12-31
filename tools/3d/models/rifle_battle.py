"""Battle rifle of the 1950s: long barrel, wooden stock and fore-end, straight box magazine. No particular maker's.

The game's poses set the measures: the right hand holds the grip at 0, the left one lies around the fore-end 0.15 to 0.2
before it, or on the magazine when he aims, and the butt meets the shoulder about 0.24 behind.
"""
from soldiers import Gun


def build():
    """The rifle and its muzzle (z, y)."""
    gun = Gun((0, 0, 512, 128))
    gun.rod(-0.395, -0.25, 0.026, 0.0062, "steel")
    gun.rod(-0.408, -0.362, 0.026, 0.0082, "black", keep=0)
    gun.rod(-0.310, -0.25, 0.039, 0.0052, "steel", keep=0, sides=4)
    gun.piece([(-0.355, 0.021), (-0.339, 0.021), (-0.343, 0.058), (-0.349, 0.058)], 0.007, "black", edge=1)
    gun.piece([(-0.316, 0.019), (-0.298, 0.019), (-0.298, 0.045), (-0.311, 0.045)], 0.013, "steel", keep=0, edge=1)
    gun.piece([(0.034, 0.002), (0.034, 0.031), (0.088, 0.019), (0.088, -0.013)], 0.0195, "wood")           # wrist, comb and butt
    gun.piece([(0.084, -0.012), (0.232, -0.062), (0.236, 0.017), (0.116, 0.025), (0.084, 0.019)], 0.0235, "wood")
    gun.piece([(0.230, -0.064), (0.243, -0.062), (0.243, 0.018), (0.234, 0.019)], 0.0225, "black", keep=0, edge=1)
    gun.piece([(-0.099, -0.070), (-0.057, -0.065), (-0.052, 0.006), (-0.097, 0.006)], 0.0225, "magazine", edge=0.95, x=-0.0035)  # wide on the right: covers the finger behind it
    gun.piece([(-0.052, -0.027), (-0.004, -0.027), (-0.004, -0.021), (-0.052, -0.021)], 0.007, "black", keep=0, edge=1)
    gun.piece([(-0.010, 0.006), (0.010, -0.064), (0.036, -0.060), (0.028, 0.006)], 0.0185, "dark_wood", edge=1)
    gun.piece([(-0.268, -0.005), (-0.112, -0.022), (-0.108, 0.024), (-0.268, 0.030)], 0.0265, "wood", edge=0.45)
    gun.piece([(-0.120, -0.001), (0.038, -0.003), (0.042, 0.031), (0.020, 0.043), (-0.120, 0.043)], 0.0238, "steel")
    gun.piece([(0.004, 0.040), (0.024, 0.040), (0.024, 0.054), (0.010, 0.056)], 0.012, "black", keep=0, edge=1)
    for z in (-0.248, -0.226, -0.204, -0.182):  # cooling slots
        gun.mark("line", z, 0.016, z + 0.012, 0.016, 0.0028, 0.4)
    gun.mark("line", -0.263, 0.000, -0.263, 0.030, 0.002, 0.5)
    gun.mark("line", -0.105, 0.012, 0.035, 0.012, 0.0008, 0.6)      # where the halves of the receiver meet
    gun.mark("line", -0.075, 0.030, -0.030, 0.030, 0.0035, 0.45)    # ejection port
    gun.mark("line", -0.080, 0.036, -0.010, 0.036, 0.001, 1.5)
    for spot in ((0.030, 0.004), (-0.110, 0.004), (-0.030, 0.006)):
        gun.mark("dot", *spot, 0.0022, 1.5)
    for y in (-0.026, -0.039, -0.052):
        gun.mark("line", -0.094, y - 0.002, -0.058, y, 0.001, 0.65)
    for y in (-0.020, -0.030, -0.040, -0.050):
        gun.mark("line", 0.004, y, 0.026, y + 0.002, 0.001, 0.75)
    gun.mark("dot", 0.200, -0.020, 0.0030, 0.5)                     # sling swivels
    gun.mark("dot", -0.255, 0.004, 0.0025, 0.5)
    return gun, (-0.410, 0.026)
