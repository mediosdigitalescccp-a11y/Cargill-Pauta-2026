# Genera datos.js para el informe anual 2026 de Cargill (Kimby, Delicia y Tip-Top).
# Uso: python3 datos/build_data.py <carpeta con los volcados JSON de las hojas>
#   Delicia: hoja "Data Delicia 2026"  -> del_meta.json (Data_Meta_Global_Ads!B:M), del_cre.json (AB:AH),
#            Data_Meta_Global_Ads_O1_Y20.json, Data_FB_Global_Ads_O1_Y20.json, Data_IG_Global_Ads_O1_Y20.json, Data_Meta_Global_Ads_AJ1_AU30.json
#   Kimby:   hoja "Data Kimby 2026"    -> kp_main.json / ke_main.json (A:U), kp_cre.json / ke_cre.json (W:AL), Data_DEM_FB_Ads_A1_AE40.json
#   Tip-Top: hoja "Data TT 2026"       -> tt_fb.json (Data_FB_Ads), tt_yt.json (Data_GA_Video_Ads), tt_gdn.json (Data_GA_DISPLAY_Ads),
#            Data_FB_FREC_CPM_Ads_A1_Z20.json, Data_DEM_FB_Ads_A1_BB60.json, Data_DEM_GA_Ads_A1_AX60.json
import json, os, sys, collections
S = sys.argv[1]; D0 = os.path.dirname(os.path.abspath(__file__))
L = lambda f: json.load(open(os.path.join(S, f), encoding='utf-8'))
V = lambda f: (lambda x: x['values'] if isinstance(x, dict) else x)(L(f))
def N(x):
    x = str(x).strip().replace(',', '')
    try: return float(x)
    except: return 0.0
I = lambda x: int(round(N(x)))
g = lambda r, i: r[i].strip() if i < len(r) else ''
es_fecha = lambda s: s[:2] == '20' and len(s) == 10

def plat(c):
    u = c.upper()
    if 'FB&IG' in u: return 'FBIG'
    if '_FB' in u: return 'FB'
    if '_IG' in u: return 'IG'
    return 'FBIG'
def obj(c):
    u = c.upper()
    for k, v in (('_RCH', 'RCH'), ('_ENG', 'ENG'), ('_TRF', 'TRF'), ('_LKS', 'LKS'), ('_LIKES', 'LKS')):
        if k in u: return v
    return 'OTR'

def meta_dia(rows, ci, cols, linea=lambda c: ''):
    # cols: reach imp eng cost lc vid thru (índices relativos a la columna de fecha; None = no existe)
    out = []
    for r in rows:
        if not es_fecha(g(r, ci)): continue
        c = g(r, ci + 1); val = lambda k: (I(g(r, ci + cols[k])) if k != 'cost' else round(N(g(r, ci + cols[k])), 2)) if cols.get(k) is not None else None
        out.append([g(r, ci), plat(c), obj(c), val('reach'), val('imp'), val('eng'), val('cost'), val('lc'), val('vid'), val('thru'), linea(c), c])
    out.sort(key=lambda x: (x[0], x[11]))
    return out

def mes(rows, ci):
    return {g(r, ci)[:7]: N(g(r, ci + 1)) for r in rows if es_fecha(g(r, ci)) and g(r, ci + 1)}

