"""The finished textures side by side: colour, strand mask, relief.   python sheetview.py CUT_NAME OUT.png [size]"""
import sys

import numpy as np
from PIL import Image

import view                                            # noqa: F401  paths
from gameview import MOD, dds, sheet

if __name__ == "__main__":
    name, n = sys.argv[1], int(sys.argv[3]) if len(sys.argv) > 3 else 1024
    b = str(MOD / "gfx/models/portraits/cwp_hair" / name.removeprefix("cwp_") / name)
    pic = lambda x: Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8)).convert("RGB").resize((n, n), 0)
    a, r = dds(b + "_diffuse.dds")[0][0], dds(b + "_normal.dds")[0][0]
    sheet([pic(a[..., :3]), pic(a[..., 3]), pic(np.stack([r[..., 1], 1 - r[..., 3], r[..., 2]], -1))], 3).save(sys.argv[2])
