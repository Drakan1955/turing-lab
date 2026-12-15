# SPDX-License-Identifier: GPL-3.0-or-later
# Turing Lab - Copyright (C) 2026 Drakan
#
# Taglio di una mesh triangolata lungo un'isolinea di un campo sui vertici
# (marching triangles) e pulizia delle isole staccate. Solo NumPy, senza bpy.
#
# Si tiene la parte con s < 0 (s = campo - soglia, cambiato di segno per "Invert").
# Ogni lato con il segno diverso agli estremi riceve un vertice nuovo, interpolato
# linearmente; lati condivisi danno lo stesso vertice, quindi la mesh resta saldata.
# Per evitare triangoli degeneri i valori troppo vicini a zero vengono spostati appena
# dalla parte "vuota": il bordo non passa mai esattamente per un vertice.

import numpy as np

T_MIN = 0.1


def taglia(V, T, s):
    """V (n,3), T (m,3) triangoli, s (n,) campo. Tiene s < 0.
    Restituisce (V2, T2, nuovi) con nuovi = numero di vertici creati sul bordo."""
    V = np.asarray(V, dtype=np.float64)
    T = np.asarray(T, dtype=np.int64).reshape(-1, 3)
    s = np.asarray(s, dtype=np.float64).copy()
    scala = max(float(np.abs(s).max()), 1e-12)
    eps = 1e-6 * scala
    s[np.abs(s) < eps] = eps                  # mai zero esatto
    dentro = s < 0.0
    n = len(V)

    # lati attraversati dal bordo: un vertice nuovo per ciascuno
    lati = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    lati = np.sort(lati, axis=1)
    croce = dentro[lati[:, 0]] != dentro[lati[:, 1]]
    lc = np.unique(lati[croce], axis=0)
    a, b = lc[:, 0], lc[:, 1]
    # t limitato a [T_MIN, 1-T_MIN]: niente triangoli a scheggia quando il bordo passa
    # vicinissimo a un vertice (il bordo si sposta al piu' di T_MIN volte il lato)
    t = np.clip(s[a] / (s[a] - s[b]), T_MIN, 1.0 - T_MIN)
    Vn = V[a] + t[:, None] * (V[b] - V[a])
    chiave_lati = a * n + b                       # ordinate, per la ricerca

    def nuovo(i, j):
        lo = np.minimum(i, j)
        hi = np.maximum(i, j)
        pos = np.searchsorted(chiave_lati, lo * n + hi)
        return n + pos

    cnt = dentro[T].sum(axis=1)
    pezzi = [T[cnt == 3]]

    # un vertice dentro: ruota il triangolo in modo che sia il primo
    for c, cerca in ((1, True), (2, False)):
        Tc = T[cnt == c]
        if len(Tc) == 0:
            continue
        d = dentro[Tc] if cerca else ~dentro[Tc]
        r = np.argmax(d, axis=1)                  # indice del vertice "isolato"
        idx = (r[:, None] + np.arange(3)[None, :]) % 3
        Tr = np.take_along_axis(Tc, idx, axis=1)  # orientamento conservato
        p, q, w = Tr[:, 0], Tr[:, 1], Tr[:, 2]
        npq = nuovo(p, q)
        npw = nuovo(p, w)
        if c == 1:
            # p dentro, q e w fuori: triangolo (p, pq, pw)
            pezzi.append(np.stack([p, npq, npw], axis=1))
        else:
            # p fuori, q e w dentro: quadrilatero (pq, q, w, pw) -> due triangoli
            pezzi.append(np.stack([npq, q, w], axis=1))
            pezzi.append(np.stack([npq, w, npw], axis=1))

    T2 = np.concatenate(pezzi) if pezzi else np.zeros((0, 3), dtype=np.int64)
    V2 = np.concatenate([V, Vn])
    # togli i vertici non usati
    usati = np.zeros(len(V2), dtype=bool)
    usati[T2.ravel()] = True
    nuovo_idx = np.cumsum(usati) - 1
    return V2[usati], nuovo_idx[T2], len(Vn)


def componenti(n, T):
    """Etichetta delle parti connesse (per vertici) con unione-ricerca vettoriale."""
    T = np.asarray(T, dtype=np.int64).reshape(-1, 3)
    u = np.concatenate([T[:, 0], T[:, 1], T[:, 2]])
    v = np.concatenate([T[:, 1], T[:, 2], T[:, 0]])
    padre = np.arange(n)
    while True:
        pu = padre[u]
        pv = padre[v]
        diversi = pu != pv
        if not diversi.any():
            break
        lo = np.minimum(pu[diversi], pv[diversi])
        hi = np.maximum(pu[diversi], pv[diversi])
        np.minimum.at(padre, hi, lo)             # aggancia la radice maggiore alla minore
        while True:                               # accorcia i percorsi
            pp = padre[padre]
            if np.array_equal(pp, padre):
                break
            padre = pp
    _, etichette = np.unique(padre, return_inverse=True)
    return etichette


def aree(V, T):
    V = np.asarray(V, dtype=np.float64)
    T = np.asarray(T, dtype=np.int64).reshape(-1, 3)
    return 0.5 * np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]],
                                         V[T[:, 2]] - V[T[:, 0]]), axis=1)


def togli_isole(V, T, quota_min):
    """Toglie le parti connesse con area < quota_min * area della parte piu' grande.
    Restituisce (V2, T2, tolte, restanti)."""
    V = np.asarray(V, dtype=np.float64)
    T = np.asarray(T, dtype=np.int64).reshape(-1, 3)
    if len(T) == 0:
        return V, T, 0, 0
    et = componenti(len(V), T)
    et_t = et[T[:, 0]]
    area_parti = np.bincount(et_t, aree(V, T))
    presenti = np.unique(et_t)
    massima = float(area_parti.max())
    tenute = presenti[area_parti[presenti] >= quota_min * massima]
    tieni_t = np.isin(et_t, tenute)
    T2 = T[tieni_t]
    usati = np.zeros(len(V), dtype=bool)
    usati[T2.ravel()] = True
    nuovo_idx = np.cumsum(usati) - 1
    return V[usati], nuovo_idx[T2], int(len(presenti) - len(tenute)), int(len(tenute))
