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
q = '[out:json][timeout:150];nwr["free_flying:site"="takeoff"](46.3,9.5,48.4,14.2)->.t;.t out center tags;node(around.t:3000)["natural"="peak"]["name"];out;'
import math
def km(a, b):
    dl = math.radians(b[0] - a[0]); dn = math.radians(b[1] - a[1])
    x = math.sin(dl / 2) ** 2 + math.cos(math.radians(a[0])) * math.cos(math.radians(b[0])) * math.sin(dn / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(x))
GENERIC = re.compile(r'^(start|startplatz|startmöglichkeit|startgelände|takeoff|take-off|launch)?( ?\(.*\))?( ?\d+)?$', re.I)
DIRNAME = re.compile(r'^(haupt|nord|süd|sued|ost|west|n|s|o|w|e|no|nw|so|sw|ne|se|oberer|unterer|obere|untere)?[- ]?(start|startplatz|startrampe|rampe|startplatte|takeoff)[- ]?(nord|süd|sued|ost|west|n|s|o|w|e|no|nw|so|sw|ne|se|oben|unten|haupt)?[- ]?\d*$', re.I)
KOMPASS = ['N','NNO','NO','ONO','O','OSO','SO','SSO','S','SSW','SW','WSW','W','WNW','NW','NNW']
sites = []
for ep in ['https://overpass-api.de/api/interpreter', 'https://overpass.private.coffee/api/interpreter', 'https://overpass.kumi.systems/api/interpreter']:
    try:
        j = json.loads(get(ep, ('data=' + urllib.parse.quote(q)).encode()))
    except Exception as e:
        print('Fehler', ep, e); continue
    peaks = [(e['lat'], e['lon'], e['tags']['name']) for e in j.get('elements', []) if e.get('tags', {}).get('natural') == 'peak' and 'lat' in e]
    for e in j.get('elements', []):
        t = e.get('tags', {})
        if t.get('natural') == 'peak': continue
        lat = e.get('lat') or e.get('center', {}).get('lat'); lon = e.get('lon') or e.get('center', {}).get('lon')
        if lat is None or lon is None: continue
        if t.get('free_flying:paragliding') == 'no': continue
        dirs = parse(t.get('free_flying:site_orientation') or t.get('direction') or '')
        ele = t.get('ele', '').replace(',', '.').split(' ')[0]
        name = (t.get('name') or '').strip()
        near = min(((km((lat, lon), (pl, pn)), pname) for pl, pn, pname in peaks), default=(99, None))
        if name and not GENERIC.match(name) and near[0] <= 3 and DIRNAME.match(name) and near[1].lower() not in name.lower():
            name = near[1] + ', ' + name
        elif GENERIC.match(name):
            near = min(((km((lat, lon), (pl, pn)), pname) for pl, pn, pname in peaks), default=(99, None))
            if near[0] <= 3: name = 'Startplatz am ' + near[1]
            elif re.fullmatch(r'\d+(\.\d+)?', ele): name = f'Startplatz auf {round(float(ele))} m'
            else: name = name or 'Startplatz ohne Namen'
        s = {'name': name[:80], 'lat': lat, 'lon': lon, 'dirs': dirs}
        if re.fullmatch(r'\d+(\.\d+)?', ele): s['alt'] = round(float(ele))
        sites.append(s)
    break
seen = {}
for x in sites: seen.setdefault(x['name'], []).append(x)
for name, group in seen.items():
    if len(group) < 2: continue
    for i, x in enumerate(group, 1):
        x['name'] = f"{name} ({'/'.join(KOMPASS[round(d / 22.5) % 16] for d in x['dirs'])})" if x['dirs'] else f'{name} {i}'
if sites:
    json.dump({'quelle': 'OpenStreetMap-Mitwirkende, ODbL', 'sites': sites}, open('sites.json', 'w'), ensure_ascii=False)
print(len(sites), 'Startplätze,', sum(1 for s in sites if s['dirs']), 'mit Richtung')
try:
    txt = get('https://opendata.dwd.de/weather/text_forecasts/txt/SXDL31_DWAV_LATEST').decode('iso-8859-1')
    open('dwd.txt', 'w', encoding='utf-8').write(txt)
except Exception as e:
    print('DWD nicht erreichbar', e)
