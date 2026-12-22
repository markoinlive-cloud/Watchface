import math, os
from PIL import Image, ImageDraw, ImageFont
R=(255,43,28); DIM=(110,16,10); ROOT="app/src/main/res"
os.makedirs(ROOT+"/drawable",exist_ok=True); os.makedirs(ROOT+"/raw",exist_ok=True)
S=4; N=450*S
FB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; FR="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def blank(): return Image.new("RGBA",(N,N),(0,0,0,0))
def P(r,a):
 t=math.radians(a); return (225*S+r*S*math.sin(t),225*S-r*S*math.cos(t))
def line(d,p1,p2,w,c):
 p1=(p1[0]*S,p1[1]*S); p2=(p2[0]*S,p2[1]*S); d.line((p1,p2),fill=c,width=int(w*S))
 q=w*S/2
 for x,y in (p1,p2): d.ellipse((x-q,y-q,x+q,y+q),fill=c)
def radial(d,a,r1,r2,w,c): line(d,P(r1,a),P(r2,a),w,c)
def font(size,bold=True): return ImageFont.truetype(FB if bold else FR,int(size*S))
def txt(d,xy,t,size,c,anchor="mm",bold=True): d.text((xy[0]*S,xy[1]*S),t,font=font(size,bold),fill=c,anchor=anchor)
def save(im,n): im.resize((450,450),Image.Resampling.LANCZOS).save(ROOT+"/drawable/"+n+".png")
# Main dial: red minute indices and four cardinal numerals
im=blank(); d=ImageDraw.Draw(im)
skip=set(range(55,60))|set(range(0,6))|set(range(25,36))|{15,45}
for i in range(60):
 if i in skip: continue
 major=i%5==0; radial(d,i*6,185 if major else 195,207,4.5 if major else 2.4,R+(255,) if major else (200,32,15,255))
for a,n in ((0,"12"),(90,"3"),(180,"6"),(270,"9")): txt(d,P(190,a),n,13,R+(255,))
# Compass ruler, center marker and cardinal points
for k in range(31):
 x=96+8*k; h=20 if k%5==0 else 12; alpha=max(70,int(255*(1-abs(x-216)/130)))
 line(d,(x,268-h),(x,268),2.2,(255,43,28,alpha))
d.polygon([(225*S,270*S),(219*S,281*S),(231*S,281*S)],fill=R+(255,))
for x,t in ((120,"W"),(225,"NW"),(330,"N")): txt(d,(x,302),t,14,R+(255,))
txt(d,(104,238),"315° NW",18,R+(255,),"ls"); txt(d,(346,238),"0°",18,(200,32,15,255),"rs")
save(im,"static_base")
# Rotating second-hand tick and its trail
for name,inner,width,col in (("tick_head",179,28,R),("tick_trail",193,14,R),("tick_amb",184,23,(200,32,15))):
 z=blank(); radial(ImageDraw.Draw(z),0,inner,207,width,col+(255,)); save(z,name)
# Overlay masks, progress tracks, and labels
ov=blank(); d=ImageDraw.Draw(ov); mask=Image.new("L",(N,N),0); md=ImageDraw.Draw(mask)
for a0,a1 in ((-33,33),(147,213)):
 md.pieslice((S,S,449*S,449*S),a0-90,a1-90,fill=255)
ri=180*S; md.ellipse((225*S-ri,225*S-ri,225*S+ri,225*S+ri),fill=0)
ov.paste((0,0,0,255),mask=mask); d=ImageDraw.Draw(ov)
def arc(a0,a1,r,w,c):
 ro=r+w/2; bb=((225-ro)*S,(225-ro)*S,(225+ro)*S,(225+ro)*S)
 d.arc(bb,a0-90,a1-90,fill=c+(255,),width=int(w*S))
 for a in (a0,a1):
  x,y=P(r,a); q=w*S/2; d.ellipse((x-q,y-q,x+q,y+q),fill=c+(255,))
for a0,a1 in ((-29,-2),(2,29),(182,209),(151,178)): arc(a0,a1,196,8,DIM)
pos={}
for k,a,label in (("temp",-15.5,"TEMP"),("steps",15.5,"KORACI"),("wind",195.5,"KM/H"),("bat",164.5,"BAT")):
 x,y=P(160,a); top=k in ("temp","steps"); txt(d,(x/S,y/S+(19 if top else 13)),label,10,(200,32,15,255))
 pos[k]=(x/S,(y/S-5 if top else y/S-11))
