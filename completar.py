# -*- coding: utf-8 -*-
"""Completa data.json con los Form 4 del indice completo que falten."""
import json, io, time, collections, datetime
import fetch_insiders as fi

idx = json.load(io.open("indice.json", encoding="utf-8"))
data = json.load(io.open("data.json", encoding="utf-8"))
regs = data["registros"]
clave = lambda cik, doc: (str(int(cik)), doc)
tengo = {clave(r["cik"], r["url"].split("/")[-1]) for r in regs}
faltan = [f for f in idx if clave(f["cik"], f["doc"]) not in tengo]
print("indice:", len(idx), "| ya tenia:", len(regs), "| faltan:", len(faltan), flush=True)

nuevos = 0
for i, f in enumerate(faltan):
    r = fi.parsear(f)
    if r and r["txs"]:
        regs.append(r)
        nuevos += 1
    if i % 200 == 0:
        print("  ", i, "/", len(faltan), "nuevos:", nuevos, flush=True)
    time.sleep(0.1)
print("nuevos registros:", nuevos, flush=True)

avisos = fi.puntuar(regs)
data["generado"] = datetime.datetime.now().isoformat(timespec="seconds")
data["filings_analizados"] = len(idx)
data["registros"] = regs
data["avisos"] = avisos[:40]
json.dump(data, io.open("data.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("data.json:", len(regs), "registros | filings:", len(idx), "| avisos:", len(avisos))
print("fechas:", sorted(collections.Counter(r.get("fecha_archivo") for r in regs).items()))
