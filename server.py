"""Optional local/server-side email integration for King's Way.
Run behind a production HTTPS reverse proxy if deploying publicly.
All SMTP settings are environment variables; no secrets are sent to the browser.
"""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from email.message import EmailMessage
from datetime import datetime
from zoneinfo import ZoneInfo
import json, os, re, smtplib, ssl, threading, time
from urllib.parse import urlparse, unquote

ROOT = Path(__file__).resolve().parent
EMAIL = re.compile(r"^[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+$")
LOCK = threading.Lock()
RECENT = {}
PAGES = {'index.html','tour-packages.html','royal-kingdom.html','ancient-heritage.html','royal-luxury.html','destinations.html','services.html','booking.html','credits.html','admin.html'}
PACKAGE_NAMES = {'royal-kingdom':'Royal Kingdom Experience','ancient-heritage':'Ancient Heritage Discovery','royal-luxury':'Royal Luxury Escape','custom':'Customized package'}

def smtp_ready():
    return bool(os.getenv('KW_SMTP_HOST') and EMAIL.fullmatch(os.getenv('KW_BUSINESS_EMAIL','')) and EMAIL.fullmatch(os.getenv('KW_SMTP_FROM','')))

def send_mail(message):
    host=os.environ['KW_SMTP_HOST']; mode=os.getenv('KW_SMTP_MODE','starttls').lower()
    context=ssl.create_default_context()
    port=int(os.getenv('KW_SMTP_PORT','465' if mode=='ssl' else '587'))
    if mode not in ('ssl','starttls'):
        raise ValueError('Use SSL or STARTTLS')
    client=smtplib.SMTP_SSL(host,port,context=context,timeout=15) if mode=='ssl' else smtplib.SMTP(host,port,timeout=15)
    with client as smtp:
        if mode=='starttls': smtp.ehlo(); smtp.starttls(context=context); smtp.ehlo()
        if os.getenv('KW_SMTP_USER'): smtp.login(os.environ['KW_SMTP_USER'],os.getenv('KW_SMTP_PASSWORD',''))
        refused=smtp.send_message(message)
        if refused: raise RuntimeError('Recipient rejected')

def validate(d):
    if not isinstance(d,dict): raise ValueError('Invalid inquiry')
    fields={'fullName':200,'email':200,'phone':80,'country':200,'package':60,'date':10,'adults':4,'children':4,'accommodation':200,'transport':200,'requests':2000,'reference':60}
    clean={}
    for k,limit in fields.items():
        v=d.get(k,'');
        if not isinstance(v,(str,int)): raise ValueError('Invalid field')
        v=str(v).strip()
        if len(v)>limit or (not v and k!='requests'): raise ValueError('Missing or invalid '+k)
        if k!='requests' and ('\r' in v or '\n' in v): raise ValueError('Invalid field')
        clean[k]=v
    if not EMAIL.fullmatch(clean['email']) or clean['package'] not in PACKAGE_NAMES: raise ValueError('Invalid email or package')
    if not re.fullmatch(r'KW-[A-Za-z0-9-]+',clean['reference']): raise ValueError('Invalid reference')
    day=datetime.strptime(clean['date'],'%Y-%m-%d').date()
    if day<datetime.now(ZoneInfo('Asia/Colombo')).date(): raise ValueError('Date is in the past')
    if not 1<=int(clean['adults'])<=100 or not 0<=int(clean['children'])<=100: raise ValueError('Invalid guest count')
    return clean

def inquiry_text(d):
    keys=[('Reference','reference'),('Full name','fullName'),('Email','email'),('Contact number','phone'),('Country','country'),('Travel date','date'),('Adults','adults'),('Children','children'),('Accommodation','accommodation'),('Transportation','transport'),('Special requests','requests')]
    return '\n'.join(['King’s Way — booking inquiry','Package: '+PACKAGE_NAMES[d['package']]]+[f'{label}: {d[key]}' for label,key in keys]+['','This is an inquiry, not a confirmed reservation.'])

