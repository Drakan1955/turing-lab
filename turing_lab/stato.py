# SPDX-License-Identifier: GPL-3.0-or-later
# Turing Lab - Copyright (C) 2026 Drakan
#
# Stato condiviso tra operatori e pannello (solo in memoria, per la sessione di Blender).
#
# - attivo / battito: la crescita con l'operatore modale e' in corso; il timer scrive il
#   battito a ogni giro. Se il battito e' fermo da piu' di BATTITO_MAX secondi la crescita
#   e' considerata abbandonata (pannello e pulsanti tornano liberi);
# - gettone: identifica la crescita in corso (Stop o una nuova crescita fermano la
#   precedente);
# - sim: simulazioni in memoria, per nome dell'oggetto di lavoro. Lo stato vero resta
#   anche negli attributi della mesh ("TL A", "TL B"), quindi sopravvive al salvataggio;
# - velocita', diagnosi: ultime misure, solo per il pannello;
# - messaggio / valori / avviso: ultima riga di stato da mostrare.
# Gli oggetti si ricordano per NOME (dopo Ctrl+Z i riferimenti non sono piu' validi).

import time

BATTITO_MAX = 10.0

STATO = {
    "attivo": False,
    "battito": 0.0,
    "gettone": None,
    "ferma": False,
    "velocita": 0.0,
    "messaggio": "",
    "per": None,             # originale a cui si riferisce il messaggio
    "scultura_per": None,
    "valori": (),
    "avviso": False,
    "scultura": "",          # ultima riga sull'esito della scultura
    "scultura_valori": (),
    "scultura_avviso": False,
}

SIM = {}


class Errore(Exception):
    def __init__(self, testo, valori=()):
        super().__init__(testo)
        self.testo = testo
        self.valori = tuple(valori)


def in_corso():
    return STATO["attivo"] and (time.monotonic() - STATO["battito"]) < BATTITO_MAX


def azzera_esecuzione():
    STATO.update(attivo=False, gettone=None, ferma=False)


def _soggetto():
    """L'originale dell'oggetto attivo quando il messaggio viene scritto."""
    import bpy
    from .lavoro import famiglia
    try:
        return famiglia(bpy.context.view_layer.objects.active)
    except (AttributeError, ReferenceError, RuntimeError):
        return None


def messaggio(testo, valori=(), avviso=False):
    STATO.update(messaggio=testo, valori=tuple(valori), avviso=avviso, per=_soggetto())


def messaggio_scultura(testo, valori=(), avviso=False):
    STATO.update(scultura=testo, scultura_valori=tuple(valori), scultura_avviso=avviso,
                 scultura_per=_soggetto())


def azzera_tutto():
    STATO["gettone"] = None
    azzera_esecuzione()
    SIM.clear()
    messaggio("")
    messaggio_scultura("")
