# SPDX-License-Identifier: GPL-3.0-or-later
# Turing Lab - Copyright (C) 2026 Drakan
#
# Raffinamento adattivo di una mesh triangolata, solo NumPy (senza bpy).
#
# Bisezione del lato piu' lungo (Rivara): a ogni giro si segnano i lati piu' lunghi dei
# triangoli che superano il limite; poi, finche' serve, si segna anche il lato piu'
# lungo di ogni triangolo che ha un lato segnato (chiusura: la mesh resta conforme,
# senza vertici "appesi"). Ogni triangolo segnato viene diviso a meta' sul lato piu'
# lungo, e le due meta' sugli altri lati segnati: 2, 3 o 4 triangoli.
# I punti nuovi stanno sui lati vecchi, quindi la forma, i bordi aperti e gli spigoli
# vivi restano esattamente dove sono; gli angoli non scendono sotto la meta' di quelli
# di partenza. Tutto e' vettoriale: nessun ciclo Python sui lati o sui triangoli.
# (Sostituisce bisect_edges + beautify_fill della 0.1.0-0.1.1, che sulla scimmia con
# Pattern size 0,12 restava bloccato per molti minuti.)

import numpy as np

GIRI_MAX = 60


class TroppiVertici(Exception):
    def __init__(self, n):
        super().__init__(n)
        self.n = n


def _lati(T, n):
    """Lati unici: (L (k,2) ordinati, indice del lato per ogni lato di triangolo (m,3)).
    Una chiave intera per lato (lo * n + hi): molto piu' veloce di np.unique sulle righe."""
    E = np.stack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]], axis=1).reshape(-1, 2)
    lo = np.minimum(E[:, 0], E[:, 1])
    hi = np.maximum(E[:, 0], E[:, 1])
    chiavi, inv = np.unique(lo * n + hi, return_inverse=True)
    L = np.stack([chiavi // n, chiavi % n], axis=1)
    return L, inv.reshape(-1, 3)


def raffina(V, T, limite, vert_max):
    """Divide i triangoli finche' nessun lato supera 'limite'.
    Restituisce (V, T, giri). Solleva TroppiVertici se si supererebbe vert_max."""
    V = np.asarray(V, dtype=np.float64)
    T = np.asarray(T, dtype=np.int64).reshape(-1, 3)
    lim2 = float(limite) ** 2
    for giro in range(GIRI_MAX):
        if len(T) == 0:
            return V, T, giro
        L, LT = _lati(T, len(V))
        lung2 = np.einsum("ij,ij->i", V[L[:, 1]] - V[L[:, 0]], V[L[:, 1]] - V[L[:, 0]])
        lt = lung2[LT]                                   # (m,3) lunghezze dei 3 lati
        # lato piu' lungo di ogni triangolo (a parita', il primo: scelta stabile)
        lungo = np.argmax(lt, axis=1)
        idx_lungo = LT[np.arange(len(T)), lungo]
        segnato = np.zeros(len(L), dtype=bool)
        segnato[idx_lungo[lt[np.arange(len(T)), lungo] > lim2]] = True
        if not segnato.any():
            return V, T, giro
        # chiusura: chi ha un lato segnato deve dividere anche il suo lato piu' lungo
        while True:
            serve = segnato[LT].any(axis=1) & ~segnato[idx_lungo]
            if not serve.any():
                break
            segnato[idx_lungo[serve]] = True
        nuovi = int(segnato.sum())
        if len(V) + nuovi > vert_max:
            raise TroppiVertici(len(V) + nuovi)
        # punti medi dei lati segnati
        num = np.full(len(L), -1, dtype=np.int64)
        num[segnato] = len(V) + np.arange(nuovi)
        V = np.concatenate([V, 0.5 * (V[L[segnato, 0]] + V[L[segnato, 1]])])

        # ruota ogni triangolo in modo che il lato piu' lungo sia (a, b)
        rot = (lungo[:, None] + np.arange(3)[None, :]) % 3
        Tr = np.take_along_axis(T, rot, axis=1)
        LTr = np.take_along_axis(LT, rot, axis=1)       # lati (a,b), (b,c), (c,a)
        a, b, c = Tr[:, 0], Tr[:, 1], Tr[:, 2]
        m = num[LTr[:, 0]]                               # punto medio di (a,b)
        n = num[LTr[:, 1]]                               # punto medio di (b,c)
        p = num[LTr[:, 2]]                               # punto medio di (c,a)
        diviso = m >= 0
        pezzi = [T[~diviso]]
        a, b, c, m, n, p = (x[diviso] for x in (a, b, c, m, n, p))
        # meta' sinistra (a, m, c): divisa anche su (c, a) se segnato
        sx = p >= 0
        pezzi.append(np.stack([a[~sx], m[~sx], c[~sx]], axis=1))
        pezzi.append(np.stack([a[sx], m[sx], p[sx]], axis=1))
        pezzi.append(np.stack([m[sx], c[sx], p[sx]], axis=1))
        # meta' destra (m, b, c): divisa anche su (b, c) se segnato
        dx = n >= 0
        pezzi.append(np.stack([m[~dx], b[~dx], c[~dx]], axis=1))
        pezzi.append(np.stack([m[dx], b[dx], n[dx]], axis=1))
        pezzi.append(np.stack([m[dx], n[dx], c[dx]], axis=1))
        T = np.concatenate(pezzi)
    return V, T, GIRI_MAX
