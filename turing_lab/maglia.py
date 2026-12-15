# SPDX-License-Identifier: GPL-3.0-or-later
# Turing Lab - Copyright (C) 2026 Drakan
#
# Lettura e scrittura delle mesh con foreach_get/foreach_set (veloce anche con centinaia
# di migliaia di vertici), attributi della simulazione, colore e materiale di anteprima.

import bpy
import numpy as np

ATTR_A = "TL A"
ATTR_B = "TL B"
ATTR_COLORE = "TL Pattern"
NOME_MATERIALE = "TL Pattern"
CHIAVE_PASSI = "turing_lab_steps"

# colori della rampa di anteprima (lineari): fondo scuro e motivo chiaro
COL0 = np.array([0.012, 0.035, 0.06, 1.0])
COL1 = np.array([0.95, 0.72, 0.42, 1.0])


def vertici(me):
    V = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", V)
    return V.reshape(-1, 3)


def lati(me):
    E = np.empty(len(me.edges) * 2, dtype=np.int64)
    me.edges.foreach_get("vertices", E)
    return E.reshape(-1, 2)


def triangoli(me):
    """Triangoli della mesh (la mesh di lavoro e' sempre triangolata)."""
    tot = np.empty(len(me.polygons), dtype=np.int64)
    me.polygons.foreach_get("loop_total", tot)
    if len(tot) and (tot != 3).any():
        raise ValueError("mesh not triangulated")
    L = np.empty(len(me.loops), dtype=np.int64)
    me.loops.foreach_get("vertex_index", L)
    return L.reshape(-1, 3)


def normali_vertici(me):
    N = np.empty(len(me.vertices) * 3)
    me.vertex_normals.foreach_get("vector", N)
    return N.reshape(-1, 3)


def selezione(me):
    s = np.zeros(len(me.vertices), dtype=bool)
    me.vertices.foreach_get("select", s)
    return s


def scrivi(me, V, T, liscia=True):
    """Riempie una mesh vuota (o svuotata) con vertici V e triangoli T."""
    V = np.asarray(V, dtype=np.float64)
    T = np.asarray(T, dtype=np.int64).reshape(-1, 3)
    me.clear_geometry()
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.ravel())
    me.loops.add(len(T) * 3)
    me.loops.foreach_set("vertex_index", T.ravel())
    me.polygons.add(len(T))
    me.polygons.foreach_set("loop_start", np.arange(0, len(T) * 3, 3))
    me.update(calc_edges=True)
    if liscia and len(T):
        me.polygons.foreach_set("use_smooth", np.ones(len(T), dtype=bool))
    me.update()


def sposta_vertici(me, V):
    me.vertices.foreach_set("co", np.asarray(V, dtype=np.float64).ravel())
    me.update()


def _attributo_float(me, nome):
    a = me.attributes.get(nome)
    if a is not None and (a.data_type != 'FLOAT' or a.domain != 'POINT'):
        me.attributes.remove(a)
        a = None
    if a is None:
        a = me.attributes.new(nome, 'FLOAT', 'POINT')
    return a


def salva_stato(me, A, B, passi):
    _attributo_float(me, ATTR_A).data.foreach_set("value", np.asarray(A, np.float32))
    _attributo_float(me, ATTR_B).data.foreach_set("value", np.asarray(B, np.float32))
    me[CHIAVE_PASSI] = int(passi)


def leggi_stato(me):
    """(A, B, passi) dagli attributi, oppure None."""
    a = me.attributes.get(ATTR_A)
    b = me.attributes.get(ATTR_B)
    if a is None or b is None or len(a.data) != len(me.vertices):
        return None
    A = np.empty(len(me.vertices), dtype=np.float32)
    B = np.empty(len(me.vertices), dtype=np.float32)
    a.data.foreach_get("value", A)
    b.data.foreach_get("value", B)
    return A.astype(np.float64), B.astype(np.float64), int(me.get(CHIAVE_PASSI, 0))


def colora(me, campo):
    """Colore di anteprima dal campo normalizzato 0-1."""
    ca = me.color_attributes.get(ATTR_COLORE)
    if ca is not None and (ca.data_type != 'FLOAT_COLOR' or ca.domain != 'POINT'):
        me.color_attributes.remove(ca)
        ca = None
    if ca is None:
        ca = me.color_attributes.new(ATTR_COLORE, 'FLOAT_COLOR', 'POINT')
    f = np.asarray(campo, dtype=np.float64)[:, None]
    col = COL0[None, :] + f * (COL1 - COL0)[None, :]
    ca.data.foreach_set("color", col.astype(np.float32).ravel())
    try:
        me.color_attributes.active_color = ca
        me.color_attributes.render_color_index = me.color_attributes.find(ATTR_COLORE)
    except (AttributeError, TypeError):
        pass
    me.update()


def materiale_anteprima():
    """Materiale che mostra il colore del motivo (Material Preview e render)."""
    mat = bpy.data.materials.get(NOME_MATERIALE)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(NOME_MATERIALE)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf is None:
        return mat
    nodo = nt.nodes.new("ShaderNodeVertexColor")
    nodo.layer_name = ATTR_COLORE
    nodo.location = (bsdf.location.x - 300, bsdf.location.y)
    nt.links.new(nodo.outputs["Color"], bsdf.inputs["Base Color"])
    rough = bsdf.inputs.get("Roughness")
    if rough is not None:
        rough.default_value = 0.6
    return mat
