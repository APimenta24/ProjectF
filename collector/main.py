import os, json, urllib.request, urllib.error, socket
from html.parser import HTMLParser
from http.server import BaseHTTPRequestHandler, HTTPServer
from datetime import datetime, timezone

URL = "https://fpp.assyssoftware.es/intranet/web/partido.asp?id=18880"
class Tables(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables=[]; self.depth=0; self.row=None; self.cell=None
    def handle_starttag(self, tag, attrs):
        if tag=="table":
            self.depth+=1
            if self.depth==1: self.tables.append([])
        elif self.depth==1 and tag=="tr": self.row=[]
        elif self.depth==1 and tag in ("td","th") and self.row is not None: self.cell=[]
    def handle_data(self,data):
        if self.cell is not None: self.cell.append(data)
    def handle_endtag(self,tag):
        if self.depth==1 and tag in ("td","th") and self.cell is not None:
            self.row.append(" ".join(" ".join(self.cell).split())); self.cell=None
        elif self.depth==1 and tag=="tr" and self.row is not None:
            self.tables[-1].append(self.row); self.row=None
        elif tag=="table": self.depth=max(0,self.depth-1)

def probe():
    result={"source":URL,"checked_at":datetime.now(timezone.utc).isoformat()}
    try:
        req=urllib.request.Request(URL,headers={"User-Agent":"ProjectF-Collector/0.1 (public sports data connectivity test)"})
        with urllib.request.urlopen(req,timeout=20) as r:
            raw=r.read(2000001)
            if len(raw)>2000000: raise ValueError("Response exceeds test limit")
            parser=Tables(); parser.feed(raw.decode(r.headers.get_content_charset() or "windows-1252",errors="replace"))
            print("ASSYS_TABLES "+json.dumps(parser.tables,ensure_ascii=False),flush=True)
            result.update(status=r.status, bytes=len(raw), table_count=len(parser.tables), row_counts=[len(t) for t in parser.tables], final_url=r.geturl())
    except Exception as e:
        result.update(error_type=type(e).__name__,error=str(e))
    print(json.dumps(result,ensure_ascii=False),flush=True)
    return result

# Run once per process; public endpoint exposes diagnostics only, never player data.
RESULT=probe()
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ("/","/healthz"):
            self.send_error(404); return
        body=json.dumps(RESULT).encode()
        self.send_response(200); self.send_header("Content-Type","application/json"); self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
HTTPServer(("0.0.0.0",int(os.environ.get("PORT","10000"))),Handler).serve_forever()
