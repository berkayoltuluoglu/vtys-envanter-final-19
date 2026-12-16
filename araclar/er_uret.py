"""SQL Server katalog çıktısından SVG, PDF, PNG ve düzenlenebilir ER üretir."""
import json
from pathlib import Path
from html import escape
import xml.etree.ElementTree as ET
import cairosvg

root=Path(__file__).resolve().parents[1]
out=root/'gorseller'
schema=json.loads((root/'sonuclar/schema.json').read_text())
names={
 'u':('app_users','Üye'), 'a':('team_assignments','Takım üyeliği'),
 't':('teams','Takım'), 'h':('accounts','Envanter hesabı'),
 'k':('categories','Kategori'), 'i':('catalog_items','Malzeme kartı'),
 'b':('stock_balances','Stok bakiyesi'), 'l':('locations','Konum'),
 'e':('units','Ölçü birimi'), 's':('technical_specs','Teknik özellik'),
 'n':('item_nodes','Malzeme ağacı'), 'r':('stock_movement_lines','Hareket satırı'),
 'm':('stock_movements','Hareket belgesi')}
def full(k):
 name=names[k][0]
 return name if k in 'uat' else 'inventory_'+name
rows={k:[r for r in schema[0]['rows'] if r[0]==full(k)] for k in names}
fk={(r[0],r[1]):r[2] for r in schema[1]['rows']}
assert len(fk)==19 and all(rows.values())
navy='#102D40';ocean='#086E6A';blue='#285898';rust='#95421D';paper='#F6F8FA'
def accent(k):return blue if k in 'uath' else rust if k in 'rm' else ocean
def typ(r):
 t=r[3]
 if t=='nvarchar':return f'nvarchar({r[4]//2})'
 if t=='decimal':return f'decimal({r[5]},{r[6]})'
 return t+'(0)' if t=='datetime2' else t