PL = {'facebook': 'FB', 'instagram': 'IG'}
def creativos(rows, ci, cols, plat_fija=None, omitir=frozenset(), ambas=frozenset()):
    # cols: url, nombre, plat (o None), reach, imp, extra
    A = {}
    for r in rows:
        if not es_fecha(g(r, ci)): continue
        nom = g(r, ci + cols['nombre']); p = plat_fija or PL.get(g(r, ci + cols['plat']), 'Otras')
        k = (g(r, ci), nom, g(r, ci + cols['imp']), g(r, ci + cols['reach']) if cols.get('reach') is not None else '')
        if k in omitir: continue
        if k in ambas: p = 'AMB'
        a = A.setdefault(nom, dict(nombre=nom, url='', f=g(r, ci), imp=0, ext=0, plat=collections.Counter(), dias=set(), f0=g(r, ci), f1=g(r, ci), rd=collections.defaultdict(int)))
        if cols.get('reach') is not None:
            # alcance diario del anuncio: se toma la plataforma con mayor alcance ese día (nunca se suman plataformas)
            d = g(r, ci); a['rd'][d] = max(a['rd'][d], I(g(r, ci + cols['reach'])))
        imp = I(g(r, ci + cols['imp'])); a['imp'] += imp; a['plat'][p] += imp; a['dias'].add(g(r, ci))
        if cols.get('ext') is not None: a['ext'] += I(g(r, ci + cols['ext']))
        u = g(r, ci + cols['url'])
        if u and g(r, ci) >= a['f']: a['url'], a['f'] = u, g(r, ci)
        a['f0'] = min(a['f0'], g(r, ci)); a['f1'] = max(a['f1'], g(r, ci))
    out = []
    for a in A.values():
        out.append(dict(nombre=a['nombre'], url=a['url'], imp=a['imp'], ext=a['ext'], fb=a['plat']['FB'], ig=a['plat']['IG'], amb=a['plat']['AMB'], dias=len(a['dias']), desde=a['f0'], hasta=a['f1'],
                        alc=round(sum(a['rd'].values()) / len(a['rd'])) if a['rd'] else 0))
    out.sort(key=lambda x: -x['imp'])
    return out

def dem(rows, ci, n=3):
    gen, edad, reg = [], [], []
    for r in rows[1:]:
        if g(r, ci): gen.append([g(r, ci), I(g(r, ci + 1)), I(g(r, ci + 2))])
        if g(r, ci + 4): edad.append([g(r, ci + 4), I(g(r, ci + 5)), I(g(r, ci + 6))])
        if g(r, ci + 8): reg.append([g(r, ci + 8), I(g(r, ci + 9)), I(g(r, ci + 10))])
    return dict(genero=gen, edad=edad, region=reg)

# ---------- Delicia ----------
dm = V('del_meta.json')
delicia = dict(id='delicia', nombre='Delicia',
    dia=meta_dia(dm[1:], 0, dict(reach=2, imp=3, eng=4, cost=7, lc=8, vid=9, thru=10)),
    mes=dict(reach=mes(V('Data_Meta_Global_Ads_O1_Y20.json'), 1), frec=mes(V('Data_Meta_Global_Ads_O1_Y20.json'), 5), cpm=mes(V('Data_Meta_Global_Ads_O1_Y20.json'), 9),
             reach_fb=mes(V('Data_FB_Global_Ads_O1_Y20.json'), 1), reach_ig=mes(V('Data_IG_Global_Ads_O1_Y20.json'), 1)),
    dem=dem(V('Data_Meta_Global_Ads_AJ1_AU30.json'), 1),
    cre=creativos(V('del_cre.json')[1:], 0, dict(url=1, nombre=2, plat=3, reach=4, imp=5, ext=6)),
    ext='Interacciones', clics='Clics en el enlace', video=True)

# ---------- Kimby ----------
def kimby(main, cre, nombre, dem_ci):
    m = V(main); c = V(cre)
    igv = collections.Counter()
    for r in m[1:]:
        if es_fecha(g(r, 14)): igv[g(r, 14)[:7]] += I(g(r, 16))
    return dict(id=nombre.split()[-1].lower(), nombre=nombre,
        dia=meta_dia(m[1:], 1, dict(reach=2, imp=3, eng=4, cost=7, lc=5, vid=9, thru=10)),
        mes=dict(reach=mes(m[1:], 19), frec=mes(c[1:], 10), cpm=mes(c[1:], 14)), igv=dict(igv),
        dem=dem(V('Data_DEM_FB_Ads_A1_AE40.json'), dem_ci),
        cre=creativos(c[1:], 1, dict(url=1, nombre=2, plat=3, reach=4, imp=5, ext=6)),
        ext=None, clics='Clics', video=True)
