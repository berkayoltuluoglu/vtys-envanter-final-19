from pathlib import Path
import json,html,xml.etree.ElementTree as ET
OUT=Path(__file__).resolve().parents[1]
schema=json.loads((OUT/'sonuclar/schema.json').read_text())
tables={}
for row in schema[0]['rows']:
 tables.setdefault(row[0],[]).append(row)
fks=schema[1]['rows']
positions={
 'app_users':(30,55),'teams':(1050,55),'team_assignments':(540,55),
 'inventory_units':(30,340),'inventory_categories':(30,630),
 'inventory_catalog_items':(540,380),'inventory_accounts':(1050,340),
 'inventory_technical_specs':(30,1050),'inventory_item_nodes':(540,1050),
 'inventory_stock_balances':(1050,760),'inventory_locations':(1560,630),
 'inventory_stock_movements':(1560,1110),'inventory_stock_movement_lines':(1050,1360)}
width=470
def lines(name):
 result=[]
 for row in tables[name]:
  _,_,col,typ,length,prec,scale,nullable,pk=row
  fk=any(x[0]==name and x[1]==col for x in fks)
  if typ=='nvarchar':typ+=f'({length//2})'
  elif typ=='decimal':typ+=f'({prec},{scale})'
  result.append(f'{"PK " if pk else "FK " if fk else "   "}{col}: {typ}{" ?" if nullable else ""}')
 return result
def height(name):return 58+len(lines(name))*27
parts=['<svg xmlns="http://www.w3.org/2000/svg" width="2070" height="1810" viewBox="0 0 2070 1810">',
 '<rect width="2070" height="1810" fill="white"/>',
 '<defs><marker id="many" markerWidth="15" markerHeight="15" refX="14" refY="7" orient="auto"><path d="M0,7 L14,0 M0,7 L14,7 M0,7 L14,14" stroke="#55728c" fill="none" stroke-width="1.5"/></marker><marker id="one" markerWidth="12" markerHeight="12" refX="2" refY="6" orient="auto"><path d="M3,0 V12 M7,0 V12" stroke="#55728c" fill="none" stroke-width="1.5"/></marker></defs>']
for n,(child,col,parent,pcol) in enumerate(fks):
 cx,cy=positions[child];px,py=positions[parent]
 if child==parent:
  xx=cx+width-30;yy=cy+20
  parts.append(f'<path d="M{xx},{yy} C{xx+110},{yy-110} {xx-110},{yy-110} {xx-90},{yy}" fill="none" stroke="#6d8298" stroke-width="2" marker-end="url(#many)"/>')
 else:
  if px<cx:sx,ex=px+width,cx
  elif px>cx:sx,ex=px,cx+width
  else:sx,ex=px+width/2,cx+width/2
  sy=py+height(parent)/2;ey=cy+height(child)/2
  end_marker='one' if child=='inventory_technical_specs' else 'many'
  parts.append(f'<path d="M{sx},{sy} C{(sx+ex)/2},{sy} {(sx+ex)/2},{ey} {ex},{ey}" stroke="#7a91a7" stroke-width="2" fill="none" marker-start="url(#one)" marker-end="url(#{end_marker})"/>')
  if child=='inventory_technical_specs':
   parts.append(f'<text x="{ex+10}" y="{ey-15}" font-family="Arial" font-size="21" fill="#38536d">0..1</text>')
for name,(x,y) in positions.items():
 h=height(name)
 parts += [f'<rect x="{x}" y="{y}" width="{width}" height="{h}" rx="9" fill="#fff" stroke="#6e8499" stroke-width="2"/>',f'<path d="M{x+9},{y} H{x+width-9} Q{x+width},{y} {x+width},{y+9} V{y+43} H{x} V{y+9} Q{x},{y} {x+9},{y}" fill="#15364b"/>',f'<text x="{x+13}" y="{y+29}" fill="white" font-family="DejaVu Sans, sans-serif" font-size="21" font-weight="bold">{html.escape(name)}</text>']
 for j,line in enumerate(lines(name)):
  parts.append(f'<text x="{x+12}" y="{y+67+j*27}" fill="#18334c" font-family="DejaVu Sans Mono,monospace" font-size="18">{html.escape(line)}</text>')
parts+=['<text x="30" y="1785" font-family="DejaVu Sans,sans-serif" font-size="21" fill="#38536d">İHA Marmara · Grup 19 · 13 tablo · PK: birincil anahtar / FK: yabancı anahtar / ?: NULL olabilir</text>','</svg>']
(OUT/'gorseller/ER_tam_sema.svg').write_text('\n'.join(parts))

