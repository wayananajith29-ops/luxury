"""Optional: download licensed destination images for offline use, using internet access."""
from pathlib import Path
import json, urllib.request
root=Path(__file__).resolve().parent
raw=(root/'assets/config.js').read_text(encoding='utf-8').split('window.KW_CONFIG = ',1)[1].strip().rstrip(';')
photos=json.loads(raw)['photos']
for id,p in photos.items():
    out=root/p['local'];out.parent.mkdir(parents=True,exist_ok=True)
    for url in [p['url'],p['original']]:
        try:
            req=urllib.request.Request(url,headers={'User-Agent':'KingsWayWebsite/1.0 (heritage website prototype; licensed Commons media)'})
            with urllib.request.urlopen(req,timeout=25) as r:
                if not r.headers.get('Content-Type','').startswith('image/'):raise ValueError('Not an image')
                data=r.read(25_000_001)
                if len(data)>25_000_000:raise ValueError('Image too large')
            out.write_bytes(data);print('Saved',out.name);break
        except Exception as exc:print('Download attempt failed for',id,':',exc)
    else:print('Could not download',id,'— open the source in a browser:',p['source'])
