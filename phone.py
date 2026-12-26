from kit import *
from PIL import Image as PI,ImageDraw,ImageFont,ImageFilter
s=reset(10);s.cycles.max_bounces=6;s.cycles.transmission_bounces=4
Rn=random.Random(5)
# screen picture
w,h=720,1520;y,x=np.mgrid[:h,:w].astype('f');u,v=x/w,y/h
a=np.sin(5*u+3*np.sin(4*v+1))*.5+.5;b=np.sin(7*v-4*np.sin(3*u))*.5+.5
im=np.stack([30+225*a**2*(1-v*.5),25+110*b*a,70+185*b],-1)*(.35+.65*np.exp(-((u-.5)**2*3+(v-.55)**2*2)))[...,None]
im=PI.fromarray(im.clip(0,255).astype(np.uint8));d=ImageDraw.Draw(im,'RGBA');f=ImageFont.load_default(170);t='20:30';d.text(((w-d.textlength(t,font=f))/2,190),t,font=f,fill=(255,255,255,240))
for i in range(4):d.rounded_rectangle((90+i*145,1290,195+i*145,1395),30,fill=(255,255,255,60))
im.save('w_screen.png')
m=lambda *a,**k:mat(*a,**k)
ti=m('ti',(.62,.60,.58),.22,1,bump=(60,.04));steel=m('steel',(.75,.76,.80),.14,1);cop=m('cop',(1,.45,.22),.2,1);gold=m('gold',(1,.72,.30),.22,1)
blk=m('blk',(.012,.013,.016),.18,0,coat=1);pcb=m('pcb',(.004,.05,.045),.35,coat=.6,bump=(40,.12));chip=m('chip',(.02,.02,.024),.28,.3);bat=m('bat',(.045,.05,.06),.38,.6)
glass=m('glass',(.9,.96,1),.0,0,1,1.45);lens=m('lens',(.02,.05,.14),.02,0,coat=1);cy=m('cy',(.05,.75,1),emit=7);orr=m('or',(1,.38,.08),emit=7);bgl=m('bgl',(.02,.05,.10),.08,.2,coat=1)
scr=bpy.data.materials.new('scr');scr.use_nodes=True;n=scr.node_tree;p=n.nodes['Principled BSDF'];ti_=n.nodes.new('ShaderNodeTexImage');ti_.image=bpy.data.images.load(os.path.abspath('w_screen.png'));n.links.new(ti_.outputs[0],p.inputs['Emission Color']);p.inputs['Base Color'].default_value=(0,0,0,1);p.inputs['Roughness'].default_value=.05
# phone lies in XZ plane, facing -Y ; layers part along Y
P=bpy.data.objects.new('P',None);bpy.context.collection.objects.link(P);LAY=[]
def layer(off,objs):
    e=bpy.data.objects.new('L',None);bpy.context.collection.objects.link(e);e.parent=P
    for o in objs:o.parent=e
    LAY.append((e,off))
def slab(w,h,t,r,mt,y=0,loc=(0,0)):
    c=bpy.data.curves.new('c','CURVE');c.dimensions='2D';sp=c.splines.new('POLY');pts=[]
    for cx,cz,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,1),(-w/2+r,-h/2+r,2),(w/2-r,-h/2+r,3)):
        for i in range(13):q=(a0+i/12)*math.pi/2;pts.append((cx+r*math.cos(q),cz+r*math.sin(q)))
    sp.points.add(len(pts)-1)
    for o,(a,b) in zip(sp.points,pts):o.co=(a,b,0,1)
    sp.use_cyclic_u=True;c.fill_mode='BOTH';be=min(.018,t*.35);c.extrude=t/2-be;c.bevel_depth=be;c.bevel_resolution=3;c.offset=-be
    o=bpy.data.objects.new('s',c);bpy.context.collection.objects.link(o);o.rotation_euler=(math.pi/2,0,0);o.location=(loc[0],y,loc[1]);c.materials.append(mt)
    bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.convert(target='MESH');return bpy.context.object