kp = kimby('kp_main.json', 'kp_cre.json', 'Kimby Pollo', 1)
ke = kimby('ke_main.json', 'ke_cre.json', 'Kimby Embutido', 14)

# ---------- Tip-Top ----------
t = V('tt_fb.json')
fc = V('Data_FB_FREC_CPM_Ads_A1_Z20.json')
tt_linea = lambda c: 'Huevos' if 'HUEVOS' in c.upper() else 'Pollo'
igv = collections.Counter()
tt_dia = meta_dia(t[1:], 1, dict(reach=2, imp=3, eng=4, cost=6, lc=8, vid=None, thru=None), tt_linea)
for r in t[1:]:
    if es_fecha(g(r, 1)): igv[g(r, 1)[:7]] += I(g(r, 7))
# Las campañas que corren en ambas redes aparecen idénticas en los bloques FB e IG de la hoja: se cuentan una sola vez como "Ambas redes"
_k = lambda r, ci: (g(r, ci), g(r, ci + 2), g(r, ci + 4), g(r, ci + 3))
DUP = {_k(r, 41) for r in t[1:] if es_fecha(g(r, 41))} & {_k(r, 62) for r in t[1:] if es_fecha(g(r, 62))}
cre_fb = creativos(t[1:], 41, dict(url=1, nombre=2, plat=None, reach=3, imp=4), 'FB', ambas=DUP); cre_ig = creativos(t[1:], 62, dict(url=1, nombre=2, plat=None, reach=3, imp=4), 'IG', omitir=DUP)
cm = {}
for a in cre_fb + cre_ig:
    b = cm.setdefault(a['nombre'], dict(a, imp=0, fb=0, ig=0, amb=0, dias=0, alc=0))
    b['imp'] += a['imp']; b['fb'] += a['fb']; b['ig'] += a['ig']; b['amb'] += a['amb']; b['dias'] = max(b['dias'], a['dias']); b['alc'] = max(b.get('alc', 0), a['alc'])
    b['desde'] = min(b['desde'], a['desde']); b['hasta'] = max(b['hasta'], a['hasta'])
    if a['hasta'] >= b['hasta'] and a['url']: b['url'] = a['url']
tcre = sorted(cm.values(), key=lambda x: -x["imp"])
tdem = V('Data_DEM_FB_Ads_A1_BB60.json')
tiptop = dict(id='tiptop', nombre='Tip-Top', dia=tt_dia, igv=dict(igv),
    mes=dict(reach=mes(t[1:], 26), reach_fb=mes(t[1:], 48), reach_ig=mes(t[1:], 69), frec=mes(fc[1:], 1), cpm=mes(fc[1:], 5)),
    dem=dem(tdem, 1), cre=tcre, ext=None, clics='Clics en el enlace', video=False)
y = V('tt_yt.json'); d = V('tt_gdn.json'); gd = V('Data_DEM_GA_Ads_A1_AX60.json')
def ga_dia(rows, cols):
    out = []
    for r in rows[1:]:
        if not es_fecha(g(r, 1)): continue
        out.append([g(r, 1), g(r, 2)] + [round(N(g(r, 1 + j)), 2) if k == 'cost' else I(g(r, 1 + j)) for k, j in cols])
    return sorted(out)
yt = dict(dia=ga_dia(y, [('uu', 2), ('imp', 3), ('cost', 4), ('clk', 5), ('vv', 6)]),
    mes=dict(cpm=mes(y[1:], 18), frec=mes(y[1:], 22), usuarios=mes(y[1:], 26)), dem=dem(gd, 13))
vids = collections.defaultdict(lambda: [0, 0, '9', '0'])
for r in y[1:]:
    if es_fecha(g(r, 11)):
        v = vids[g(r, 13)]; v[0] += I(g(r, 14)); v[1] += I(g(r, 15)); v[2] = min(v[2], g(r, 11)); v[3] = max(v[3], g(r, 11))
