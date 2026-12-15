# SPDX-License-Identifier: GPL-3.0-or-later
# Turing Lab - Copyright (C) 2026 Drakan
#
# Preparazione della mesh di lavoro: copia della mesh valutata (con i modificatori) in
# coordinate del mondo, poi
#   - Voxel: Remesh a voxel di lato h = Pattern size / Detail (solo mesh chiuse: su una
#     mesh aperta il voxel chiuderebbe i bordi o raddoppierebbe la superficie);
#   - Subdivide: bisezione del lato piu' lungo finche' nessun lato supera 1,4 h
#     (raffina.py; bordi aperti e spigoli vivi restano dove sono);
#   - Keep: solo triangolazione.
# Il risultato e' sempre triangolato (serve al taglio lungo l'isolinea).

import bmesh
import bpy
import numpy as np

from . import maglia, raffina
from .stato import Errore

VERT_MAX = 300_000
LUNGO = 1.4           # i lati piu' lunghi di LUNGO * h vengono divisi


def mesh_mondo(context, src):
    """Copia della mesh valutata dell'oggetto, in coordinate del mondo."""
    dg = context.evaluated_depsgraph_get()
    ev = src.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=False, depsgraph=dg)
    me.transform(src.matrix_world)
    if src.matrix_world.determinant() < 0:      # oggetto specchiato: le normali
        me.flip_normals()                       # resterebbero rivolte all'interno
    return me


def analisi(me):
    """(aperta, non_manifold, area) di una mesh."""
    n_lati = len(me.edges)
    if n_lati == 0 or len(me.polygons) == 0:
        return False, False, 0.0
    idx = np.empty(len(me.loops), dtype=np.int64)
    me.loops.foreach_get("edge_index", idx)
    uso = np.bincount(idx, minlength=n_lati)
    aree = np.empty(len(me.polygons))
    me.polygons.foreach_get("area", aree)
    return bool((uso == 1).any() or (uso == 0).any()), bool((uso > 2).any()), \
        float(aree.sum())


# vertici per (area / h^2), misurati: il Voxel ne da' circa 1,5, la suddivisione circa 1,3
FATTORE_STIMA = {'VOXEL': 1.5, 'SUBDIVIDE': 1.3, 'KEEP': 0.0}


def stima_vertici(area, h, metodo='VOXEL'):
    return int(FATTORE_STIMA.get(metodo, 1.5) * area / (h * h))


def _voxel(context, me, h):
    tmp = bpy.data.objects.new("TL tmp remesh", me)
    context.scene.collection.objects.link(tmp)
    try:
        mod = tmp.modifiers.new("TL Remesh", 'REMESH')
        mod.mode = 'VOXEL'
        mod.voxel_size = h
        mod.adaptivity = 0.0
        mod.use_smooth_shade = True
        dg = context.evaluated_depsgraph_get()
        dg.update()
        nuovo = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg),
                                                preserve_all_data_layers=False,
                                                depsgraph=dg)
    finally:
        bpy.data.objects.remove(tmp)
    return nuovo


def _suddividi(me, h):
    """Bisezione del lato piu' lungo finche' nessun lato supera LUNGO * h (raffina.py,
    tutto vettoriale). La mesh deve essere gia' triangolata."""
    V = maglia.vertici(me)
    T = maglia.triangoli(me)
    try:
        V, T, _giri = raffina.raffina(V, T, LUNGO * h, VERT_MAX)
    except raffina.TroppiVertici as e:
        raise Errore("Too many vertices (%d): raise Pattern size or lower Detail "
                     "(limit %d)", (e.n, VERT_MAX))
    maglia.scrivi(me, V, T)


def prepara(context, src, h, metodo):
    """Nuova mesh di lavoro triangolata. Restituisce (mesh, metodo usato, aperta)."""
    me = mesh_mondo(context, src)
    try:
        if len(me.polygons) == 0:
            raise Errore("The object has no faces")
        aperta, _non_manifold, area = analisi(me)
        if metodo == 'AUTO':
            metodo = 'SUBDIVIDE' if aperta else 'VOXEL'
        if metodo == 'VOXEL' and aperta:
            raise Errore("This mesh is open: Voxel would close its borders or double "
                         "the surface. Use Split (or Auto)")
        if metodo in {'VOXEL', 'SUBDIVIDE'}:
            stima = stima_vertici(area, h, metodo)
            if stima > VERT_MAX:
                raise Errore("About %d vertices needed: raise Pattern size or lower "
                             "Detail (limit %d)", (stima, VERT_MAX))
        if metodo == 'VOXEL':
            nuovo = _voxel(context, me, h)
            bpy.data.meshes.remove(me)
            me = nuovo
            if len(me.polygons) == 0:
                raise Errore("Voxel remesh gave an empty mesh: the object is too thin "
                             "for this Pattern size. Use Split")
        bm = bmesh.new()
        try:
            bm.from_mesh(me)
            bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY',
                                  ngon_method='BEAUTY')
            bm.to_mesh(me)
        finally:
            bm.free()
        me.update()
        if metodo == 'SUBDIVIDE':
            _suddividi(me, h)
        if len(me.vertices) > VERT_MAX:
            raise Errore("Too many vertices (%d): raise Pattern size or lower "
                         "Detail (limit %d)", (len(me.vertices), VERT_MAX))
        return me, metodo, aperta
    except Exception:
        if me.users == 0:
            bpy.data.meshes.remove(me)
        raise
