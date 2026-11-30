"""Dados da Figura 2 do artigo: executa as células 0 a 7 do notebook 27 publicado e guarda só o que a figura usa (fig2_dados.pkl)."""
import os, pickle, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _notebook import celulas, RAIZ
t0 = time.time()
def print_(*a, **k): pass
def display(x): pass
exec(celulas("27_parametros_ear_aferidos", 0, 8))
import numpy as np
MODA_P = (250, 1000, 1500, 3000); MODA_R = (250, 300, 600)       # limites mais escolhidos nos 150 ajustes (27_frequencia_parametros.csv)
def moda_classe(cls_bin, cls_regra, K):
    return [int(np.bincount(cls_regra[cls_bin == k]).argmax()) if (cls_bin == k).any() else 0 for k in range(K)]
fp = [moda_classe(KP_, faixas_p(dp, FICO_P), 8), moda_classe(KP_, faixas_p(dp, FNS_P), 8), moda_classe(KP_, faixas_p(dp, MODA_P), 8)]
fr = [moda_classe(KR_, classes_r(rg, FICO_R), 7), moda_classe(KR_, classes_r(rg, FNS_R), 7), moda_classe(KR_, classes_r(rg, MODA_R), 7)]
d = dict(PP=PP[["rr_dentro_malhas", "ic_inf", "ic_sup"]].copy(), PR=PR[["rr_dentro_malhas", "ic_inf", "ic_sup"]].copy(), REF_P=int(REF_P), REF_R=int(REF_R), fp=fp, fr=fr,
         fra_all=np.sort(FM["fracao"].values * L_TREM), fra_sw=np.sort(FM[FM["aparelho"]]["fracao"].values * L_TREM), FICO_P=FICO_P, FNS_P=FNS_P, L_TREM=L_TREM, ROT_P=list(ROT_P), ROT_R=list(ROT_R))
pickle.dump(d, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fig2_dados.pkl"), "wb")); print("ok", round(time.time() - t0), "s")
