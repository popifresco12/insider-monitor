# -*- coding: utf-8 -*-
"""Indice Form 4 de los ultimos 6 dias, dia por dia (la API corta en 2500 por consulta)."""
import json, io, time, urllib.request, urllib.parse, collections
import fetch_insiders as fi

def getj(url, retries=4):
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": fi.UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=45) as r:
                return json.loads(r.read().decode("utf-8", "replace"))
        except Exception:
            if i == retries - 1:
                return None
            time.sleep(2 * (i + 1))

def indice_dia(fecha):
    out = []
    for pagina in range(0, 22):
        q = urllib.parse.urlencode({"q": "", "forms": "4", "dateRange": "custom",
                                    "startdt": fecha, "enddt": fecha, "from": pagina * 100})
        d = getj("https://efts.sec.gov/LATEST/search-index?" + q)
        if d is None:
            print("   ERR pagina", pagina, fecha)
            break
        hits = d["hits"]["hits"]
        if not hits:
            break
        for h in hits:
            src = h["_source"]
            out.append({"acc": h["_id"].split(":")[0], "doc": h["_id"].split(":")[1],
                        "cik": src["ciks"][0], "nombres": src.get("display_names") or [],
                        "fecha": src.get("file_date"), "sic": (src.get("sics") or [None])[0]})
        time.sleep(0.2)
    return out

idx = {}
for k in range(5, -1, -1):
    f = fi.dias_atras(k)
    filas = indice_dia(f)
    print(f, len(filas), flush=True)
    for x in filas:
        idx[x["acc"]] = x

print("total entradas:", len(idx), collections.Counter(x["fecha"] for x in idx.values()))
json.dump(list(idx.values()), io.open("indice.json", "w", encoding="utf-8"), ensure_ascii=False)
