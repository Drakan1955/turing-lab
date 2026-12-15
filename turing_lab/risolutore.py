# SPDX-License-Identifier: GPL-3.0-or-later
# Turing Lab - Copyright (C) 2026 Drakan
#
# Reazione-diffusione di Gray-Scott sui vertici di una mesh (solo NumPy, senza bpy).
#
#   dA/dt = DA * lap(A) - A*B^2 + F*(1 - A)
#   dB/dt = DB * lap(B) + A*B^2 - (k + F)*B
#
# Laplaciano: per ogni vertice i,  lap(u)_i = (4 / grado_i) * somma_j (u_j - u_i) / l_ij^2
# (l_ij = lunghezza del lato). Su una griglia regolare, quadrata o triangolare, coincide
# con il laplaciano continuo; i pesi 1/l^2 tengono conto dei lati diagonali.
#
# Grandezza del motivo indipendente dalla risoluzione: le diffusioni sono in unita' del
# mondo, DA = KAPPA * lambda^2 (lambda = "Pattern size", distanza tipica fra due macchie o
# fra due strisce), quindi il motivo ha la stessa grandezza qualunque sia la densita' dei
# vertici. La stabilita' e' garantita dai sottopassi: il passo di tempo (1, nelle unita'
# classiche di Gray-Scott) e' diviso in n_sub parti in modo che il coefficiente di
# diffusione di ogni vertice resti <= C_MAX; con C_MAX <= 1 ogni sottopasso di diffusione
# e' una media pesata (principio del massimo), quindi non puo' esplodere. I rari vertici
# con lati molto piu' corti della media sono limitati localmente allo stesso valore.

import math

import numpy as np

# Calibrazione (misurata con la FFT su griglie periodiche, vedi NOTE_AVANZAMENTO.md):
# con DA = KAPPA * lambda^2 la lunghezza d'onda dominante del preset Labyrinth e' lambda.
KAPPA = 0.00118
DB_SU_DA = 0.5
C_MAX = 0.8          # coefficiente di diffusione massimo per sottopasso
NSUB_MAX = 64        # oltre, il motivo viene ridotto (avviso)
DETTAGLIO_MIN = 5.0  # vertici per lunghezza d'onda sotto i quali il motivo non si vede


class Rete:
    """Grafo della mesh: lati, pesi 1/l^2, fattore 4/grado, scala dei lati."""

    def __init__(self, n, lati, lunghezze):
        lati = np.asarray(lati, dtype=np.int64).reshape(-1, 2)
        lung = np.asarray(lunghezze, dtype=np.float64)
        self.n = int(n)
        med = float(np.median(lung)) if len(lung) else 1.0
        lung = np.maximum(lung, 0.25 * med)   # lati degeneri: accoppiamento limitato
        self.e0 = lati[:, 0]
        self.e1 = lati[:, 1]
        self.w = 1.0 / lung ** 2
        grado = (np.bincount(self.e0, minlength=self.n)
                 + np.bincount(self.e1, minlength=self.n)).astype(np.float64)
        self.grado = grado
        self.fatt = 4.0 / np.maximum(grado, 1.0)
        somma_w = (np.bincount(self.e0, self.w, self.n)
                   + np.bincount(self.e1, self.w, self.n))
        self.K = self.fatt * somma_w          # coefficiente per DA = 1 e dt = 1
        self.h_media = float(np.mean(lung)) if len(lung) else 1.0
        self.lung = lung

    @classmethod
    def da_mesh(cls, V, lati):
        V = np.asarray(V, dtype=np.float64)
        lati = np.asarray(lati, dtype=np.int64).reshape(-1, 2)
        lung = np.linalg.norm(V[lati[:, 1]] - V[lati[:, 0]], axis=1)
        return cls(len(V), lati, lung)

    def lap(self, u):
        d = self.w * (u[self.e1] - u[self.e0])
        return self.fatt * (np.bincount(self.e0, d, self.n)
                            - np.bincount(self.e1, d, self.n))

    def dilata(self, maschera, anelli):
        """Allarga una maschera booleana di 'anelli' vertici vicini."""
        m = maschera.copy()
        for _ in range(int(anelli)):
            nuovo = m.copy()
            nuovo[self.e1[m[self.e0]]] = True
            nuovo[self.e0[m[self.e1]]] = True
            if nuovo.sum() == m.sum():
                break
            m = nuovo
        return m

    def leviga(self, u, passate, forza=0.5):
        """Levigatura di un campo scalare (media con i vicini)."""
        u = np.asarray(u, dtype=np.float64).copy()
        uno = np.ones(len(self.e0))
        cont = np.bincount(self.e0, uno, self.n) + np.bincount(self.e1, uno, self.n)
        cont = np.maximum(cont, 1.0)
        for _ in range(int(passate)):
            s = np.bincount(self.e0, u[self.e1], self.n) + np.bincount(self.e1, u[self.e0],
                                                                       self.n)
            u = (1.0 - forza) * u + forza * np.where(cont > 0, s / cont, u)
        return u