txt(d,(225,31),"12",13,R+(255,)); txt(d,(225,419),"6",13,R+(255,))
save(ov,"overlay")
# Ambient display
amb=blank(); ad=ImageDraw.Draw(amb)
for i in range(12): radial(ad,i*30,192,207,2,(74,10,6,255))
save(amb,"ambient_base")
# Preview
pv=Image.new("RGBA",(N,N),(0,0,0,255)); pv.alpha_composite(Image.open(ROOT+"/drawable/static_base.png").resize((N,N))); pv.alpha_composite(ov)
d=ImageDraw.Draw(pv); d.text((225*S,190*S),"10:09",font=font(100,False),fill=R+(255,),anchor="mm")
for k,v in (("temp","21°"),("steps","6840"),("wind","14"),("bat","82%")): txt(d,(pos[k][0],pos[k][1]+9)," "+v,22 if k!="steps" else 20,R+(255,))
pv.resize((450,450),Image.Resampling.LANCZOS).convert("RGB").save(ROOT+"/drawable/preview.png")
def parttext(x,y,w,h,size,tpl,expr):
 return f'<PartText x="{x}" y="{y}" width="{w}" height="{h}"><Text align="CENTER"><Font family="SYNC_TO_DEVICE" size="{size}" color="#FF2B1C" weight="BOLD"><Template>{tpl}<Parameter expression="{expr}"/></Template></Font></Text></PartText>'
def slot(i,name,label,x,y,w=90):
 return f'<ComplicationSlot slotId="{i}" name="{name}" displayName="{label}" supportedTypes="SHORT_TEXT" x="{x}" y="{y}" width="{w}" height="38"><DefaultProviderPolicy defaultSystemProvider="EMPTY" defaultSystemProviderType="SHORT_TEXT"/><BoundingBox x="0" y="0" width="{w}" height="38"/><Complication type="SHORT_TEXT">{parttext(0,4,w,30,22,"%s","[COMPLICATION.TEXT]")}</Complication></ComplicationSlot>'
def img(name): return f'<PartImage x="0" y="0" width="450" height="450"><Image resource="{name}"/></PartImage>'
def rot(name,expr): return f'<Group name="{name}" x="0" y="0" width="450" height="450" pivotX="0.5" pivotY="0.5"><Transform target="angle" value="{expr}"/>{img(name)}</Group>'
xml=f'''<?xml version="1.0" encoding="utf-8"?>
<WatchFace width="450" height="450"><Metadata key="CLOCK_TYPE" value="DIGITAL"/><Metadata key="PREVIEW_TIME" value="10:09:30"/><Scene backgroundColor="#FF000000">
<Group name="active" x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="0"/>{img("static_base")}
{''.join(f'<Group name="trail{i}" x="0" y="0" width="450" height="450" pivotX="0.5" pivotY="0.5" alpha="{int(255*(1-i*.09))}"><Transform target="angle" value="([SECOND]-{i})*6"/>{img("tick_trail")}</Group>' for i in range(8,0,-1))}
{rot("head","[SECOND]*6")}{img("overlay")}
<PartDraw x="0" y="0" width="450" height="450"><Arc name="steps_fill" centerX="225" centerY="225" width="408" height="408" startAngle="2" endAngle="29" direction="CLOCKWISE"><Transform target="endAngle" value="2+27*clamp([STEP_COUNT]/[STEP_GOAL],0,1)"/><Stroke thickness="8" color="#FF2B1C" cap="ROUND"/></Arc><Arc name="bat_fill" centerX="225" centerY="225" width="408" height="408" startAngle="178" endAngle="151" direction="COUNTER_CLOCKWISE"><Transform target="endAngle" value="178-27*[BATTERY_PERCENT]/100"/><Stroke thickness="8" color="#FF2B1C" cap="ROUND"/></Arc></PartDraw>
<DigitalClock x="0" y="112" width="450" height="125"><TimeText x="0" y="0" width="450" height="125" format="HH:mm" hourFormat="SYNC_TO_DEVICE" align="CENTER"><Font family="SYNC_TO_DEVICE" size="100" color="#FF2B1C" weight="NORMAL"/></TimeText></DigitalClock>
{parttext(180,59,90,30,20,"%d","[STEP_COUNT]")}{parttext(180,370,90,30,22,"%d%%","[BATTERY_PERCENT]")}
{slot(0,"TEMP","Temperatura",135,55)}{slot(1,"WIND","Vjetar",135,370)}
{slot(2,"COMPASS","Kompas – smjer",150,239,150)}
</Group>
<Group name="ambient" x="0" y="0" width="450" height="450" alpha="0"><Variant mode="AMBIENT" target="alpha" value="255"/>{img("ambient_base")}{rot("minute","[MINUTE]*6")}
<DigitalClock x="0" y="112" width="450" height="125"><TimeText x="0" y="0" width="450" height="125" format="HH:mm" hourFormat="SYNC_TO_DEVICE" align="CENTER"><Font family="SYNC_TO_DEVICE" size="100" color="#8A1008" weight="NORMAL"/></TimeText></DigitalClock></Group>
</Scene></WatchFace>'''
open(ROOT+"/raw/watchface.xml","w",encoding="utf-8").write(xml)
print("Generated original Ultra Red dial, complications, and ambient resources")