class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw):super().__init__(*a,directory=str(ROOT),**kw)
    def log_message(self,fmt,*args):
        # Do not log customer contact details or query strings.
        print(f'{self.client_address[0]} {self.command} {urlparse(self.path).path}')
    def end_headers(self):
        self.send_header('X-Content-Type-Options','nosniff'); self.send_header('Referrer-Policy','strict-origin-when-cross-origin'); super().end_headers()
    def allowed(self):
        p=unquote(urlparse(self.path).path).lstrip('/')
        if not p:return True
        if p in PAGES:return True
        candidate=(ROOT/p).resolve()
        return candidate.is_file() and candidate.is_relative_to(ROOT/'assets')
    def do_GET(self):
        if not self.allowed():self.send_error(404);return
        if urlparse(self.path).path=='/assets/config.js' and smtp_ready():
            data=(ROOT/'assets/config.js').read_text(encoding='utf-8')+'\nwindow.KW_CONFIG.inquiryEndpoint = "/api/inquiry";\n'
            encoded=data.encode('utf-8');self.send_response(200);self.send_header('Content-Type','application/javascript; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(encoded)));self.end_headers();self.wfile.write(encoded);return
        super().do_GET()
    def do_HEAD(self):
        if not self.allowed():self.send_error(404);return
        super().do_HEAD()
    def json_reply(self,code,data):
        body=json.dumps(data).encode();self.send_response(code);self.send_header('Content-Type','application/json');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
    def do_POST(self):
        if urlparse(self.path).path!='/api/inquiry':return self.json_reply(404,{'ok':False})
        if not smtp_ready():return self.json_reply(503,{'ok':False,'message':'Email integration is not configured.'})
        origin=self.headers.get('Origin',''); expected=os.getenv('KW_PUBLIC_ORIGIN','')
        if origin and ((expected and origin!=expected) or (not expected and urlparse(origin).netloc!=self.headers.get('Host'))):return self.json_reply(403,{'ok':False})
        if 'application/json' not in self.headers.get('Content-Type',''):return self.json_reply(415,{'ok':False})
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<=16000:return self.json_reply(413,{'ok':False})
            d=validate(json.loads(self.rfile.read(length)))
        except (ValueError,TypeError,UnicodeError):return self.json_reply(400,{'ok':False,'message':'Invalid inquiry details.'})
        with LOCK:
            now=time.monotonic(); cutoff=now-600
            for ip in list(RECENT):
                RECENT[ip]=[t for t in RECENT[ip] if t>cutoff]
                if not RECENT[ip]:del RECENT[ip]
            times=RECENT.setdefault(self.client_address[0],[])
            if len(times)>=5:return self.json_reply(429,{'ok':False,'message':'Too many inquiries. Please retry later.'})
            times.append(now)
        try:
            m=EmailMessage();m['From']=os.environ['KW_SMTP_FROM'];m['To']=os.environ['KW_BUSINESS_EMAIL'];m['Reply-To']=d['email'];m['Subject']='King’s Way inquiry '+d['reference'];m.set_content(inquiry_text(d));send_mail(m)
        except Exception as exc:
            print('Business mail delivery failed:',type(exc).__name__);return self.json_reply(502,{'ok':False,'message':'Email delivery failed.'})
        # Acknowledgement failure should not cause a duplicate business inquiry.
        ack=False
        if os.getenv('KW_SEND_ACK','0')=='1':
            try:
                m=EmailMessage();m['From']=os.environ['KW_SMTP_FROM'];m['To']=d['email'];m['Reply-To']=os.environ['KW_BUSINESS_EMAIL'];m['Subject']='King’s Way inquiry received '+d['reference'];m.set_content('Thank you for your King’s Way inquiry. Reference: '+d['reference']+'. The team will review your preferences. This is not a confirmed booking.');send_mail(m);ack=True
            except Exception as exc:print('Acknowledgement failed:',type(exc).__name__)
        return self.json_reply(200,{'ok':True,'acknowledged':ack,'reference':d['reference']})

if __name__=='__main__':
    host=os.getenv('KW_HOST','127.0.0.1');port=int(os.getenv('KW_PORT','8000'))
    print(f'King’s Way at http://{host}:{port} — email integration: '+('configured' if smtp_ready() else 'preview only'))
    ThreadingHTTPServer((host,port),Handler).serve_forever()
