# -*- coding: utf-8 -*-
import json, collections
d = json.load(open('data.json', encoding='utf-8'))
FECHA = '2026-12-04'
regs = [r for r in d['registros'] if r.get('fecha_archivo') == FECHA]
print('registros', FECHA, ':', len(regs))

compras, ventas = [], []
for r in regs:
    c = sum(t['importe'] for t in r['txs'] if t['ad'] == 'A' and t['codigo'] in ('P', 'p') and not t.get('dudoso'))
    v = sum(t['importe'] for t in r['txs'] if t['ad'] == 'D' and t['codigo'] in ('S', 's') and not t.get('dudoso'))
    if c > 200000: compras.append((c, r))
    if v > 200000: ventas.append((v, r))
compras.sort(key=lambda x: -x[0]); ventas.sort(key=lambda x: -x[0])
print('\n=== COMPRAS >200k ===')
for c, r in compras[:16]:
    print(f"{c/1e6:8.1f}M | {r['insider'][:34]:34} | {r['cargo'][:44]:44} | {r['ticker']:6} | {r['empresa'][:38]}")
print('\n=== VENTAS >200k ===')
for v, r in ventas[:16]:
    print(f"{v/1e6:8.1f}M | {r['insider'][:34]:34} | {r['cargo'][:44]:44} | {r['ticker']:6} | {r['empresa'][:38]}")

# clusters de compra
cl = collections.defaultdict(set); imp = collections.defaultdict(float)
for r in regs:
    c = sum(t['importe'] for t in r['txs'] if t['ad'] == 'A' and t['codigo'] in ('P','p'))
    if c > 50000 and r['ticker']:
        cl[r['ticker']].add(r['insider']); imp[r['ticker']] += c
print('\n=== CLUSTERS COMPRA ===')
for tk, g in sorted(cl.items(), key=lambda x: -len(x[1])):
    if len(g) >= 2:
        print(f"{tk:6} {len(g)} insiders {imp[tk]/1e6:7.1f}M | {', '.join(sorted(g))[:110]}")

# congreso reciente
ops = d['congreso']['operaciones']
print('\n=== CONGRESO (archivo >= 2026-12-01) ===')
sel = [o for o in ops if (o.get('fecha_archivo') or '') >= '2026-12-01']
print('ops:', len(sel))
for o in sorted(sel, key=lambda o: -(o.get('importe_min') or 0))[:14]:
    print(f"{(o.get('importe_min') or 0)/1e3:9.0f}k | {o['politico'][:26]:26} | {o['operacion']:7} | {o['ticker'] or o['activo'][:22]:8} | {o['fecha']} | arch {o.get('fecha_archivo')}")
