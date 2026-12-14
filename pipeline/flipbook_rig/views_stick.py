import os, sys, math, cairo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig2d as R, rig_ww1 as W, rig_stick as ST
out = sys.argv[1] if len(sys.argv) > 1 else 'stick_views.png'
WW, HH = 2400, 1380
surf = cairo.ImageSurface(cairo.FORMAT_RGB24, WW, HH); ctx = cairo.Context(surf)
g = cairo.LinearGradient(0, 0, 0, HH); g.add_color_stop_rgb(0, .80, .76, .68); g.add_color_stop_rgb(1, .62, .56, .46)
ctx.set_source(g); ctx.paint()
pv = ST.StickWW1Character('pvt', scale=520, seed=1)
sg = ST.StickWW1Character('sgt', look=W.SERGEANT, scale=520, seed=2)
# relaxed stance: weight on one leg, hip and shoulders tilted opposite ways, head tilted back the other way
REST = {'tilt': 0.05, 'head_tilt': -0.07, 'r_knee': 0.22, 'r_hip_sw': 0.08, 'l_hip_ab': 0.07, 'r_hip_ab': 0.0,
        'l_sh_ab': 0.16, 'r_sh_ab': 0.1, 'l_el': 0.35, 'r_el': 0.18, 'lean': 0.03}
def P(**k):
    d = dict(REST); d.update(k); return d
items = [(pv, 0.15, P(brow=0.15), 'rest', 'front, relaxed'),
         (pv, 0.65, P(brow=0.5, head_tilt=0.05), 'E', '3/4, talking'),
         (pv, math.pi/2, R.walk_pose(0.1, run=True), 'rest', 'side, running'),
         (pv, -0.45, P(eyes_open=1.4, brow=1.0, lean=-0.08, tilt=-0.04, l_knee=0.35, r_knee=0.3, l_hip_sw=0.15, r_hip_sw=-0.1, l_sh_sw=0.9, r_sh_sw=1.0, l_sh_ab=0.3, r_sh_ab=0.35, l_el=1.7, r_el=1.6, head_tilt=0.1), 'O', 'scared'),
         (pv, 0.3, P(brow=-0.9, eyes_open=0.85, lean=-0.03, tilt=0.0, head_tilt=0.12, l_sh_sw=0.6, r_sh_sw=0.6, l_sh_ab=0.02, r_sh_ab=0.02, l_el=2.2, r_el=2.25, l_el_ab=-0.9, r_el_ab=-0.9, l_el_abw=1.0, r_el_abw=1.0, l_hip_ab=0.12, r_hip_ab=0.12, r_knee=0.0, r_hip_sw=0.0), 'M', 'grumpy'),
         (sg, 0.25, P(brow=-1.0, lean=0.1, r_sh_sw=1.25, r_sh_ab=0.25, r_el=1.7, l_sh_sw=-0.1, l_sh_ab=0.1, l_el=0.1, l_hip_ab=0.13, r_hip_ab=0.13, r_knee=0.0, r_hip_sw=0.0), 'A', 'sergeant, angry'),
         (sg, -0.6, P(brow=0.2), 'rest', 'sergeant, smug')]
ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
for i, (c, yaw, pose, v, lab) in enumerate(items):
    x = 175 + i * 340
    ctx.save(); ctx.translate(x, 850); ctx.scale(1, 0.25)
    ctx.arc(0, 0, 105, 0, 2 * math.pi); ctx.set_source_rgba(0.12, 0.1, 0.08, 0.25); ctx.fill(); ctx.restore()
    c.draw(ctx, x, 850, 10.0, pose, yaw, viseme=v)
    ctx.set_font_size(26); ext = ctx.text_extents(lab)
    ctx.move_to(x - ext.width / 2, 905); ctx.set_source_rgb(0.15, 0.12, 0.1); ctx.show_text(lab)
# face close-ups: draw at 2.4x and clip to the head
faces = [(pv, 0.2, {'brow': 0.1}, 'rest', 'calm'), (pv, 0.25, {'brow': -1.0, 'eyes_open': 0.85}, 'M', 'cross'),
         (pv, -0.2, {'eyes_open': 1.45, 'brow': 1.0}, 'O', 'scared'), (pv, 0.3, {'brow': 0.6}, 'A', 'shouting'),
         (sg, 0.15, {'brow': -1.0}, 'A', 'sergeant, angry'), (sg, -0.35, {'brow': 0.25, 'eyes_open': 0.8}, 'rest', 'sergeant, smug')]
for i, (c, yaw, pose, v, lab) in enumerate(faces):
    cx = 200 + i * 400
    ctx.save()
    ctx.rectangle(cx - 185, 935, 370, 380); ctx.clip()
    ctx.set_source_rgba(1, 1, 1, 0.12); ctx.paint()
    ctx.translate(cx, 2085); ctx.scale(2.15, 2.15)
    c.draw(ctx, 0, 0, 10.0, pose, yaw, viseme=v)
    ctx.restore()
    ctx.set_font_size(24); ext = ctx.text_extents(lab)
    ctx.move_to(cx - ext.width / 2, 1350); ctx.set_source_rgb(0.15, 0.12, 0.1); ctx.show_text(lab)
surf.write_to_png(out)