cz=(math.pi/2,0,0);C=lambda r,h,x,y,z,mt,v=48:cyl(r,h,(x,y,z),mt,min(.01,h*.3),v,cz)
W0,H0=1.5,3.16
# 1 cover glass, 2 display
layer(-2.3,[slab(W0-.03,H0-.03,.03,.2,glass,-.12)])
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,-.0995,0),rotation=cz);pl=bpy.context.object;pl.scale=(1.40,3.06,1);pl.data.materials.append(scr)
layer(-1.55,[slab(W0-.05,H0-.05,.03,.19,blk,-.082),pl,C(.035,.004,0,-.102,1.40,blk)])
# 3 graphite sheet with copper coil lines
layer(-.95,[slab(1.36,2.9,.02,.12,cop,-.055)]+[slab(1.0-.0*i,.03,.012,.006,steel,-.07,(0,-1.1+i*.2)) for i in range(12)])
# 4 frame: ring by boolean
fr=slab(W0,H0,.26,.22,ti);cu=slab(W0-.11,H0-.11,.5,.17,ti);q=fr.modifiers.new('b','BOOLEAN');q.object=cu;q.operation='DIFFERENCE';q.solver='EXACT';bpy.context.view_layer.objects.active=fr;bpy.ops.object.modifier_apply(modifier='b');bpy.data.objects.remove(cu)
layer(0,[fr,box((.03,.09,.34),(W0/2+.005,0,.55),ti,.012,3),box((.03,.09,.22),(-W0/2-.005,0,.75),ti,.012,3),box((.03,.09,.22),(-W0/2-.005,0,.45),ti,.012,3)]+[C(.035,.04,sx*.60,.0,sz*1.42,gold,20) for sx in(-1,1) for sz in(-1,1)])
# 5 board + chips
o=[slab(1.28,1.12,.03,.07,pcb,.02,(0,.86)),slab(1.28,.34,.03,.06,pcb,.02,(0,-1.33)),slab(.36,.36,.05,.02,chip,-.02,(-.32,.72)),slab(.30,.30,.012,.015,steel,-.05,(-.32,.72)),slab(.14,.14,.01,.01,orr,-.057,(-.32,.72)),slab(.26,.34,.045,.02,chip,-.018,(.12,.72)),slab(.24,.2,.045,.02,steel,-.018,(.44,.78)),slab(.2,.16,.04,.01,gold,-.015,(.44,.55))]
for i in range(150):
    x=Rn.uniform(-.6,.6);z=Rn.choice([Rn.uniform(.33,.52),Rn.uniform(.95,1.38),Rn.uniform(-1.47,-1.2)]);sz=Rn.choice([.018,.026,.036,.05]);o.append(box((sz*1.7,.022,sz),(x,-.005,z),Rn.choice([chip,gold,steel,cop,chip]),.003,1))
for i in range(16):o.append(box((.008,.004,.34),(-.58+i*.077,-.0,1.16),gold if i%4 else cy,0))
layer(.85,o)
# 6 battery, speaker, haptic
o=[slab(1.22,1.38,.09,.07,bat,.03,(0,-.42)),slab(1.1,.03,.01,.004,cy,-.02,(0,-.0)),slab(.7,.16,.01,.02,steel,-.02,(0,-.9)),slab(.42,.16,.08,.03,blk,.03,(-.4,-1.33)),slab(.30,.14,.07,.03,steel,.03,(.4,-1.33))]
layer(1.45,o)
# 7 wireless coil + magnets
o=[]
for i in range(9):
    bpy.ops.mesh.primitive_torus_add(major_radius=.24+i*.027,minor_radius=.0095,major_segments=96,minor_segments=10,location=(0,.075,-.3),rotation=cz);o.append(fin(bpy.context.object,cop))
for i in range(24):
    a=i/24*math.tau;o.append(box((.05,.02,.10),(.55*math.sin(a),.075,-.3+.55*math.cos(a)),steel,.005,2,(0,a,0)))
layer(2.05,o)
# 8 cameras
o=[];CM=[(-.38,1.18),(-.38,.66),(.12,.92)]
for x,z in CM:o+=[slab(.42,.42,.09,.09,steel,.07,(x,z)),C(.17,.12,x,.15,z,blk),C(.13,.13,x,.16,z,steel),C(.115,.135,x,.163,z,lens),C(.05,.137,x,.164,z,blk)]
layer(2.6,o)
# 9 back glass + lens rings
o=[slab(W0-.03,H0-.03,.03,.2,bgl,.125)]
for x,z in CM:
    bpy.ops.mesh.primitive_torus_add(major_radius=.215,minor_radius=.022,major_segments=80,minor_segments=14,location=(x,.15,z),rotation=cz);o+=[fin(bpy.context.object,ti),C(.205,.03,x,.145,z,blk),C(.15,.034,x,.147,z,lens),C(.07,.036,x,.148,z,blk)]
