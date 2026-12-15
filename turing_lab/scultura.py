# SPDX-License-Identifier: GPL-3.0-or-later
# Turing Lab - Copyright (C) 2026 Drakan
#
# Dal motivo alla scultura:
#   - Relief: i vertici della mesh di lavoro si spostano lungo le normali; il profilo e'
#     un gradino morbido attorno alla soglia (cime piatte, fianchi dolci);
#   - Holes: la mesh viene tagliata lungo l'isolinea campo = soglia (marching triangles,
#     bordo pulito); le isole piccole vengono tolte e si conta quante parti restano.
# Il risultato e' un oggetto a parte ("<lavoro> Relief" / "<lavoro> Holes"), aggiornato
# a ogni nuova costruzione, con un modificatore Solidify (Even Thickness spento).

import bpy
import numpy as np

from . import isolinea, maglia
from .lavoro import RUOLO
from .stato import Errore

NOME_SOLIDIFY = "TL Solidify"
LARGHEZZA_GRADINO = 0.3
PASSATE_FIANCHI = 3


def _gradino(f, soglia):
    a = soglia - LARGHEZZA_GRADINO
    b = soglia + LARGHEZZA_GRADINO
    t = np.clip((f - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def mostra(context, ob, visibile):
    try:
        ob.hide_set(not visibile, view_layer=context.view_layer)
    except (RuntimeError, TypeError):
        pass


def _oggetto_risultato(context, lavoro, modo):
    nome = lavoro.name + (" Relief" if modo == 'RELIEF' else " Holes")
    ob = bpy.data.objects.get(nome)
    if ob is not None and (ob.type != 'MESH' or ob.get(RUOLO) != "result"):
        ob = None
        nome = nome + " TL"
    if ob is None:
        me = bpy.data.meshes.new(nome)
        ob = bpy.data.objects.new(nome, me)
        collezioni = [c for c in lavoro.users_collection if c.library is None]
        (collezioni[0] if collezioni else context.scene.collection).objects.link(ob)
        ob[RUOLO] = "result"
    return ob


def _solidify(ob, props):
    mod = ob.modifiers.get(NOME_SOLIDIFY)
    if not props.use_solidify or props.thickness <= 0.0:
        if mod is not None:
            ob.modifiers.remove(mod)
        return
    if mod is None:
        mod = ob.modifiers.new(NOME_SOLIDIFY, 'SOLIDIFY')
    mod.thickness = props.thickness
    mod.offset = -1.0
    mod.use_even_offset = False
    mod.use_quality_normals = True


def costruisci(context, props, lavoro, gs):
    """Crea o aggiorna la scultura. Restituisce (oggetto, testo, valori, avviso)."""
    me = lavoro.data
    V = maglia.vertici(me)
    T = maglia.triangoli(me)
    f = gs.rete.leviga(gs.campo(), props.smooth)
    if props.invert:
        f = 1.0 - f
    if float(f.max() - f.min()) < 1e-3:
        raise Errore("There is no pattern yet: press Play or Step first")

    if props.mode == 'RELIEF':
        N = maglia.normali_vertici(me)
        # anche lo spostamento viene levigato: i fianchi ripidi restano senza gradini
        d = gs.rete.leviga(_gradino(f, props.threshold), PASSATE_FIANCHI)
        V2 = V + N * (props.height * d)[:, None]
        T2 = T
        testo, valori, avviso = "Relief ready: %d vertices", (len(V2),), False
    else:
        V1, T1, _ = isolinea.taglia(V, T, f - props.threshold)
        if len(T1) == 0:
            raise Errore("Nothing is left at this Threshold: lower it or use Invert")
        V2, T2, tolte, restano = isolinea.togli_isole(V1, T1, props.min_island / 100.0)
        if restano > 1:
            testo = ("Small islands removed: %d. Separate pieces left: %d, the sculpture "
                     "is not in one piece (raise Min island, or change Threshold or "
                     "Invert)")
            valori, avviso = (tolte, restano), True
        else:
            testo, valori, avviso = ("Holes ready, in one piece. Small islands "
                                     "removed: %d"), (tolte,), False

    ob = _oggetto_risultato(context, lavoro, props.mode)
    maglia.scrivi(ob.data, V2, T2)
    _solidify(ob, props)
    props.result_name = ob.name
    mostra(context, ob, True)
    mostra(context, lavoro, False)
    try:
        for o in context.selected_objects:
            o.select_set(False)
        ob.select_set(True)
        context.view_layer.objects.active = ob
    except (RuntimeError, AttributeError):
        pass
    return ob, testo, valori, avviso
