from PIL import Image, ImageDraw, ImageFont
import math, os
R=(255,43,28); DIM=(110,16,10); ROOT="app/src/main/res"
os.makedirs(ROOT+"/drawable",exist_ok=True); os.makedirs(ROOT+"/raw",exist_ok=True)
S=4; N=450*S
def blank(): return Image.new("RGBA",(N,N),(0,0,0,0))
def pt(r,a): 
 t=math.radians(a); return (225*S+r*S*math.sin(t),225*S-r*S*math.cos(t))
def ray(d,a,r1,r2,w,c):
 p1=pt(r1,a);p2=pt(r2,a);d.line((p1,p2),fill=c,width=int(w*S))
 for x,y in (p1,p2):
  q=w*S/2;d.ellipse((x-q,y-q,x+q,y+q),fill=c)
def save(im,n): im.resize((450,450),Image.Resampling.LANCZOS).save(ROOT+"/drawable/"+n+".png")
# Main red instrument dial
im=blank();d=ImageDraw.Draw(im)
skip=set(range(55,60))|set(range(0,6))|set(range(25,36))
for i in range(60):
 if i in skip: continue
 major=i%5==0; ray(d,i*6,181 if major else 190,207,5 if major else 2.5,R+(255,))
for k in range(31):
 x=(96+8*k)*S; d.line((x,248*S,x,(268-(19 if k%5==0 else 11))*S),fill=R+(210,),width=2*S)
d.polygon([(225*S,270*S),(219*S,281*S),(231*S,281*S)],fill=R+(255,))
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",18*S)
for x,t in ((120,"W"),(225,"NW"),(330,"N")): d.text((x*S,294*S),t,font=font,fill=R+(255,),anchor="mm")
save(im,"static_base")
for name,inner,width,col in (("tick_head",179,28,R),("tick_trail",193,14,R),("tick_amb",184,23,(200,32,15))):
 z=blank();ray(ImageDraw.Draw(z),0,inner,207,width,col+(255,));save(z,name)
# Black masks + labels
z=blank();d=ImageDraw.Draw(z)
for a0,a1 in ((-33,33),(147,213)):
 d.pieslice((1*S,1*S,449*S,449*S),a0-90,a1-90,fill=(0,0,0,255))
d.ellipse((45*S,45*S,405*S,405*S),fill=(0,0,0,0))
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",10*S)
for a,t in ((-15,"TEMP"),(15,"KORACI"),(195,"KM/H"),(165,"BAT")):
 x,y=pt(160,a);d.text((x,y+8*S),t,font=font,fill=(200,32,15,255),anchor="mm")
save(z,"overlay")
z=blank();d=ImageDraw.Draw(z)
for i in range(12):ray(d,i*30,192,207,2,(74,10,6)+(255,))
save(z,"ambient_base")
# Store a useful preview
pv=Image.new("RGBA",(N,N),(0,0,0,255));pv.alpha_composite(Image.open(ROOT+"/drawable/static_base.png").resize((N,N)));pv.alpha_composite(z)
d=ImageDraw.Draw(pv);f=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",100*S);d.text((225*S,190*S),"10:09",font=f,fill=R+(255,),anchor="mm")
pv.resize((450,450),Image.Resampling.LANCZOS).convert("RGB").save(ROOT+"/drawable/preview.png")
xml='''<?xml version="1.0" encoding="utf-8"?>
<WatchFace width="450" height="450"><Metadata key="CLOCK_TYPE" value="DIGITAL"/><Metadata key="PREVIEW_TIME" value="10:09:30"/><Scene backgroundColor="#FF000000">
<Group name="active" x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="0"/>
<PartImage x="0" y="0" width="450" height="450"><Image resource="static_base"/></PartImage>
<Group name="second" x="0" y="0" width="450" height="450" pivotX="0.5" pivotY="0.5"><Transform target="angle" value="[SECOND]*6"/><PartImage x="0" y="0" width="450" height="450"><Image resource="tick_head"/></PartImage></Group>
<PartImage x="0" y="0" width="450" height="450"><Image resource="overlay"/></PartImage>
<DigitalClock x="0" y="112" width="450" height="125"><TimeText x="0" y="0" width="450" height="125" format="HH:mm" hourFormat="SYNC_TO_DEVICE" align="CENTER"><Font family="SYNC_TO_DEVICE" size="100" color="#FF2B1C" weight="NORMAL"/></TimeText></DigitalClock>
<PartText x="180" y="60" width="90" height="30"><Text align="CENTER"><Font family="SYNC_TO_DEVICE" size="20" color="#FF2B1C"><Template>%d<Parameter expression="[STEP_COUNT]"/></Template></Font></Text></PartText>
<PartText x="180" y="370" width="90" height="30"><Text align="CENTER"><Font family="SYNC_TO_DEVICE" size="22" color="#FF2B1C"><Template>%d%%<Parameter expression="[BATTERY_PERCENT]"/></Template></Font></Text></PartText>
<ComplicationSlot slotId="0" name="TEMP" displayName="Temperatura" supportedTypes="SHORT_TEXT" x="135" y="55" width="90" height="38"><DefaultProviderPolicy defaultSystemProvider="EMPTY" defaultSystemProviderType="SHORT_TEXT"/><BoundingBox x="0" y="0" width="90" height="38"/><Complication type="SHORT_TEXT"><PartText x="0" y="4" width="90" height="30"><Text align="CENTER"><Font family="SYNC_TO_DEVICE" size="22" color="#FF2B1C"><Template>%s<Parameter expression="[COMPLICATION.TEXT]"/></Template></Font></Text></PartText></Complication></ComplicationSlot>
<ComplicationSlot slotId="1" name="WIND" displayName="Vjetar" supportedTypes="SHORT_TEXT" x="135" y="370" width="90" height="38"><DefaultProviderPolicy defaultSystemProvider="EMPTY" defaultSystemProviderType="SHORT_TEXT"/><BoundingBox x="0" y="0" width="90" height="38"/><Complication type="SHORT_TEXT"><PartText x="0" y="4" width="90" height="30"><Text align="CENTER"><Font family="SYNC_TO_DEVICE" size="22" color="#FF2B1C"><Template>%s<Parameter expression="[COMPLICATION.TEXT]"/></Template></Font></Text></PartText></Complication></ComplicationSlot>
</Group><Group name="ambient" x="0" y="0" width="450" height="450" alpha="0"><Variant mode="AMBIENT" target="alpha" value="255"/><PartImage x="0" y="0" width="450" height="450"><Image resource="ambient_base"/></PartImage><DigitalClock x="0" y="112" width="450" height="125"><TimeText x="0" y="0" width="450" height="125" format="HH:mm" hourFormat="SYNC_TO_DEVICE" align="CENTER"><Font family="SYNC_TO_DEVICE" size="100" color="#8A1008"/></TimeText></DigitalClock></Group>
</Scene></WatchFace>'''
open(ROOT+"/raw/watchface.xml","w").write(xml)
print("Generated Ultra Red PNG assets and watchface.xml")
