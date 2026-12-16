"""Yalnızca yerel bilgisayarda çalışan ders uygulaması."""
import argparse
import json
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from decimal import Decimal, InvalidOperation
from db import execute, DB_NAME

HERE = Path(__file__).parent
QUERIES = json.loads((HERE/'sorgular.json').read_text())
ASSETS = {'/': ('index.html', 'text/html'), '/envanter.css': ('envanter.css', 'text/css'),
          '/envanter.js': ('envanter.js', 'text/javascript')}
INVENTORY_SQL = """
SELECT id, parent_id, code, name FROM dbo.inventory_locations ORDER BY id;
SELECT i.item_code, i.name, c.name, u.symbol, i.minimum_stock
FROM dbo.inventory_catalog_items i
JOIN dbo.inventory_categories c ON c.id=i.category_id
JOIN dbo.inventory_units u ON u.id=i.base_unit_id
ORDER BY i.id;
SELECT * FROM dbo.vw_KullanilabilirStok ORDER BY BakiyeId;
SELECT m.document_no, m.occurred_at, m.movement_type, i.item_code, i.name,
       src.name, dst.name, ml.quantity, u.symbol
FROM dbo.inventory_stock_movements m
JOIN dbo.inventory_stock_movement_lines ml ON ml.movement_id=m.id
JOIN dbo.inventory_catalog_items i ON i.id=ml.catalog_item_id
JOIN dbo.inventory_units u ON u.id=i.base_unit_id
LEFT JOIN dbo.inventory_locations src ON src.id=m.source_location_id
LEFT JOIN dbo.inventory_locations dst ON dst.id=m.target_location_id
ORDER BY m.occurred_at DESC, m.id DESC, ml.line_no;
"""
TREE_SQL = """WITH Agac AS (
 SELECT id,parent_node_id,catalog_item_id,quantity_per_parent,0 AS Derinlik,
 CAST('/'+RIGHT('000'+CAST(id AS VARCHAR(10)),3)+'/' AS VARCHAR(1000)) AS Yol
 FROM dbo.inventory_item_nodes WHERE parent_node_id IS NULL
 UNION ALL
 SELECT n.id,n.parent_node_id,n.catalog_item_id,n.quantity_per_parent,a.Derinlik+1,
 CAST(a.Yol+RIGHT('000'+CAST(n.id AS VARCHAR(10)),3)+'/' AS VARCHAR(1000))
 FROM dbo.inventory_item_nodes n JOIN Agac a ON a.id=n.parent_node_id)
SELECT a.Derinlik,a.id AS Dugum,i.item_code AS Kod,i.name AS Malzeme,
 a.quantity_per_parent AS UstBasinaMiktar
FROM Agac a JOIN dbo.inventory_catalog_items i ON i.id=a.catalog_item_id
ORDER BY a.Yol OPTION(MAXRECURSION 100);"""

class Handler(BaseHTTPRequestHandler):
    def send_json(self, data, status=200):
        blob=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Content-Length',str(len(blob)))
        self.send_header('Cache-Control','no-store')
        self.end_headers(); self.wfile.write(blob)

    def do_GET(self):
        url=urlparse(self.path)
        try:
            if url.path in ASSETS:
                filename, mime = ASSETS[url.path]
                blob=(HERE/filename).read_bytes()
                self.send_response(200)
                self.send_header('Content-Type',mime+'; charset=utf-8')
                self.send_header('Cache-Control','no-store')
                self.send_header('Content-Length',str(len(blob)))
                self.end_headers(); self.wfile.write(blob)
            elif url.path=='/api/inventory':
                result = execute(INVENTORY_SQL)
                self.send_json({name: data['rows'] for name, data in
                                zip(('locations','items','stock','ledger'),result,strict=True)})
            elif url.path=='/api/queries': self.send_json(QUERIES)
            elif url.path=='/api/report':
                qid=parse_qs(url.query).get('id',['S1'])[0]
                q=next((q for q in QUERIES if q['id']==qid),None)
                if q is None: self.send_json({'error':'Sorgu bulunamadı'},404); return
                self.send_json({**q,'results':execute(q['sql'])})
            elif url.path=='/api/stock':
                sql='SELECT * FROM dbo.vw_KullanilabilirStok ORDER BY BakiyeId;'
                self.send_json({'title':'Kullanılabilir stok görünümü','sql':sql,'results':execute(sql)})
            elif url.path=='/api/tree':
                self.send_json({'title':'Malzeme ağacı','sql':TREE_SQL,'results':execute(TREE_SQL)})
            elif url.path=='/api/status':
                self.send_json({'database':DB_NAME,'results':execute("SELECT COUNT(*) AS TabloSayisi FROM sys.tables WHERE is_ms_shipped=0;")})
            else: self.send_json({'error':'Bulunamadı'},404)
        except Exception:
            self.send_json({'error':'Veritabanına erişilemedi. Yerel bağlantı ayarlarını kontrol edin.'},503)

    def do_POST(self):
        if self.path!='/api/transfer': self.send_json({'error':'Bulunamadı'},404); return
        expected=f'http://{self.headers.get("Host", "")}'
        if self.headers.get('Origin')!=expected or self.headers.get('X-VTYS-Request')!='1':
            self.send_json({'error':'İstek kaynağı doğrulanamadı'},403); return
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=4096: raise ValueError('Geçersiz istek boyutu')
            data=json.loads(self.rfile.read(size))
            source,target=int(data['source']),int(data['target'])
            quantity=Decimal(str(data['quantity']))
            if not quantity.is_finite() or quantity<=0 or quantity>Decimal('999999999999999.999') or quantity.as_tuple().exponent < -3:
                raise ValueError('Miktar pozitif ve en fazla üç ondalıklı olmalıdır')
            document=str(data['document']).strip()
            if not document or len(document)>60: raise ValueError('Belge no 1–60 karakter olmalıdır')
            results=execute('EXEC dbo.usp_StokTransfer %s,%s,%s,%s;',
                            (source,target,quantity,document))
            self.send_json({'results':results})
        except (KeyError, ValueError, InvalidOperation, json.JSONDecodeError) as e:
            self.send_json({'error':str(e)},400)
        except Exception as e:
            args=e.args
            code=args[0] if args and isinstance(args[0],int) else 0
            messages={51001:'Miktar pozitif olmalıdır.',51002:'Farklı iki stok yuvası seçin.',
                      51005:'Stok yuvası bulunamadı.',51006:'Aynı malzemeye ait iki yuva seçin.',
                      51007:'Adet birimi kesirli aktarılamaz.',51008:'Kullanılabilir stok yetersiz.',
                      2627:'Belge numarası daha önce kullanılmış.',2601:'Belge numarası daha önce kullanılmış.'}
            self.send_json({'error':messages.get(code,'Transfer tamamlanamadı; işlem geri alındı.'),'code':code},409)

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--port',type=int,default=8190)
    args=parser.parse_args()
    print(f'İHA Marmara · http://127.0.0.1:{args.port}',flush=True)
    ThreadingHTTPServer(('127.0.0.1',args.port),Handler).serve_forever()