mx=ET.Element('mxfile',host='app.diagrams.net',type='device')
def render(file,title,sub,W,H,layout,edges,small=False):
 svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
 def rect(x,y,w,h,color,line='none',radius=0):
  svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" rx="{radius}" stroke="{line}" stroke-width="1.6"/>')
 def text(x,y,line,size=18,color=navy,bold=False,anchor='start',mono=False):
  font='DejaVu Sans Mono' if mono else 'DejaVu Sans'
  svg.append(f'<text font-family="{font}" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}" text-anchor="{anchor}" x="{x}" y="{y}">{escape(line)}</text>')
 def line(pts,c='#718594',w=2.6):
  svg.append('<polyline fill="none" stroke="'+c+'" stroke-linejoin="round" stroke-width="'+str(w)+'" points="'+' '.join(f'{x},{y}' for x,y in pts)+'"/>')
 rect(0,0,W,H,paper)
 text(48,59,title,35,navy,True);text(49,99,sub,21,'#435E70')
 line([(48,125),(W-48,125)],'#C6D4DD',1.5)
 dia=ET.SubElement(mx,'diagram',name=title,id=file)
 model=ET.SubElement(dia,'mxGraphModel',pageWidth=str(W),pageHeight=str(H),grid='1',page='1')
 tree=ET.SubElement(model,'root')
 ET.SubElement(tree,'mxCell',id='0');ET.SubElement(tree,'mxCell',id='1',parent='0')
 def cell(id,v,x,y,w,h,style):
  el=ET.SubElement(tree,'mxCell',id=id,value=v,style=style,vertex='1',parent='1')
  ET.SubElement(el,'mxGeometry',{'as':'geometry','x':str(x),'y':str(y),'width':str(w),'height':str(h)})
 cell('title',title,45,20,W-80,55,'text;align=left;fontStyle=1;fontSize=35;')
 cell('sub',sub,45,74,W-80,38,'text;align=left;fontSize=21;')
 boxes={}
 for k,(x,y) in layout.items():
  width=340 if small else 410
  height=140 if small else 96+30*len(rows[k])
  boxes[k]=(x,y,width,height)
 def pt(k,side,f):
  x,y,w,h=boxes[k]
  return {'L':(x,y+round(h*f)),'R':(x+w,y+round(h*f)),'T':(x+round(w*f),y),'B':(x+round(w*f),y+h)}[side]
 for k,(x,y,w,h) in boxes.items():
  col=accent(k)
  rect(x,y,w,h,'white','#B4C9D2',12)
  rect(x+1,y+13,6,h-26,col)
  text(x+22,y+37,names[k][1],26 if small else 25,col,True)
  if small:
   text(x+22,y+72,names[k][0],17,navy,mono=True)
   detail={'u':'Ad, e-posta','a':'Üye, takım, görev','t':'Ad, aktiflik','h':'Kulüp veya takım','b':'Stok, ayrılan miktar','l':'Raf, dolap, üst konum','i':'Kod, ad, alt eşik','k':'Ad, üst kategori','e':'Kod, simge','s':'Gerilim, kütle, güç','n':'Üst parça, miktar','r':'Malzeme, miktar','m':'Belge no, tarih'}[k]
   text(x+22,y+113,detail,20,'#425D70')
   body=names[k][0]+'<br>'+detail
  else:
   text(x+22,y+66,full(k),16.6,navy,mono=True)
   line([(x+20,y+81),(x+w-16,y+81)],'#DDE5EA',1.5)
   info=[]
   for j,r in enumerate(rows[k]):
    field=r[2];key=('PK' if r[8] else '')+('FK' if (full(k),field) in fk else '')
    if key=='PKFK':key='PK/FK'
    yy=y+105+30*j
    if j%2==1:rect(x+13,yy-21,w-24,28,'#F2F6F8')
    text(x+17,yy,key,12.4,col,True)
    text(x+66,yy,field,16.4,navy,mono=True)
    text(x+w-14,yy,typ(r)+(' ?' if r[7] else ''),14.3,'#486175',anchor='end')
    info.append(f'{key} {field}  {typ(r)}'+(' ?' if r[7] else ''))
   body=full(k)+'<hr>'+'<br>'.join(info)
  cell(k,'<b>'+names[k][1]+'</b><br>'+body,x,y,w,h,f'html=1;rounded=1;arcSize=7;align=left;verticalAlign=middle;spacing=13;fontSize=18;fillColor=#ffffff;strokeColor={col};fontColor={navy};')
 used=set()
 for num,(parent,child,key,start,end,bends) in enumerate(edges):
  fields=key.split(',')
  for f in fields:
   assert fk[full(child),f]==full(parent),(child,f)
   used.add((full(child),f))
  first=pt(parent,*start);last=pt(child,*end)
  pts=[first]+bends+[last]
  assert all(a[0]==b[0] or a[1]==b[1] for a,b in zip(pts,pts[1:])),(parent,child,pts)
  for a,b in zip(pts,pts[1:]):
   for other,(x,y,w,h) in boxes.items():
    assert not (min(a[0],b[0])<x+w and max(a[0],b[0])>x and min(a[1],b[1])<y+h and max(a[1],b[1])>y),(other,pts)
  line(pts)
  nullable=next(r[7] for r in rows[child] if r[2]==fields[0])
  left='0..1' if nullable else '1'
  right='0..1' if child=='s' else 'N'
  for (xx,yy),side,txt in [(first,start[0],left),(last,end[0],right)]:
   dx,dy={'L':(-31,0),'R':(31,0),'T':(0,-23),'B':(0,23)}[side]
   if side in 'LR' and (parent==child or abs(xx-W)<160 or xx<100):
    dy=-16 if txt!='N' else 16
    dx=dx*0.83
   xx+=dx;yy+=dy
   rect(xx-18,yy-12,36,24,paper)
   text(xx,yy+6,txt,17 if small else 16,navy,True,'middle')
  if not small and child=='m':
   label='Kaynak' if key.startswith('source') else 'Hedef'
   xx=pts[1][0] if parent=='h' else first[0]
   yy=935 if parent=='l' else (878 if label=='Kaynak' else 967)
   if parent=='l':
    rect(xx-39,yy-15,78,29,paper)
    text(xx,yy+5,label,16,navy,True,'middle')
   else:
    svg.append(f'<g transform="translate({xx} {yy}) rotate(-90)">')
    rect(-40,-14,80,28,paper)
    text(0,5,label,16,navy,True,'middle')
    svg.append('</g>')
  def rel(p,k):
   x,y,w,h=boxes[k]
   return (p[0]-x)/w,(p[1]-y)/h
  sx,sy=rel(first,parent);tx,ty=rel(last,child)
  style=f'edgeStyle=none;rounded=0;html=1;exitX={sx};exitY={sy};entryX={tx};entryY={ty};startArrow={"ERzeroToOne" if nullable else "ERone"};endArrow={"ERzeroToOne" if child=="s" else "ERzeroToMany"};strokeWidth=2;strokeColor=#718594;'
  edge=ET.SubElement(tree,'mxCell',id='edge'+str(num),style=style,edge='1',parent='1',source=parent,target=child)
  geo=ET.SubElement(edge,'mxGeometry',{'as':'geometry','relative':'1'})
  if bends:
   arr=ET.SubElement(geo,'Array',{'as':'points'})
   for xx,yy in bends:ET.SubElement(arr,'mxPoint',x=str(xx),y=str(yy))
 if not small:assert used==set(fk)
 line([(48,H-77),(W-48,H-77)],'#C6D4DD',1.5)
 text(48,H-33,'1 = Tek kayıt     •     N = Sıfır veya daha çok kayıt     •     0..1 = En fazla bir kayıt',19,navy,True)
 if not small:text(W-48,H-33,'PK = Birincil anahtar    •    FK = Yabancı anahtar    •    ? = Boş olabilir',19,navy,anchor='end')
 svg.append('</svg>')
 data='\n'.join(svg).encode()
 (out/(file+'.svg')).write_bytes(data)
 cairosvg.svg2png(bytestring=data,write_to=str(out/(file+'.png')),scale=1.6)
 cairosvg.svg2pdf(bytestring=data,write_to=str(out/(file+'.pdf')))