class Diagnosi:
    """Esito della scelta dei sottopassi, per il pannello."""

    def __init__(self, n_sub, dettaglio, ridotto, grossolano):
        self.n_sub = n_sub                # sottopassi per passo
        self.dettaglio = dettaglio        # vertici per lunghezza d'onda (medio)
        self.ridotto = ridotto            # True: superato NSUB_MAX, motivo piu' piccolo
        self.grossolano = grossolano      # True: troppo pochi vertici per il motivo


class GrayScott:
    """Stato della simulazione su una Rete."""

    def __init__(self, rete, A=None, B=None):
        self.rete = rete
        n = rete.n
        self.A = np.ones(n) if A is None else np.asarray(A, dtype=np.float64).copy()
        self.B = np.zeros(n) if B is None else np.asarray(B, dtype=np.float64).copy()
        self.passi = 0
        self.F = 0.029
        self.k = 0.057
        self.lam = 1.0
        self.diagnosi = None
        self._chiave = None

    def imposta(self, lam, F, k):
        """Parametri; ricalcola i sottopassi solo se cambia la grandezza del motivo."""
        self.F = float(F)
        self.k = float(k)
        if self._chiave == float(lam):
            return self.diagnosi
        self._chiave = float(lam)
        self.lam = float(lam)
        r = self.rete
        DA = KAPPA * self.lam ** 2
        coeff = DA * r.K
        attivi = coeff[r.grado > 0]
        rif = float(np.percentile(attivi, 95)) if len(attivi) else 0.0
        n_sub = max(1, int(math.ceil(rif / C_MAX)))
        ridotto = n_sub > NSUB_MAX
        n_sub = min(n_sub, NSUB_MAX)
        dt = 1.0 / n_sub
        # limite locale (lati molto corti) e globale (oltre NSUB_MAX)
        self._scala = np.minimum(1.0, C_MAX / np.maximum(coeff * dt, 1e-30))
        self.DA = DA
        self.DB = DA * DB_SU_DA
        self.n_sub = n_sub
        self.dt = dt
        dettaglio = self.lam / max(r.h_media, 1e-12)
        self.diagnosi = Diagnosi(n_sub, dettaglio, ridotto, dettaglio < DETTAGLIO_MIN)
        return self.diagnosi

    def passo(self, quanti=1):
        r = self.rete
        A, B = self.A, self.B
        dt, F, k = self.dt, self.F, self.k
        cA = dt * self.DA * self._scala
        cB = dt * self.DB * self._scala
        for _ in range(int(quanti) * self.n_sub):
            ABB = A * B * B
            lA = r.lap(A)
            lB = r.lap(B)
            A += cA * lA + dt * (F * (1.0 - A) - ABB)
            B += cB * lB + dt * (ABB - (k + F) * B)
        np.clip(A, 0.0, 1.0, out=A)
        np.clip(B, 0.0, 1.0, out=B)
        self.passi += int(quanti)

    def campo(self):
        """B normalizzato fra 0 e 1 (percentili 1-99), per colore, rilievo e trafori."""
        B = self.B
        lo, hi = np.percentile(B, [1.0, 99.0])
        if hi - lo < 1e-6:
            return np.zeros_like(B)
        return np.clip((B - lo) / (hi - lo), 0.0, 1.0)

    def vivo(self):
        """False se il motivo si e' spento (B quasi nullo ovunque)."""
        return float(self.B.max()) > 0.02


def semina(rete, n_vertici, lam, quanti, seme, maschera=None, raggio=0.3):
    """Stato iniziale: A=1, B=0, con macchie di innesco (A=0,5, B=0,25) di raggio
    raggio*lambda, misurato lungo la mesh (anelli di vertici vicini), attorno a 'quanti'
    vertici casuali oppure attorno ai vertici della maschera.
    Restituisce (A, B, numero di macchie)."""
    n = int(n_vertici)
    rng = np.random.default_rng(int(seme))
    A = np.ones(n)
    B = np.zeros(n)
    anelli = max(1, int(math.ceil(raggio * lam / max(rete.h_media, 1e-12))))
    if maschera is not None and np.any(maschera):
        centri = np.asarray(maschera, dtype=bool)
        macchie = -1
    else:
        quanti = max(1, min(int(quanti), n))
        centri = np.zeros(n, dtype=bool)
        centri[rng.choice(n, size=quanti, replace=False)] = True
        macchie = quanti
    dentro = rete.dilata(centri, anelli)
    A[dentro] = 0.5
    B[dentro] = 0.25
    # un poco di rumore rompe le simmetrie
    rumore = rng.uniform(-0.01, 0.01, size=n)
    B[dentro] = np.clip(B[dentro] + rumore[dentro], 0.0, 1.0)
    return A, B, macchie


def inneschi_ovunque(area, lam):
    """Numero di inneschi per partire 'ovunque': circa uno ogni due celle del motivo."""
    return max(1, int(0.5 * area / max(lam * lam, 1e-12)))
