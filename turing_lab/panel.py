# SPDX-License-Identifier: GPL-3.0-or-later
# Turing Lab - Copyright (C) 2026 Drakan
#
# Pannello nella barra laterale della vista 3D (scheda "Turing").

import bpy

from . import lavoro, preparazione, presets
from .a_capo import scrivi
from .operators import tr
from .properties import CTX
from .stato import SIM, STATO, in_corso


def _nascosto(ob):
    """True se l'oggetto non si vede nella vista (H, icona del monitor, collezione)."""
    try:
        return not ob.visible_get()
    except (RuntimeError, ReferenceError):
        return False


def _riga_stato(layout, chiave_testo, chiave_valori, chiave_avviso, chiave_per, ora):
    testo = STATO[chiave_testo]
    if not testo:
        return
    if ora is not None and STATO[chiave_per] not in (None, ora):
        return      # riguarda un'altra mesh
    testo = tr(testo)
    if STATO[chiave_valori]:
        try:
            testo = testo % STATO[chiave_valori]
        except (TypeError, ValueError):
            pass
    scrivi(layout, testo, 'ERROR' if STATO[chiave_avviso] else 'INFO')


class TURING_PT_main(bpy.types.Panel):
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Turing"
    bl_label = "Turing Lab"
    bl_translation_context = CTX

    def draw(self, context):
        layout = self.layout
        props = context.scene.turing_lab
        corre = in_corso()
        lav = lavoro.oggetto_lavoro(props)

        # --- mesh
        box = layout.box()
        box.label(text="Mesh", text_ctxt=CTX, icon='MESH_ICOSPHERE')
        col = box.column(align=True)
        col.prop(props, "pattern_size", text_ctxt=CTX)
        sub = col.column(align=True)
        sub.enabled = not corre
        sub.prop(props, "detail", text_ctxt=CTX)
        r = box.row(align=True)
        r.enabled = not corre
        r.prop(props, "method", expand=True, text_ctxt=CTX)
        att = context.active_object
        ora = lavoro.famiglia(att)
        # passando a un'altra mesh il pannello torna come all'inizio (i valori impostati
        # restano); tornando a quella di prima ricompare tutto
        if lav is not None and ora is not None and not corre and ora != lavoro.famiglia(lav):
            lav = None
        src = lavoro.sorgente_di(context, att, props)
        if src is None and lavoro.e_nostro(att):
            scrivi(box, tr("The original object is gone: select a mesh to prepare"),
                   'INFO')
        if src is not None and src.data is not None and len(src.data.polygons):
            aperta, _nm, area = preparazione.analisi(src.data)
            s = max(abs(v) for v in src.matrix_world.to_scale())
            metodo = props.method
            if metodo == 'AUTO':
                metodo = 'SUBDIVIDE' if aperta else 'VOXEL'
            if metodo == 'KEEP':
                stima = len(src.data.vertices)
            else:
                stima = preparazione.stima_vertici(area * s * s,
                                                   props.pattern_size / props.detail,
                                                   metodo)
            stato = tr("open") if aperta else tr("closed")
            scrivi(box, tr("%s: %s, about %d vertices") % (src.name, stato, stima),
                   'ERROR' if stima > preparazione.VERT_MAX else 'OBJECT_DATA')
            if aperta and props.method == 'VOXEL':
                scrivi(box, tr("Open mesh: Voxel is not allowed, use Split or Auto"),
                       'ERROR')
        r = box.row()
        r.enabled = not corre
        r.operator("turing_lab.prepare", text="Prepare mesh", text_ctxt=CTX,
                   icon='MOD_REMESH')
        if lav is None:
            _riga_stato(layout, "messaggio", "valori", "avviso", "per", ora)
            if att is None or att.type != 'MESH':
                scrivi(layout, tr("Select a mesh object, then Prepare mesh"), 'INFO')
            return
        scrivi(box, tr("Working mesh: %s (%d vertices)") % (lav.name,
                                                             len(lav.data.vertices)),
               'CHECKMARK')

        # --- motivo (il pulsante del preset corrispondente resta evidenziato)
        box = layout.box()
        box.label(text="Pattern", text_ctxt=CTX, icon='TEXTURE')
        gr = box.grid_flow(row_major=True, columns=3, even_columns=True, align=True)
        for k in presets.ORDINE:
            gr.operator("turing_lab.preset", text=presets.PRESET[k][0], text_ctxt=CTX,
                        depress=presets.corrisponde(props, k)).key = k
        col = box.column(align=True)
        col.prop(props, "feed", text_ctxt=CTX)
        col.prop(props, "kill", text_ctxt=CTX)
        col = box.column(align=True)
        col.enabled = not corre
        col.row(align=True).prop(props, "start", expand=True, text_ctxt=CTX)
        r = col.row(align=True)
        sub = r.row(align=True)
        sub.active = props.start == 'SPOTS'
        sub.prop(props, "seeds", text_ctxt=CTX)
        sub = r.row(align=True)
        sub.active = props.start != 'SELECTION'
        sub.prop(props, "seed", text="", text_ctxt=CTX)
        r = box.row()
        r.enabled = not corre
        r.operator("turing_lab.reset", text="Reset", text_ctxt=CTX, icon='FILE_REFRESH')

        # --- crescita
        box = layout.box()
        box.label(text="Growth", text_ctxt=CTX, icon='PHYSICS')
        if _nascosto(lav):
            # mesh di lavoro spenta (per esempio dopo aver cancellato la scultura):
            # pulsante ben visibile per riaccenderla
            col = box.column()
            col.scale_y = 1.3
            col.alert = True
            col.operator("turing_lab.show_work", text="Show working mesh", text_ctxt=CTX,
                         icon='HIDE_OFF')
        col = box.column()
        col.scale_y = 1.4
        if corre:
            col.operator("turing_lab.stop", text="Stop", text_ctxt=CTX, icon='PAUSE')
        else:
            col.operator("turing_lab.play", text="Play", text_ctxt=CTX, icon='PLAY')
        r = box.row(align=True)
        r.enabled = not corre
        r.operator("turing_lab.step", text="Step", text_ctxt=CTX, icon='FRAME_NEXT')
        r.prop(props, "step_count", text="", text_ctxt=CTX)
        box.prop(props, "play_steps", text_ctxt=CTX)
        gs = SIM.get(lav.name)
        if gs is not None:
            riga = tr("Step %d") % gs.passi
            if STATO["velocita"] > 0:
                riga += "  ·  " + tr("%.0f steps/s") % STATO["velocita"]
            scrivi(box, riga)
            if gs.diagnosi is not None:
                scrivi(box, tr("%d substeps, %.1f vertices per pattern")
                       % (gs.diagnosi.n_sub, gs.diagnosi.dettaglio))
        _riga_stato(box, "messaggio", "valori", "avviso", "per", ora)
        if corre:
            scrivi(box, tr("Esc in the 3D view stops"), 'INFO')
        box.operator("turing_lab.show_colors", text="Colors in Solid view", text_ctxt=CTX,
                     icon='COLOR')

        # --- scultura
        box = layout.box()
        box.enabled = not corre
        box.label(text="Sculpture", text_ctxt=CTX, icon='MOD_SOLIDIFY')
        box.row().prop(props, "mode", expand=True, text_ctxt=CTX)
        col = box.column(align=True)
        col.prop(props, "threshold", text_ctxt=CTX)
        col.prop(props, "smooth", text_ctxt=CTX)
        if props.mode == 'RELIEF':
            col.prop(props, "height", text_ctxt=CTX)
        else:
            col.prop(props, "min_island", text_ctxt=CTX)
        box.prop(props, "invert", text_ctxt=CTX)
        r = box.row(align=True)
        r.prop(props, "use_solidify", text_ctxt=CTX)
        sub = r.row(align=True)
        sub.active = props.use_solidify
        sub.prop(props, "thickness", text="", text_ctxt=CTX)
        col = box.column()
        col.scale_y = 1.3
        col.operator("turing_lab.sculpt", text="Make sculpture", text_ctxt=CTX,
                     icon='SCULPTMODE_HLT')
        _riga_stato(box, "scultura", "scultura_valori", "scultura_avviso",
                    "scultura_per", ora)


CLASSI = (TURING_PT_main,)
