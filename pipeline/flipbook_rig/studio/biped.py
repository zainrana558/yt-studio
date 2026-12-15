"""
biped.py: the human skeleton (stick limbs, face A family) dressed from a look file.

The skeleton, joints, face and limb drawing come from the rig modules; this class only routes the
drawing hooks to the parts the look names (parts.py) and draws the props held in each hand (props.py).
"""
import math

import cairo

import parts as PT
import headgear  # noqa: F401  (registers hair, beards and hats into parts.REGISTRY)
import clothing  # noqa: F401  (registers era clothing, legwear and back items)
import props as PR
import rig_ww1 as W
import rig_stick as RS
from rig2d import clamp, hexrgb


def _as_list(v):
    if v is None:
        return []
    return v if isinstance(v, list) else [v]


def _spec(v):
    """a part entry is a name or a dict with "kind" plus options"""
    if isinstance(v, dict):
        return v["kind"], v
    return v, {}


class Biped(RS.StickWW1Character):
    def __init__(self, name, look, scale=430.0, seed=0):
        lk = dict(look)
        lk["kit"] = True                 # tells the base rig to hand the torso to _kit_torso
        lk["hat"] = "kit"               # hair and headwear always come from parts (headgear.py)
        super().__init__(name, lk, scale=scale, seed=seed)
        self.props = {}                  # side -> Prop
        self.worn = {}                   # attach point (back, hip_l, hip_r) -> Prop worn there
        self.speed = 0.0                 # world speed, for hair, plume, scarf and pennant drag
        self.facing_dir = 1
        self.grip_pt = {}

    # ---------------------------------------------------------------- helpers used by parts and props
    def col(self, k):
        return hexrgb(self.look[k])

    def drag(self):
        return clamp(self.speed / 3.5)

    def equip(self, side, prop):
        self.props[side] = prop
        return prop

    def prop(self, kind):
        for p in self.props.values():
            if p.kind == kind:
                return p
        return None

    def _parts(self, slot):
        return [_spec(v) for v in _as_list(self.look.get("parts", {}).get(slot))]

    # ---------------------------------------------------------------- skin tone and the back slot
    def _draw_body(self, ctx, x, y, t, S, P, head_r, yaw, viseme, fog, ik):
        """the rig modules read W.SKIN / W.SKIN_SH as globals; swap them for this character's tone"""
        ctx.new_path()          # never let a stray current point from earlier drawing join this character
        self._P = P             # the hand props read the r_grip / l_grip channels from it
        old = W.SKIN, W.SKIN_SH
        if self.look.get("skin_tone"):
            W.SKIN = hexrgb(self.look["skin_tone"])
            W.SKIN_SH = hexrgb(self.look.get("skin_tone_sh") or "#8F877C")
        try:
            return super()._draw_body(ctx, x, y, t, S, P, head_r, yaw, viseme, fog, ik)
        finally:
            W.SKIN, W.SKIN_SH = old

    def _kit_back(self, ctx, pts, sc, lw, t, yaw):
        """things worn on the back (cape, quiver, pack): drawn behind the torso and arms"""
        bk = PT.Frame(pts=pts, sc=sc, lw=lw, lw_in=lw * 0.6, t=t, yaw=yaw,
                      facing=1 if math.sin(yaw) >= 0 else -1, side=abs(math.sin(yaw)))
        for name, opt in self._parts("back"):
            PT.get("back", name)(self, ctx, bk, opt)
        for side, pr in self.worn.items():
            pr.draw_worn(self, ctx, bk, side)

    # ---------------------------------------------------------------- limbs
    def _stick_leg(self, ctx, hp, kn, an, to, sc, lw):
        lg = PT.Frame(hp=hp, kn=kn, an=an, to=to, sc=sc, lw=lw)
        specs = self._parts("legwear")
        if not specs:
            return super()._stick_leg(ctx, hp, kn, an, to, sc, lw)
        for name, opt in specs:
            PT.get("legwear", name)(self, ctx, lg, opt)

    def _stick_arm(self, ctx, sh, el, wr, sc, lw, chevrons, side="l"):
        super()._stick_arm(ctx, sh, el, wr, sc, lw, False, side)
        ar = PT.Frame(sh=sh, el=el, wr=wr, sc=sc, lw=lw, side=side)
        for slot in ("bracer", "shoulder"):
            for name, opt in self._parts(slot):
                if slot == "bracer":
                    opt = dict(opt, kind=name)
                PT.get(slot, name)(self, ctx, ar, opt)

    # ---------------------------------------------------------------- torso
    def _kit_torso(self, ctx, tunic, B, L, wt, ww, wb, skirt, lw, lw_in, facing, cy, sy, sc, t):
        tf = PT.Frame(tunic=tunic, B=B, L=L, wt=wt, ww=ww, wb=wb, skirt=skirt, lw=lw, lw_in=lw_in, facing=facing,
                      sc=sc, t=t, front=cy > -0.25, ox=facing * abs(sy) * wt * 0.5, kx=max(abs(cy), 0.3))
        ctx.save()
        tunic()
        ctx.clip()
        for slot in ("coat", "armour"):
            for name, opt in self._parts(slot):
                PT.get(slot, name)(self, ctx, tf, opt)
        ctx.restore()
        for slot in ("waist", "collar"):
            for name, opt in self._parts(slot):
                PT.get(slot, name)(self, ctx, tf, opt)
        # soft shadow under the collar
        g = cairo.LinearGradient(0, -L, 0, -L * 0.8)
        g.add_color_stop_rgba(0, 0, 0, 0, 0.25)
        g.add_color_stop_rgba(1, 0, 0, 0, 0.0)
        ctx.save()
        tunic()
        ctx.clip()
        ctx.rectangle(-wt * 1.4, -L * 1.1, wt * 2.8, L * 0.35)
        ctx.set_source(g)
        ctx.fill()
        ctx.restore()

    # ---------------------------------------------------------------- head
    def _hd(self, sph, r, syaw, cyaw, t, lw, lw_in, brim_cx=0.0):
        return PT.Frame(sph=sph, r=r, syaw=syaw, cyaw=cyaw, t=t, lw=lw, lw_in=lw_in, brim_cx=brim_cx,
                        back=-1 if syaw >= 0 else 1)

    def _kit_head_back(self, ctx, sph, r, syaw, cyaw, P, t, lw, lw_in):
        hd = self._hd(sph, r, syaw, cyaw, t, lw, lw_in)
        for name, opt in self._parts("hair_back"):
            PT.get("hair_back", name)(self, ctx, hd, opt)
        for name, opt in self._parts("helmet"):
            fn = PT.REGISTRY.get(("helmet", name + ".back"))
            if fn:
                fn(self, ctx, hd, opt)

    def _kit_head_front(self, ctx, sph, r, syaw, cyaw, P, t, lw, lw_in):
        hd = self._hd(sph, r, syaw, cyaw, t, lw, lw_in)
        for name, opt in self._parts("facial_hair"):
            if name not in PT.AFTER_FACE:
                PT.get("facial_hair", name)(self, ctx, hd, opt)

    def _kit_after_face(self, ctx, sph, r, syaw, cyaw, P, t, lw, lw_in):
        hd = self._hd(sph, r, syaw, cyaw, t, lw, lw_in)
        for name, opt in self._parts("facial_hair"):
            if name in PT.AFTER_FACE:
                PT.get("facial_hair", name)(self, ctx, hd, opt)

    def _kit_hat(self, ctx, sph, r, syaw, cyaw, P, pitch, t, lw, lw_in, brim_cx):
        hd = self._hd(sph, r, syaw, cyaw, t, lw, lw_in, brim_cx)
        spec = (0.0, -0.6 * r)
        for name, opt in self._parts("hair"):
            PT.get("hair", name)(self, ctx, hd, opt)
        for name, opt in self._parts("helmet"):
            out = PT.get("helmet", name)(self, ctx, hd, opt)
            if out:
                spec = out
        return spec

    # ---------------------------------------------------------------- props in the hands
    def _kit_hand_prop(self, ctx, side, pts, sc, lw, t, yaw):
        pr = self.props.get(side)
        wr, el = pts[f"{side}_wrist"], pts[f"{side}_elbow"]
        d = math.dist(wr, el) + 1e-6
        fist = (wr[0] + (wr[0] - el[0]) / d * 0.026 * sc, wr[1] + (wr[1] - el[1]) / d * 0.026 * sc)
        self.grip_pt[side] = fist
        if pr is None:
            return
        P = getattr(self, "_P", {})
        g, aim = P.get(f"{side}_grip"), P.get(f"{side}_aim")
        if g is None:
            pr.state.pop("hold", None)          # the item's own "hold" angle
        else:
            pr.state["hold"] = math.degrees(g)  # a motion turns the item in the fist (blade vs forearm)
        if pr.kind == "shape":
            # aim: the item points this way whatever the forearm does (0 = forward, + = up); rifles, thrown spears
            f = 1 if math.sin(yaw) >= 0 else -1
            pr.state["ang"] = None if aim is None else (-aim if f > 0 else math.pi + aim)
        pr.draw(self, ctx, fist if pr.kind == "spear" else wr, el, sc, t, lw)