YT_TIT = {'-CyMf4tw7ck': 'Transformá tus mejores momentos en experiencias llenas de sabor', 'U2xlBwKhSPg': 'Nuevo sabor', 'hcLH9AvKyz8': '¡Llená de sabor tus momentos favoritos!', 'hdfHafmpY-8': '¡Lo bueno se hace esperar!', 'M0WsH-RX7BA': '¡Sabor y frescura que se siente en cada platillo!', 'PPdSkGUeRug': 'Tip´s-Top que saben mejor con Torta Española', '6omKnbuT1eo': 'Qué bien sabe la Navidad', 'np9cANWkb94': 'Nuevo Pollo Entero sabor Gravy | Tip-Top', '3cNp_VtVrIw': 'Tip´s-Top que saben mejor con Torta Española', 'w9dd2bci8yU': '¡Lo bueno se hace esperar!', '03FzfMuatpI': 'Hack para ser el mejor chef esta temporada'}
yt['cre'] = sorted([dict(id=k, tit=YT_TIT.get(k, ''), vv=a[0], imp=a[1], desde=a[2], hasta=a[3]) for k, a in vids.items() if k], key=lambda x: -x['vv'])
gdn = dict(dia=ga_dia(d, [('uu', 2), ('imp', 3), ('cost', 4), ('clk', 5)]),
    mes=dict(cpm=mes(d[1:], 16), frec=mes(d[1:], 20), usuarios=mes(d[1:], 24)), dem=dem(gd, 26))
ban = collections.defaultdict(lambda: [0, 0, '9', '0'])
for r in d[1:]:
    if es_fecha(g(r, 10)) and g(r, 11):
        b = ban[g(r, 11)]; b[0] += I(g(r, 12)); b[1] += I(g(r, 13)); b[2] = min(b[2], g(r, 10)); b[3] = max(b[3], g(r, 10))
gdn['cre'] = sorted([dict(url=k, imp=a[0], clk=a[1], desde=a[2], hasta=a[3]) for k, a in ban.items()], key=lambda x: -x["imp"])
tiptop['yt'] = yt; tiptop['gdn'] = gdn

# Alcance anual (Meta): desglose por género del alcance único del año
for u, s in ((delicia, None), (kp, None), (ke, None), (tiptop, None)):
    u['alcance_anual'] = sum(x[1] for x in u['dem']['genero'])
tf = dem(tdem, 14); ti = dem(tdem, 27)
tiptop['alcance_fb'] = sum(x[1] for x in tf['genero']); tiptop['alcance_ig'] = sum(x[1] for x in ti['genero'])

fechas = [r[0] for u in (delicia, kp, ke, tiptop) for r in u['dia']]
data = dict(actualizado=max(fechas), marcas=[
    dict(id='kimby', nombre='Kimby', lineas=[kp, ke]),
    dict(id='delicia', nombre='Delicia', lineas=[delicia], ultra=['2026-04', '2026-09']),
    dict(id='tiptop', nombre='Tip-Top', lineas=[tiptop])])
js = 'window.CG = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n'
open(os.path.join(D0, '..', 'datos.js'), 'w', encoding='utf-8').write(js)
for u in (kp, ke, delicia, tiptop):
    T = lambda k: sum((r[k] or 0) for r in u['dia'])
    print(u['nombre'], len(u['dia']), 'alc', u['alcance_anual'], 'imp', T(4), 'eng', T(5), 'cost', round(T(6), 2), 'clk', T(7), 'vid', T(8), 'cre', len(u['cre']))
for k in ('yt', 'gdn'):
    z = tiptop[k]['dia']; print(k, len(z), [round(sum(r[i] for r in z), 2) for i in range(2, len(z[0]))])
print('KB', len(js) // 1024, data['actualizado'])