o.append(C(.05,.03,.12,.145,1.28,m('fl',(1,.9,.7),emit=1.5)))
layer(3.4,o)
# dark set
floor=m('floor',(.008,.01,.014),.14,bump=(2,.06));box((60,60,.1),(0,0,-4.3),floor,0)
for i in range(7):
    for sd in(-1,1):box((.04,.04,7),(sd*(3.6+i*.5),3.5+i*2.6-3,1.1),cy if sd<0 else orr,0)
world((.01,.016,.03),.6)
area((-4,-3,3),(0,0,0),(1.2,5),420,(.55,.8,1));area((4.2,-1,1),(0,0,0),(.8,5),380,(1,.62,.35));area((0,1,5),(0,0,0),(5,2),330,(.9,.95,1));area((0,6,1),(0,0,0),(4,3),260,(.4,.6,1));sw=area((0,-4,2),(0,0,0),(.4,5),150)
cam=camera();DUR=[3.2,2.4,2.4,2.4,4.0,3.6];ST=np.cumsum([0]+DUR);TOTAL=int(round(ST[-1]*FPS))
def explode(e,sp=1.0):
    for i,(o,off) in enumerate(LAY):q=min(1,max(0,e*1.35-.35*abs(off)/3.4));q=1-(1-q)**3;o.location.y=off*q*sp
def pose(rz,rx=0,z=0):P.rotation_euler=(rx,0,rz);P.location=(0,0,z)
def layerpos(i,p):bpy.context.view_layer.update();return LAY[i][0].matrix_world@Vector(p)
def frame(f):
    t=f/FPS;k=min(5,int(np.searchsorted(ST,t+1e-6,side='right')-1));x=(t-ST[k])/DUR[k];tt=t-ST[k];sw.location.x=-4+8*ease(x);fr.hide_render=k==1;sw.data.energy=420 if k==2 else 150;sw.data.size=1.6 if k==2 else .4;p.inputs['Emission Strength'].default_value=1.6
    if k==0: # the phone you are holding, then it bursts open
        q=ease((tt-.95)/.9);explode(max(0,(tt-.95)/1.1));pose(.35+.25*math.sin(tt*1.2)*(1-q)+.15*q,-1.12*q,.55*q);aim(cam,(0,-7.6+.6*min(1,tt)-6.6*q,.4+2.7*q),(0,0,0),40,5.6)
    elif k==1:explode(1);pose(.5);a=layerpos(4,(-.5+.75*ease(x),-.05,.80));aim(cam,a+Vector((-.5+.5*x,-1.5+.2*x,.55)),a,42,2.2)
    elif k==2:explode(1);pose(math.pi+.55-.35*x);a=layerpos(8,(-.13,.1,.92));aim(cam,a+Vector((.9-1.2*x,-3.4+.5*x,.5)),a,50,2.8)
    elif k==3:explode(1);pose(math.pi+.45-.3*x,.0);a=layerpos(6,(0,.08,-.3));aim(cam,a+Vector((-.9+1.3*x,-1.25,.35)),a,30,2.8)
    elif k==4:explode(1,1+.08*math.sin(tt));pose(-.9+1.6*x,-1.2,.55+.08*math.sin(tt));aim(cam,(0,-13.6+.8*x,3.6-1.6*x),(0,0,0),40,5.6)
    else: # snaps shut and lights up
        e=1-min(1,tt/.8)**2;explode(e);pose(.6*(1-ease(tt/1.2))+.10*math.sin(tt*.9),-1.2*(1-ease(tt/.95)),.05*math.sin(tt*1.5));p.inputs['Emission Strength'].default_value=.05+1.9*ease((tt-.85)/.3);aim(cam,(0,-12.8+4.6*ease(tt/1.2),2-1.7*ease(tt/1.2)),(0,0,0),40,5.6)
s.cycles.use_light_tree=False
run(frame,TOTAL,'phone')
