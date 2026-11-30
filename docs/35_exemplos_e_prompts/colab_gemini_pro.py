
import pandas as pd, requests, re, time, json, hashlib
from google.colab import ai
from sklearn.metrics import cohen_kappa_score as kap
U = "https://raw.githubusercontent.com/fabiolucien/ET261400-derailment-EAR/main/"
rub = requests.get(U + "docs/04_RUBRICA_FRA.md").text
rot = pd.read_csv(U + "data/processed/04b_llm_rotulos_fra.csv"); B = rot[rot.amostra == "B"].reset_index(drop=True)
fra = pd.read_csv(U + "data/processed/fra_desc_via_2006_2026.csv").drop_duplicates("Narrative").reset_index(drop=True)
B["Narrative"] = fra.loc[B.uid, "Narrative"].values
assert len(B) == 600 and len(rub) > 2000
ROT = ["ROADBED", "TRACK_GEOMETRY", "RAIL_JOINT", "SWITCH_FROG", "OTHER_WAY_STRUCTURE", "UNDETERMINED"]
out = {}; t0 = time.time(); LOG = []
for i in range(0, 600, 20):
    lot = B.iloc[i:i + 20]
    p = rub + "\n\nLabel each narrative below using only the rubric above. Answer with exactly one line per narrative, in the format ID<TAB>LABEL, and nothing else.\n\n" + "\n".join(f"{r.id}\t{r.Narrative}" for r in lot.itertuples())
    resp = ""
    for t in range(3):
        try:
            resp = ai.generate_text(p, model_name=MODEL); break
        except Exception as e:
            LOG.append((i, str(e)[:200])); time.sleep(15)
    for ln in str(resp).strip().splitlines():
        m = re.match(r"\W*(M\d{3})\W+([A-Z_]+)", ln)
        if m and m.group(2) in ROT: out[m.group(1)] = m.group(2)
    print(i, len(out), round(time.time() - t0), "s", flush=True)
B["gp"] = B.id.map(out); ok = B.gp.notna()
print("MODELO", MODEL, "| validos", int(ok.sum()), "de 600 | erros", LOG[:3])
if ok.all():
    c = B.gp != "UNDETERMINED"; s = B.sonnet != "UNDETERMINED"
    print("RESULTADO cobertura %.4f | kappa propria %.4f | kappa 391 %.4f | kappa 600 %.4f | acerto propria %.4f" % (c.mean(), kap(B.oficial[c], B.gp[c]), kap(B.oficial[s], B.gp[s]), kap(B.oficial, B.gp), (B.oficial[c] == B.gp[c]).mean()))
cod = "".join(str(ROT.index(x)) if isinstance(x, str) else "9" for x in B.gp); print("ROTULOS", cod); print("HASH", hashlib.sha256(cod.encode()).hexdigest()[:16])