def edge(a,b,f,side='RL',u=.5,v=.5,bends=()):
 return (a,b,f,(side[0],u),(side[1],v),list(bends))
def loop(k,x,y,key='parent_id',right=True):
 return edge(k,k,key,'RR' if right else 'LL',.25,.75,[(x,y[0]),(x,y[1])])

layout={'u':95,'a':625,'t':1155,'h':1685,'k':95,'i':625,'b':1155,'l':1685,'e':95,'s':625,'n':95,'r':1155,'m':1685}
Y=dict(u=180,a=180,t=180,h=180,k=540,i=540,b=540,l=540,e=858,s=1080,n=1176,r=1080,m=1080)
def at(k,y):return (y-Y[k])/(96+30*len(rows[k]))
def across(a,b,key,y,sides='RL'):return edge(a,b,key,sides,at(a,y),at(b,y))
render('ER_tam_sema','İHA Marmara   /   Envanter veri modeli',
 '13 tablo ve 19 yabancı anahtar   •   Hareket belgesinde kaynak ve hedef için ayrı hesap ve konum bağlantıları bulunur.',
 2240,1570,{k:(x,Y[k]) for k,x in layout.items()},[
 across('u','a','user_id',292),across('t','a','team_id',292,'LR'),across('t','h','team_id',292),
 across('k','i','category_id',645),loop('k',32,(594,702),right=False),
 edge('e','i','base_unit_id','RL',.5,at('i',752),[(565,966),(565,752)]),
 edge('i','n','catalog_item_id','BL',.20,.5,[(707,902),(593,902),(593,1123),(47,1123),(47,1299)]),
 loop('n',554,(1238,1360),'parent_node_id'),
 edge('i','s','catalog_item_id','BT',.64,.64),
 across('i','b','catalog_item_id',666),across('l','b','location_id',666,'LR'),
 edge('h','b','account_id','BT',.25,.65,[(1787,479),(1421,479)]),
 loop('l',2143,(602,724)),
 edge('l','m','source_location_id','BT',.30,.30),edge('l','m','target_location_id','BT',.67,.67),
 edge('h','m','source_account_id','RR',at('h',359),at('m',1190),[(2171,359),(2171,1190)]),
 edge('h','m','target_account_id','RR',at('h',266),at('m',1300),[(2204,266),(2204,1300)]),
 edge('i','r','catalog_item_id','RT',at('i',784),.5,[(1090,784),(1090,960),(1360,960)]),
 across('m','r','movement_id',1230,'LR')])
render('ER_01_stok','Üyelik ve stok','Her stok kaydı bir malzemeyi bir hesaba ve bir konuma bağlar.',1370,930,
 dict(u=(55,173),a=(515,173),t=(975,173),i=(55,426),b=(515,426),h=(975,426),l=(515,675)),[
 edge('u','a','user_id'),edge('t','a','team_id','LR'),edge('t','h','team_id','BT'),edge('h','b','account_id','LR'),
 edge('i','b','catalog_item_id'),edge('l','b','location_id','TB'),loop('l',914,(710,780))],True)
render('ER_02_hareket_agac','Malzeme ve hareket geçmişi','Her belge, aktarılan malzemeyi ve miktarını satırlarında tutar.',1370,930,
 dict(k=(55,173),e=(515,173),s=(975,173),n=(55,426),i=(515,426),r=(975,426),m=(975,675)),[
 edge('k','i','category_id','BT',.5,.19,[(225,365),(580,365)]),loop('k',12,(208,278),right=False),
 edge('e','i','base_unit_id','BT'),edge('i','s','catalog_item_id','TB',.81,.5,[(790,365),(1145,365)]),
 edge('i','n','catalog_item_id','LR'),loop('n',12,(461,531),'parent_node_id',False),
 edge('i','r','catalog_item_id'),edge('m','r','movement_id','TB')],True)
(out/'ER_duzenlenebilir.drawio').write_bytes(ET.tostring(mx,encoding='utf-8',xml_declaration=True))
