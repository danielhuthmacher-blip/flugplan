import json, re, urllib.request, urllib.parse
def get(u, data=None):
    req = urllib.request.Request(u, data=data, headers={'User-Agent': 'flugplan-app (github.com/danielhuthmacher-blip/flugplan)'})
    return urllib.request.urlopen(req, timeout=120).read()
D = {'N':0,'NNE':22.5,'NE':45,'ENE':67.5,'E':90,'ESE':112.5,'SE':135,'SSE':157.5,'S':180,'SSW':202.5,'SW':225,'WSW':247.5,'W':270,'WNW':292.5,'NW':315,'NNW':337.5}
def one(t):
    t = t.strip().upper().replace('O', 'E')
    if re.fullmatch(r'\d{1,3}(\.\d+)?', t): return float(t) % 360
    return D.get(t)
def parse(s):
    out = []
    for part in re.split(r'[;,/ ]+', s or ''):
        if not part: continue
        ends = [one(x) for x in part.split('-')]
        if any(e is None for e in ends): continue
        if len(ends) == 1: out.append(ends[0]); continue
        for a, b in zip(ends, ends[1:]):
            cw = (b - a) % 360
            step, span = (45, cw) if cw <= 180 else (-45, 360 - cw)
            k = 0
            while k * 45 < span:
                out.append((a + step * k) % 360); k += 1
            out.append(b)
    res = []
    for d in out:
        d = round(d / 22.5) * 22.5 % 360
        if d not in res: res.append(d)
    return res
q = '[out:json][timeout:120];nwr["free_flying:site"="takeoff"](46.3,9.5,48.4,14.2);out center tags;'
sites = []
for ep in ['https://overpass-api.de/api/interpreter', 'https://overpass.private.coffee/api/interpreter', 'https://overpass.kumi.systems/api/interpreter']:
    try:
        j = json.loads(get(ep, ('data=' + urllib.parse.quote(q)).encode()))
    except Exception as e:
        print('Fehler', ep, e); continue
    for e in j.get('elements', []):
        t = e.get('tags', {})
        lat = e.get('lat') or e.get('center', {}).get('lat'); lon = e.get('lon') or e.get('center', {}).get('lon')
        if lat is None or lon is None: continue
        if t.get('free_flying:paragliding') == 'no': continue
        dirs = parse(t.get('free_flying:site_orientation') or t.get('direction') or '')
        ele = t.get('ele', '').replace(',', '.').split(' ')[0]
        name = t.get('name') or (f'Startplatz auf {round(float(ele))} m' if re.fullmatch(r'\d+(\.\d+)?', ele) else 'Startplatz ohne Namen')
        s = {'name': name[:80], 'lat': lat, 'lon': lon, 'dirs': dirs}
        if re.fullmatch(r'\d+(\.\d+)?', ele): s['alt'] = round(float(ele))
        sites.append(s)
    break
if sites:
    json.dump({'quelle': 'OpenStreetMap-Mitwirkende, ODbL', 'sites': sites}, open('sites.json', 'w'), ensure_ascii=False)
print(len(sites), 'Startplätze,', sum(1 for s in sites if s['dirs']), 'mit Richtung')
try:
    txt = get('https://opendata.dwd.de/weather/text_forecasts/txt/SXDL31_DWAV_LATEST').decode('iso-8859-1')
    open('dwd.txt', 'w', encoding='utf-8').write(txt)
except Exception as e:
    print('DWD nicht erreichbar', e)
