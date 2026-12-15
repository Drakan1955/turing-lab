# SPDX-License-Identifier: GPL-3.0-or-later
# Turing Lab - Copyright (C) 2026 Drakan
#
# L'oggetto di lavoro (la mesh preparata su cui cresce il motivo) e la sua simulazione.
# La simulazione vive in memoria (stato.SIM) e viene copiata negli attributi della mesh
# a ogni aggiornamento della vista, quindi si ritrova dopo Ctrl+Z o riaprendo il file.

import bpy

from . import isolinea, maglia, risolutore
from .stato import SIM, Errore

RUOLO = "turing_lab_role"
SORGENTE = "turing_lab_source"


def oggetto_lavoro(props):
    ob = bpy.data.objects.get(props.work_name) if props.work_name else None
    if ob is None or ob.type != 'MESH' or ob.get(RUOLO) != "work":
        return None
    return ob


def e_nostro(ob):
    return ob is not None and ob.get(RUOLO) in {"work", "result"}


def famiglia(ob):
    """Nome dell'originale a cui appartiene l'oggetto: la mesh stessa, oppure quella da
    cui vengono la mesh di lavoro o la scultura. None se non e' una mesh. Serve al
    pannello per non mostrare i dati di una mesh quando se ne seleziona un'altra."""
    if ob is None or ob.type != 'MESH':
        return None
    if ob.get(RUOLO) == "result":
        for o in bpy.data.objects:
            if o.get(RUOLO) == "work" and ob.name.startswith(o.name + " "):
                return o.get(SORGENTE, ob.name)
    if ob.get(RUOLO) == "work":
        return ob.get(SORGENTE, ob.name)
    return ob.name


def sorgente_di(context, ob, props):
    """L'oggetto da cui preparare: quello attivo, oppure, se attivo e' la mesh di lavoro
    o la scultura, l'originale da cui era stata preparata. None se non c'e' piu'."""
    if ob is None or ob.type != 'MESH':
        return None
    if not e_nostro(ob):
        return ob
    lav = ob if ob.get(RUOLO) == "work" else oggetto_lavoro(props)
    if lav is None:
        return None
    src = bpy.data.objects.get(lav.get(SORGENTE, ""))
    if (src is None or src.type != 'MESH' or e_nostro(src)
            or src.name not in context.view_layer.objects):
        return None
    return src


def precedenti(src):
    """Mesh di lavoro e sculture gia' fatte dallo stesso originale."""
    lavori = [o for o in bpy.data.objects
              if o.get(RUOLO) == "work" and o.get(SORGENTE) == src.name]
    nomi = tuple(o.name + " " for o in lavori)
    return lavori + [o for o in bpy.data.objects
                     if o.get(RUOLO) == "result" and nomi and o.name.startswith(nomi)]


def crea_lavoro(context, src, me):
    nome = src.name + " Turing"
    ob = bpy.data.objects.new(nome, me)
    collezioni = [c for c in src.users_collection if c.library is None]
    (collezioni[0] if collezioni else context.scene.collection).objects.link(ob)
    ob[RUOLO] = "work"
    ob[SORGENTE] = src.name
    if not me.materials:
        me.materials.append(maglia.materiale_anteprima())
    return ob


def _rete(me):
    return risolutore.Rete.da_mesh(maglia.vertici(me), maglia.lati(me))


def simulazione(ob, props):
    """La simulazione dell'oggetto di lavoro: dalla memoria, se coincide con la mesh;
    altrimenti dagli attributi; altrimenti nuova, con le macchie di innesco."""
    me = ob.data
    gs = SIM.get(ob.name)
    passi_mesh = int(me.get(maglia.CHIAVE_PASSI, -1))
    if gs is not None and (gs.rete.n != len(me.vertices) or gs.passi != passi_mesh):
        gs = None                       # mesh modificata, o Ctrl+Z
    if gs is None:
        if len(me.vertices) == 0:
            raise Errore("The working mesh is empty")
        rete = _rete(me)
        letto = maglia.leggi_stato(me)
        if letto is not None:
            A, B, passi = letto
            gs = risolutore.GrayScott(rete, A, B)
            gs.passi = passi
        else:
            gs = risolutore.GrayScott(rete)
            _semina(ob, gs, props)
            SIM[ob.name] = gs
            gs.imposta(props.pattern_size, props.feed, props.kill)
            aggiorna(ob, gs)
            return gs
        SIM[ob.name] = gs
    gs.imposta(props.pattern_size, props.feed, props.kill)
    return gs


def _semina(ob, gs, props, rigido=False):
    """Macchie di innesco. Con l'avvio Selezione e nessun vertice selezionato: errore
    se richiesto da Reset (rigido), altrimenti (mesh appena preparata) macchie casuali.
    Restituisce False se e' stato usato questo ripiego."""
    me = ob.data
    maschera = None
    quanti = props.seeds
    if props.start == 'SELECTION':
        maschera = maglia.selezione(me)
        if not maschera.any():
            if rigido:
                raise Errore("Start is Selection, but no vertex of the working mesh is "
                             "selected (select them in Edit Mode)")
            maschera = None
    elif props.start == 'EVERYWHERE':
        area = float(isolinea.aree(maglia.vertici(me), maglia.triangoli(me)).sum())
        quanti = risolutore.inneschi_ovunque(area, props.pattern_size)
    A, B, _ = risolutore.semina(gs.rete, len(me.vertices), props.pattern_size,
                                quanti, props.seed, maschera)
    gs.A, gs.B, gs.passi = A, B, 0
    return maschera is not None or props.start != 'SELECTION'


def ricomincia(ob, props):
    gs = simulazione(ob, props)
    _semina(ob, gs, props, rigido=True)
    aggiorna(ob, gs)
    return gs


def aggiorna(ob, gs):
    """Colore di anteprima e stato negli attributi."""
    me = ob.data
    maglia.salva_stato(me, gs.A, gs.B, gs.passi)
    maglia.colora(me, gs.campo())


def dimentica(nome):
    SIM.pop(nome, None)
