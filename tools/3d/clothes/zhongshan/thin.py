"""As the common file, but where the cloth's fine cells are slim already, a triangle may be nearly as slim as they are. The common one refuses every
triangle that is slimmer than one to ten: in front of the armpit, where the cells of the fine cloth are long, narrow and slanting, it took nothing
away at all and left seven hundred triangles of a few square millimetres on each sleeve."""
from garment import common

common(globals(), lines=[
    ("        # no triangle may turn over, on the cloth or in the flat\n        ok = True\n",
     "        slimmest, c = 0.10, head[u]\n"
     "        while c >= 0:\n"
     "            if alive[c // 3]:\n"
     "                a, b = _others(c, tri)\n"
     "                k0 = np.cross(V[a] - V[u], V[b] - V[u])\n"
     "                edge = max(((V[a] - V[u]) ** 2).sum(), ((V[b] - V[u]) ** 2).sum(), ((V[a] - V[b]) ** 2).sum())\n"
     "                slimmest = min(slimmest, 0.5 * np.sqrt((k0 * k0).sum()) / max(edge, 1e-12))\n"
     "            c = nxt[c]\n"
     "        # no triangle may turn over, on the cloth or in the flat\n        ok = True\n"),
    ("(l1 < 0.10 * edge and not mask[u] & 6)", "(l1 < slimmest * edge and not mask[u] & 6)"),
    ("@njit(cache=True)\ndef _run(", "@njit\ndef _run(")])        # numba's store of compiled code does not notice a changed number
