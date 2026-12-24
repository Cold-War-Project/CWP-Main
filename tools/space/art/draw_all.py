"""Draws every picture of the space program window into gfx/interface/cwp_space/ (.dds, twice the screen size).

README: `pip install bpy==5.2.6 openexr numpy scipy pycairo pillow` (Python 3.13), then `python3 tools/space/art/draw_all.py`
        redraws all of them the same way each time (about 11 minutes on 4 cores).  `draw_all.py m_moon sky rocket_crew` redraws only those.
Files:  kit.py models, light, line art | planets.py globes | scenes.py mission cards | window.py sky, places, rockets, halls, late century
        bc3.py DXT5 writer | icons.py icons and instruments | sheets.py contact sheets and a mock-up of the window in /tmp/space_art.
No photograph, no downloaded art: 3D models built here and rendered with Blender's Cycles, lines from its depth and normal
passes, globes and instruments painted in numpy and cairo.  The Earth's coasts and city places are read from map_data/.
"""
import os, struct, sys, time, traceback
import multiprocessing as mp
import bc3
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..')); OUT = os.path.join(ROOT, 'gfx', 'interface', 'cwp_space')


def write_dds(path, a):
    """Cards, halls and pad as DXT5, everything else as plain A8R8G8B8; both without mipmaps."""
    h, w = a.shape[:2]
    if os.path.basename(path).startswith(('m_', 'hall_', 'pad')): open(path, 'wb').write(bc3.encode(a)); return
    head = struct.pack('<4s7I44x', b'DDS ', 124, 0x100F, h, w, w*4, 0, 0)+struct.pack('<8I', 32, 0x41, 0, 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000)+struct.pack('<5I', 0x1000, 0, 0, 0, 0)
    assert len(head) == 128
    with open(path, 'wb') as f: f.write(head); f.write(a[..., [2, 1, 0, 3]].tobytes())


def names(file):
    """Mission keys, without importing Blender in the parent process (it changes what child processes see)."""
    t = open(os.path.join(HERE, file), encoding='utf-8').read(); return eval(t.split('\nALL = ')[1].split('.split()')[0]).split()


MISSIONS = names('scenes.py')
ROOM = ['sky', 'pad', 'hall_cold', 'hall_lit', 'hall_amber', 'hall_red']+['rocket_'+k for k in 'satellite crew heavy arms nuclear industry'.split()]+['place_'+k for k in 'low medium geo lagrange moon mars belt outer'.split()]+['century_'+k for k in 'moonbase mooncity marsbase wheel yard panels tugs'.split()]+['haze_1', 'haze_2', 'haze_3']


def job(k):
    t = time.time(); fd = os.open(os.devnull, os.O_WRONLY); os.dup2(fd, 1)
    try:
        if k.startswith('m_'): import scenes; r = {k: scenes.draw(k[2:])}
        elif k.startswith('i_'): import icons; r = {k: icons.mission(k[2:])}
        elif k in ROOM: import window; r = window.draw(k)
        else: import icons; r = {k: icons.SMALL[k]()}
        for n, a in r.items(): write_dds(os.path.join(OUT, n+'.dds'), a)
        return k, time.time()-t, None
    except Exception: return k, 0, traceback.format_exc()


def main(only):
    os.makedirs(OUT, exist_ok=True); sys.path.insert(0, HERE); import icons
    todo = [k for k in ROOM+['m_'+k for k in MISSIONS]+['i_'+k for k in MISSIONS]+list(icons.SMALL) if not only or k in only]; bad = 0
    miss = set(only)-set(todo)
    if miss: sys.exit('unknown: '+' '.join(sorted(miss)))
    with mp.get_context('spawn').Pool(min(4, os.cpu_count())) as p:
        for k, t, e in p.imap_unordered(job, todo, 1):
            if e: bad += 1; print(k, e, file=sys.stderr)
            elif t > 60: print(f'{k} {t:.0f}s')
    print(len(todo)-bad, 'drawn,', bad, 'failed'); return bad


if __name__ == '__main__': os.environ.setdefault('OMP_NUM_THREADS', '2'); sys.exit(1 if main(sys.argv[1:]) else 0)
