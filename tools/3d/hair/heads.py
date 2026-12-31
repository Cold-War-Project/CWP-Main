"""Hair on other heads: the game's face sliders at both ends, age, ears, fat, expressions. Counts pixels of scalp that
show through the hair from seven sides (per mille of the hair's own pixels) and draws every case.
    python heads.py OUT.png CUT ENTITY [PART PARTS [CASE,CASE]]        PART of PARTS: a share of the cases, to run shares side by side
The scalp is what lies well inside the drawn edge of CUT; for vanilla's hair give the cut whose edge is nearest."""
import sys

import numpy as np

from skull import C, HEAD, unit
import view
from gameview import BODY, ROOT, Character, animation, picture, read_mesh, sheet
from body import q2m, world
from gameview import parents
from hairform import Form

HIGH, LOW = 6, 0            # last and first frame of a slider
CASES = {
    "plain": {},
    "wide": dict(head_width=HIGH, head_top_width=HIGH, forehead_width=HIGH),
    "narrow": dict(head_width=LOW, head_top_width=LOW, forehead_width=LOW),
    "high": dict(head_height=HIGH, head_top_height=HIGH, forehead_height=HIGH),
    "low": dict(head_height=LOW, head_top_height=LOW, forehead_height=LOW),
    "slant": dict(forehead_angle=HIGH, forehead_roundness=HIGH, head_profile=HIGH),
    "steep": dict(forehead_angle=LOW, forehead_roundness=LOW, head_profile=LOW),
    "ears": dict(bs=("ear_size_max", "ear_out_max", "ear_angle_max")),
    "old": dict(bs=("old_1", "old_ears_01", "old_forehead_03", "old_eyes_03", "forehead_roundness_max")),
    "fat": dict(bs=("fat_head", "cheek_fat_max"), shapes=dict(fat=1.0)),
    "gaunt": dict(bs=("gaunt_head",), shapes=dict(gaunt=1.0)),
    "happy": dict(clip="emotions_idleHappy"),
    "scheming": dict(clip="emotions_idleScheming"),
}


def matrices(clip, frame, sliders):
    """As gameview.pose_matrices, with the additive animations of the face sliders on the head's bones."""
    one = lambda a, f: tuple(x[min(f, len(x) - 1)].copy() for x in a[1:])
    a = animation(ROOT + "male_body/male_body_%s.anim" % clip)
    t, q, s = one(a, frame)
    idx, w = world(a[0], t[None], q[None], s[None], parents(BODY.skeleton))
    m = {n: w[0, i] for n, i in idx.items()}
    a = animation(ROOT + "male_head/male_head_%s.anim" % clip)
    t, q, s = one(a, frame)
    names = a[0]
    local = np.tile(np.eye(4), (len(names), 1, 1))
    R = q2m(q)
    base = one(animation(ROOT + "male_head/male_head_bind_pose.anim"), 0)
    for k, f in sliders.items():
        e = animation(ROOT + "male_head/male_head_%s.anim" % k)
        assert e[0] == names
        te, qe, _ = one(e, f)
        t += te - base[0]
        R = R @ (np.swapaxes(q2m(base[1]), 1, 2) @ q2m(qe))
    local[:, :3, :3], local[:, :3, 3] = R * s[:, :, None], t
    up, at, done = parents(HEAD.skeleton), {n: i for i, n in enumerate(names)}, {}

    def go(n):
        if n not in done:
            p = up.get(n)
            done[n] = (go(p) if p in at else np.eye(4)) @ local[at[n]]
        return done[n]

    root = m["bn_sp_thoracic"] @ np.linalg.inv(go("head_root"))
    for n in names:
        m[n] = root @ go(n)
    m["bn_h_l_clavicle"], m["bn_h_r_clavicle"] = m["bn_l_clavicle"], m["bn_r_clavicle"]
    return m


class Head(Character):
    extra = ()

    def mesh(self, m, moved):
        return super().mesh(m, list(moved) + (list(self.extra) if m is HEAD else []))


def character(case, entity, colour="brown"):
    k = dict(CASES[case])
    bs, shapes, clip = k.pop("bs", ()), k.pop("shapes", None), k.pop("clip", "idle1_1")
    c = Head(clip, 60, shapes, skin=view.SKIN, matrices=matrices(clip, 60, k))
    c.extra = [(ROOT + "male_head/blendshapes/male_head_bs_%s.mesh" % b, 1.0) for b in bs]
    return c.hair(entity, view.COLOUR[colour])


def through(c, scalp):
    """Pixels of scalp in front of the hair, per mille of the hair's pixels, from seven sides."""
    seen = hair = 0
    first = len(BODY.tri)
    for turn, lift in ((0, 20), (60, 20), (-60, 20), (120, 20), (-120, 20), (180, 20), (0, 130)):
        _, ids, _, tri, mat = picture([c], "camera_head", (260, 300), turn=turn, lift=lift, zoom=1.7, ss=1, raw=True)
        v = ids[ids >= 0]
        h = (v >= first) & (v < first + len(HEAD.tri))
        seen += scalp[v[h] - first].sum()
        hair += (mat[v] == mat.max()).sum()
    return 1000 * seen / max(hair, 1)


if __name__ == "__main__":
    out, cut, entity = sys.argv[1:4]
    entity = entity if entity.endswith("_entity") else entity + "_entity"
    part, parts = (int(x) for x in sys.argv[4:6]) if len(sys.argv) > 5 else (0, 1)
    f = Form(cut)
    d = unit(HEAD.p - C) * [-1 if getattr(f.cut, "MIRROR", False) else 1, 1, 1]
    ok = (f.inside(d) > 0.7) & (np.linalg.norm(HEAD.p - C, axis=1) < f.high(d) + 12)
    if f.part is not None:
        ok &= f.parting(d)[0] > 0.8
    from skull import radius
    ok &= np.abs(np.linalg.norm(HEAD.p - C, axis=1) - radius(d)) < 0.35       # no ears
    scalp = ok[HEAD.tri].all(1)
    ims = []
    only = sys.argv[6].split(",") if len(sys.argv) > 6 else list(CASES)
    for case in only[part::parts]:
        c = character(case, entity)
        print("%-9s %5.1f" % (case, through(c, scalp)), flush=True)
        ims += [picture([c], "camera_head", (300, 340), turn=t, lift=l, zoom=1.75, shift=(0, .03)) for t, l in ((0, 0), (42, 0), (-42, 0), (88, 0), (160, 15))]
    sheet(ims, 5).save(out)
