import os, sys, math, cairo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig2d as R, rig_ww1 as W, rig_stick as ST
out=sys.argv[1]
EXP=[(0.2,{'brow':0.1},'rest','calm'),(0.25,{'brow':-1.0,'eyes_open':0.9},'M','angry'),(-0.2,{'eyes_open':1.45,'brow':1.0},'O','scared'),(0.3,{'brow':-0.9},'A','shouting')]
ROWS=[(None,'Now','the current face'),
      ('A','A  Reference','round eyes, heavy lids,|thick brows, tiny nose|(closest to your reel)'),
      ('B','B  Expressive','bigger eyes with colour,|a real nose, wider mouth'),
      ('C','C  Graphic','dot eyes, bold brow lines,|simple clean mouth'),
      ('D','D  Grown-up','smaller eyes, longer nose,|lower mouth, light stubble')]
REST={'tilt':0.05,'head_tilt':-0.07,'r_knee':0.22,'r_hip_sw':0.08,'l_hip_ab':0.07,'l_sh_ab':0.16,'r_sh_ab':0.1,'l_el':0.35,'r_el':0.18,'lean':0.03}
LW,FW,BW,RH,TOP=380,360,330,420,90
WW=LW+4*FW+BW+20; HH=TOP+RH*len(ROWS)+20
s=cairo.ImageSurface(cairo.FORMAT_RGB24,WW,HH); c=cairo.Context(s)
g=cairo.LinearGradient(0,0,0,HH); g.add_color_stop_rgb(0,.82,.78,.70); g.add_color_stop_rgb(1,.68,.62,.52); c.set_source(g); c.paint()
c.select_font_face('DejaVu Sans',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD)
INK=(0.15,0.12,0.1)
def text(x,y,t,size,bold=True,center=False,col=INK):
    c.select_font_face('DejaVu Sans',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size); e=c.text_extents(t)
    c.move_to(x-(e.width/2 if center else 0),y); c.set_source_rgb(*col); c.show_text(t)
for i,(_,_,_,lab) in enumerate(EXP):
    text(LW+i*FW+FW/2,TOP-25,lab,30,center=True)
text(LW+4*FW+BW/2,TOP-25,'full body',30,center=True)
for j,(st,title,desc) in enumerate(ROWS):
    y0=TOP+j*RH
    if j%2==0:
        c.rectangle(0,y0,WW,RH); c.set_source_rgba(1,1,1,0.08); c.fill()
    text(22,y0+150,title,40)
    for k,line in enumerate(desc.split('|')):
        text(22,y0+200+k*34,line,24,bold=False)
    pv=ST.StickWW1Character('pvt',scale=520,seed=1); pv.face_style=st
    for i,(yaw,p,v,lab) in enumerate(EXP):
        cx=LW+i*FW+FW/2
        c.save(); c.rectangle(cx-FW/2+8,y0+10,FW-16,RH-20); c.clip()
        c.set_source_rgba(1,1,1,0.12); c.paint()
        c.translate(cx,y0+1135); c.scale(2.05,2.05); pv.draw(c,0,0,10.0,p,yaw,viseme=v); c.restore()
    bx=LW+4*FW+BW/2; fy=y0+RH-28
    pb=ST.StickWW1Character('pvt',scale=350,seed=1); pb.face_style=st
    c.save(); c.translate(bx,fy); c.scale(1,0.25); c.arc(0,0,60,0,2*math.pi); c.set_source_rgba(.12,.1,.08,.25); c.fill(); c.restore()
    d=dict(REST); d.update(brow=0.3,head_tilt=0.05)
    pb.draw(c,bx,fy,10.0,d,0.5,viseme='E')
s.write_to_png(out)
print(WW,HH)