# diagrams.net tarafından açılabilen, her tabloyu ve FK'yi içeren düzenlenebilir ER.
root=ET.Element('mxfile',host='app.diagrams.net',type='device')
diagram=ET.SubElement(root,'diagram',name='Envanter Final 19',id='final19')
model=ET.SubElement(diagram,'mxGraphModel',dx='2070',dy='1810',grid='1',gridSize='10',page='1',pageWidth='2200',pageHeight='1900')
r=ET.SubElement(model,'root');ET.SubElement(r,'mxCell',id='0');ET.SubElement(r,'mxCell',id='1',parent='0')
for name,(x,y) in positions.items():
 value='<b>'+name+'</b><hr>'+'<br>'.join(html.escape(l) for l in lines(name))
 c=ET.SubElement(r,'mxCell',id=name,value=value,style='rounded=1;whiteSpace=wrap;html=1;align=left;verticalAlign=top;spacing=12;fillColor=#ffffff;strokeColor=#15364b;fontFamily=Helvetica;fontSize=17;',vertex='1',parent='1')
 ET.SubElement(c,'mxGeometry',x=str(x),y=str(y),width=str(width),height=str(height(name)),attrib={'as':'geometry'})
for n,(child,col,parent,pcol) in enumerate(fks):
 one_to_one=child=='inventory_technical_specs'
 c=ET.SubElement(r,'mxCell',id=f'e{n}',value=col,style='edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;startArrow=ERone;endArrow='+('ERzeroToOne' if one_to_one else 'ERmany')+';fontSize=13;strokeColor=#668099;',edge='1',parent='1',source=parent,target=child)
 ET.SubElement(c,'mxGeometry',relative='1',attrib={'as':'geometry'})
(OUT/'gorseller/ER_duzenlenebilir.drawio').write_bytes(ET.tostring(root,encoding='utf-8',xml_declaration=True))

# Rapor için iki okunabilir, ayrıntı yerine ilişkileri öne çıkaran ER paneli.
panels=[('ER_01_stok', ['app_users','team_assignments','teams','inventory_accounts','inventory_stock_balances','inventory_locations','inventory_catalog_items','inventory_units','inventory_categories']),('ER_02_hareket_agac',['inventory_catalog_items','inventory_item_nodes','inventory_technical_specs','inventory_stock_movement_lines','inventory_stock_movements','inventory_accounts','inventory_locations'])]
for file,names in panels:
 pos={n:(40+(i%3)*450,90+(i//3)*310) for i,n in enumerate(names)}
 w,h=1390,1100 if len(names)>6 else 800
 p=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"><rect width="100%" height="100%" fill="white"/>', '<text x="40" y="42" font-family="Arial" font-size="27" font-weight="bold" fill="#15364b">'+('Üyelik, katalog ve fiziksel stok' if '01' in file else 'Hareket belgeleri, malzeme ağacı ve teknik özellikler')+'</text>']
 for child,col,parent,pcol in fks:
  if child not in pos or parent not in pos:continue
  x,y=pos[parent];xx,yy=pos[child]
  if child==parent:
   p.append(f'<path d="M{x+330},{y+5} C{x+440},{y-80} {x+50},{y-80} {x+80},{y+5}" fill="none" stroke="#7b91a6" stroke-width="3"/>')
  else:
   sx=x+190;sy=y+95;ex=xx+190;ey=yy+95
   p.append(f'<path d="M{sx},{sy} L{ex},{ey}" fill="none" stroke="#869cb0" stroke-width="3"/>')
   mx,my=(sx+ex)/2,(sy+ey)/2
   p.append(f'<rect x="{mx-23}" y="{my-13}" width="46" height="26" fill="white"/><text x="{mx}" y="{my+7}" text-anchor="middle" font-family="Arial" font-size="20" fill="#15364b">'+('1:0..1' if child=='inventory_technical_specs' else '1:N')+'</text>')
 for name,(x,y) in pos.items():
  p += [f'<rect x="{x}" y="{y}" width="390" height="190" rx="10" fill="#f3f7fa" stroke="#15364b" stroke-width="3"/>']
  display=name.replace('inventory_','').replace('_',' ')
  p.append(f'<text x="{x+16}" y="{y+35}" font-family="Arial" font-weight="bold" font-size="25" fill="#15364b">{html.escape(display)}</text>')
  keys=[row[2] for row in tables[name] if row[-1]]+[col for c,col,pa,pc in fks if c==name]
  if not keys: keys=['id']
  for j,key in enumerate(keys[:4]):
   p.append(f'<text x="{x+16}" y="{y+76+j*27}" font-family="Arial" font-size="23" fill="#35546a">{html.escape(key)}</text>')
 p.append(f'<text x="40" y="{h-30}" font-family="Arial" font-size="21" fill="#38536d">inventory_ öneki kutularda kısaltılmıştır. Tam adlar, tüm sütunlar ve FK uçları ER_tam_sema.svg / .drawio ekindedir.</text></svg>')
 (OUT/'gorseller'/f'{file}.svg').write_text('\n'.join(p))
print('ER SVG and editable diagrams.net files generated.')
