# SPDX-License-Identifier: GPL-3.0-or-later
# Turing Lab - Copyright (C) 2026 Drakan
#
# Operatori: preparazione della mesh, preset, crescita (Play modale con timer, Step),
# Stop, Reset, scultura, colori nella vista Solid.
#
# Play e' un operatore modale con timer: a ogni giro calcola alcuni passi (circa 60 ms),
# aggiorna colore e attributi e scrive il "battito" nello stato condiviso.
# Nessun handler globale: se Blender elimina l'operatore (per esempio aprendo un altro
# file) chiama cancel(), che azzera lo stato; se anche questo mancasse, dopo 10 secondi
# senza battito il pannello considera la crescita abbandonata.
# Da script (senza finestra) Play.execute() calcola "Steps per Play" passi in una volta;
# Step e' sempre un operatore normale (execute).

import time

import bpy
from bpy.app.translations import pgettext_iface as iface_
from bpy.props import IntProperty, StringProperty

from . import lavoro, preparazione, presets, scultura
from .properties import CTX
from .stato import (STATO, Errore, azzera_esecuzione, in_corso, messaggio,
                    messaggio_scultura)

try:
    from bpy.app.translations import pgettext_rpt as _rpt
except ImportError:
    _rpt = iface_

TEMPO_GIRO = 0.06            # secondi di calcolo per ogni giro del timer


def tr(testo):
    return iface_(testo, CTX)


def rpt_(testo):
    return _rpt(testo, CTX)


def _testo(testo, valori):
    return rpt_(testo) % tuple(valori) if valori else rpt_(testo)


def riporta_errore(op, e):
    messaggio(e.testo, e.valori, avviso=True)
    op.report({'ERROR'}, _testo(e.testo, e.valori))
    return {'CANCELLED'}


def ridisegna(context):
    wm = context.window_manager
    for win in wm.windows:
        for area in win.screen.areas:
            if area.type in {'VIEW_3D', 'STATUSBAR'}:
                area.tag_redraw()


def undo_push(testo):
    try:
        bpy.ops.ed.undo_push(message=testo)
    except RuntimeError:
        pass


def _lavoro_o_errore(props):
    ob = lavoro.oggetto_lavoro(props)
    if ob is None:
        raise Errore("Prepare a mesh first (select a mesh object and press Prepare)")
    return ob


def _prima_di_crescere(context, props, ob):
    """Mostra la mesh di lavoro e nasconde l'ultima scultura (si sovrapporrebbero)."""
    scultura.mostra(context, ob, True)
    ris = bpy.data.objects.get(props.result_name) if props.result_name else None
    if ris is not None and ris.get(lavoro.RUOLO) == "result":
        scultura.mostra(context, ris, False)


def _avvisi(gs):
    """Avviso da mostrare per la grandezza del motivo rispetto alla mesh, oppure None."""
    d = gs.diagnosi
    if d is None:
        return None
    if d.grossolano:
        return ("Pattern size is too small for this mesh (%.1f vertices per pattern): "
                "the pattern cannot form. Raise Pattern size or prepare the mesh again",
                (d.dettaglio,))
    if d.ridotto:
        return ("Pattern size is very large for this mesh: the pattern is computed "
                "smaller than asked. Lower Pattern size or prepare the mesh again", ())
    return None


def esegui_passi(context, props, ob, quanti):
    """Calcola 'quanti' passi in una volta (Step e script)."""
    gs = lavoro.simulazione(ob, props)
    t0 = time.perf_counter()
    gs.passo(quanti)
    dt = time.perf_counter() - t0
    STATO["velocita"] = quanti / dt if dt > 0 else 0.0
    lavoro.aggiorna(ob, gs)
    return gs


# ------------------------------------------------------------------ preparazione

class TURING_OT_prepare(bpy.types.Operator):
    bl_idname = "turing_lab.prepare"
    bl_translation_context = CTX
    bl_label = "Prepare mesh"
    bl_description = ("Makes the working mesh from the active object (the original is "
                      "kept and hidden): even triangles sized on Pattern size and Detail. "
                      "With the working mesh or the sculpture active, prepares the "
                      "original again")
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return (not in_corso() and lavoro.sorgente_di(
            context, context.active_object, context.scene.turing_lab) is not None)

    def execute(self, context):
        props = context.scene.turing_lab
        attivo = context.active_object
        src = lavoro.sorgente_di(context, attivo, props)
        if context.mode != 'OBJECT':
            bpy.ops.object.mode_set(mode='OBJECT')
        # originale nascosto da una preparazione precedente: va mostrato, altrimenti
        # Blender non ne calcola i modificatori
        era_nascosto = src.hide_get(view_layer=context.view_layer)
        scultura.mostra(context, src, True)
        h = props.pattern_size / props.detail
        t0 = time.perf_counter()
        try:
            me, metodo, aperta = preparazione.prepara(context, src, h, props.method)
        except Errore as e:
            if era_nascosto:
                scultura.mostra(context, src, False)
            return riporta_errore(self, e)
        for vecchio in lavoro.precedenti(src):
            scultura.mostra(context, vecchio, False)
        me.name = src.name + " Turing"
        ob = lavoro.crea_lavoro(context, src, me)
        props.work_name = ob.name
        lavoro.dimentica(ob.name)
        try:
            gs = lavoro.simulazione(ob, props)
        except Errore as e:
            return riporta_errore(self, e)
        scultura.mostra(context, src, False)
        for o in context.selected_objects:
            o.select_set(False)
        ob.select_set(True)
        context.view_layer.objects.active = ob
        nomi = {'VOXEL': "Voxel", 'SUBDIVIDE': "Split", 'KEEP': "Keep"}
        STATO["velocita"] = 0.0
        avviso = _avvisi(gs)
        if avviso:
            messaggio(avviso[0], avviso[1], avviso=True)
            self.report({'WARNING'}, _testo(*avviso))
        elif props.start == 'SELECTION':
            messaggio("Working mesh ready. Select the starting vertices in Edit Mode, "
                      "then press Reset")
        else:
            messaggio("Working mesh ready: %d vertices (%s, %s), %.1f s",
                      (len(me.vertices), tr(nomi[metodo]),
                       tr("open") if aperta else tr("closed"),
                       time.perf_counter() - t0))
        messaggio_scultura("")
        return {'FINISHED'}


# ------------------------------------------------------------------ motivo

class TURING_OT_preset(bpy.types.Operator):
    bl_idname = "turing_lab.preset"
    bl_translation_context = CTX
    bl_label = "Preset"
    bl_description = "Sets Feed and Kill of the preset (the growth goes on from here)"
    bl_options = {'REGISTER', 'UNDO', 'INTERNAL'}
    key: StringProperty(options={'HIDDEN'})

    @classmethod
    def description(cls, context, properties):
        voce = presets.PRESET.get(properties.key)
        return tr(voce[3]) if voce else ""

    def execute(self, context):
        if self.key not in presets.PRESET:
            return {'CANCELLED'}
        presets.applica(context.scene.turing_lab, self.key)
        ridisegna(context)
        return {'FINISHED'}


class TURING_OT_reset(bpy.types.Operator):
    bl_idname = "turing_lab.reset"
    bl_translation_context = CTX
    bl_label = "Reset"
    bl_description = ("Starts again from the seeds (Seeds, Random seed or the "
                      "selection)")
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return not in_corso()

    def execute(self, context):
        props = context.scene.turing_lab
        try:
            ob = _lavoro_o_errore(props)
            if context.mode != 'OBJECT':
                bpy.ops.object.mode_set(mode='OBJECT')   # la selezione passa alla mesh
            gs = lavoro.ricomincia(ob, props)
        except Errore as e:
            return riporta_errore(self, e)
        _prima_di_crescere(context, props, ob)
        STATO["velocita"] = 0.0
        avviso = _avvisi(gs)
        if avviso:
            messaggio(avviso[0], avviso[1], avviso=True)
        else:
            messaggio("Seeds placed: press Play")
        return {'FINISHED'}


# ------------------------------------------------------------------ crescita

class TURING_OT_step(bpy.types.Operator):
    bl_idname = "turing_lab.step"
    bl_translation_context = CTX
    bl_label = "Step"
    bl_description = "Computes the number of steps set beside the button, in one go"
    bl_options = {'REGISTER', 'UNDO'}
    steps: IntProperty(options={'HIDDEN', 'SKIP_SAVE'}, default=0, min=0,
                       description="Steps to compute (0: the Steps setting)")

    @classmethod
    def poll(cls, context):
        return not in_corso()

    def execute(self, context):
        props = context.scene.turing_lab
        quanti = self.steps or props.step_count
        try:
            ob = _lavoro_o_errore(props)
            if context.mode != 'OBJECT':
                bpy.ops.object.mode_set(mode='OBJECT')
            gs = esegui_passi(context, props, ob, quanti)
        except Errore as e:
            return riporta_errore(self, e)
        _prima_di_crescere(context, props, ob)
        avviso = _avvisi(gs)
        if avviso:
            messaggio(avviso[0], avviso[1], avviso=True)
        elif not gs.vivo():
            messaggio("The pattern died out: use more Seeds or another preset",
                      avviso=True)
        else:
            messaggio("Step %d", (gs.passi,))
        ridisegna(context)
        return {'FINISHED'}


class TURING_OT_play(bpy.types.Operator):
    bl_idname = "turing_lab.play"
    bl_translation_context = CTX
    bl_label = "Play"
    bl_description = ("Grows the pattern in real time, until Stop, Esc or Steps per "
                      "Play")
    bl_options = {'REGISTER'}

    @classmethod
    def poll(cls, context):
        return not in_corso()

    # da script, senza finestra: "Steps per Play" passi in una volta
    def execute(self, context):
        props = context.scene.turing_lab
        try:
            ob = _lavoro_o_errore(props)
            gs = esegui_passi(context, props, ob, props.play_steps or props.step_count)
        except Errore as e:
            return riporta_errore(self, e)
        _prima_di_crescere(context, props, ob)
        messaggio("Step %d", (gs.passi,))
        return {'FINISHED'}

    def invoke(self, context, event):
        if context.window is None:
            return self.execute(context)
        props = context.scene.turing_lab
        try:
            ob = _lavoro_o_errore(props)
            if context.mode != 'OBJECT':
                bpy.ops.object.mode_set(mode='OBJECT')
            gs = lavoro.simulazione(ob, props)
        except Errore as e:
            return riporta_errore(self, e)
        _prima_di_crescere(context, props, ob)
        self._nome = ob.name
        self._scena = context.scene.name
        self._fine_passi = gs.passi + props.play_steps if props.play_steps > 0 else -1
        self._gettone = object()
        STATO.update(attivo=True, battito=time.monotonic(), gettone=self._gettone,
                     ferma=False)
        messaggio("")
        wm = context.window_manager
        self._timer = wm.event_timer_add(0.01, window=context.window)
        wm.modal_handler_add(self)
        ridisegna(context)
        return {'RUNNING_MODAL'}

    def _togli_timer(self, context):
        if getattr(self, "_timer", None) is not None:
            try:
                context.window_manager.event_timer_remove(self._timer)
            except (ReferenceError, RuntimeError, AttributeError):
                pass
            self._timer = None
        try:
            if context.workspace:
                context.workspace.status_text_set(None)
        except (ReferenceError, RuntimeError, AttributeError):
            pass

    def cancel(self, context):
        """Blender elimina l'operatore (es. apertura di un altro file): stato azzerato."""
        self._togli_timer(context)
        if STATO["gettone"] is self._gettone or STATO["gettone"] is None:
            azzera_esecuzione()

    def _fine(self, context, testo, valori=(), avviso=False):
        self._togli_timer(context)
        if STATO["gettone"] is self._gettone:
            azzera_esecuzione()
        messaggio(testo, valori, avviso)
        if avviso:
            self.report({'WARNING'}, _testo(testo, valori))
        ridisegna(context)
        undo_push("Turing Lab")
        return {'FINISHED'}

    def modal(self, context, event):
        if STATO["gettone"] is not self._gettone:
            return self._fine(context, "Stopped")
        if (event.type == 'ESC' and event.value == 'PRESS') or STATO["ferma"]:
            ob = bpy.data.objects.get(self._nome)
            passi = int(ob.data.get("turing_lab_steps", 0)) if ob is not None else 0
            return self._fine(context, "Stopped at step %d", (passi,))
        if event.type != 'TIMER':
            return {'PASS_THROUGH'}
        scena = bpy.data.scenes.get(self._scena)
        ob = bpy.data.objects.get(self._nome)
        if scena is None or ob is None or ob.get(lavoro.RUOLO) != "work":
            return self._fine(context, "The working mesh no longer exists", avviso=True)
        props = scena.turing_lab
        try:
            gs = lavoro.simulazione(ob, props)
        except Errore as e:
            return self._fine(context, e.testo, e.valori, avviso=True)
        t0 = time.perf_counter()
        fatti = 0
        while True:
            gs.passo(1)
            fatti += 1
            if self._fine_passi >= 0 and gs.passi >= self._fine_passi:
                break
            if time.perf_counter() - t0 >= TEMPO_GIRO:
                break
        dt = time.perf_counter() - t0
        if dt > 0:
            v = fatti / dt
            STATO["velocita"] = v if STATO["velocita"] <= 0 else \
                0.8 * STATO["velocita"] + 0.2 * v
        lavoro.aggiorna(ob, gs)
        STATO["battito"] = time.monotonic()
        if not gs.vivo():
            return self._fine(context, "The pattern died out: use more Seeds or another "
                                       "preset", avviso=True)
        if self._fine_passi >= 0 and gs.passi >= self._fine_passi:
            return self._fine(context, "Stopped at step %d (Steps per Play): press Play "
                                       "to go on", (gs.passi,))
        try:
            if context.workspace:
                context.workspace.status_text_set(
                    "Turing Lab: %s  —  %s" % (tr("Step %d") % gs.passi,
                                              tr("Esc to stop")))
        except (ReferenceError, RuntimeError, AttributeError):
            pass
        ridisegna(context)
        return {'RUNNING_MODAL'}


class TURING_OT_stop(bpy.types.Operator):
    bl_idname = "turing_lab.stop"
    bl_translation_context = CTX
    bl_label = "Stop"
    bl_description = "Stops the growth (the pattern stays as it is)"
    bl_options = {'INTERNAL'}

    def execute(self, context):
        STATO["ferma"] = True
        return {'FINISHED'}


# ------------------------------------------------------------------ scultura

class TURING_OT_sculpt(bpy.types.Operator):
    bl_idname = "turing_lab.sculpt"
    bl_translation_context = CTX
    bl_label = "Make sculpture"
    bl_description = ("Builds (or updates) the relief or the perforated surface from the "
                      "current pattern, as a separate object")
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return not in_corso()

    def execute(self, context):
        props = context.scene.turing_lab
        try:
            ob = _lavoro_o_errore(props)
            if context.mode != 'OBJECT':
                bpy.ops.object.mode_set(mode='OBJECT')
            gs = lavoro.simulazione(ob, props)
            _ris, testo, valori, avviso = scultura.costruisci(context, props, ob, gs)
        except Errore as e:
            messaggio_scultura(e.testo, e.valori, True)
            self.report({'ERROR'}, _testo(e.testo, e.valori))
            return {'CANCELLED'}
        messaggio_scultura(testo, valori, avviso)
        if avviso:
            self.report({'WARNING'}, _testo(testo, valori))
        return {'FINISHED'}


class TURING_OT_show_work(bpy.types.Operator):
    bl_idname = "turing_lab.show_work"
    bl_translation_context = CTX
    bl_label = "Show working mesh"
    bl_description = ("Shows the working mesh with the pattern again, selects it and "
                      "hides the sculpture")
    bl_options = {'REGISTER', 'INTERNAL'}

    def execute(self, context):
        props = context.scene.turing_lab
        ob = lavoro.oggetto_lavoro(props)
        if ob is None:
            return {'CANCELLED'}
        ob.hide_viewport = False                # anche se spenta con l'icona del monitor
        _prima_di_crescere(context, props, ob)
        try:
            for o in context.selected_objects:
                o.select_set(False)
            ob.select_set(True)
            context.view_layer.objects.active = ob
        except (RuntimeError, AttributeError):
            pass
        ridisegna(context)
        return {'FINISHED'}


class TURING_OT_show_colors(bpy.types.Operator):
    bl_idname = "turing_lab.show_colors"
    bl_translation_context = CTX
    bl_label = "Show pattern colors"
    bl_description = ("Sets the Solid view of this screen to show the color attribute "
                      "(Viewport Shading > Color > Attribute)")
    bl_options = {'REGISTER', 'INTERNAL'}

    def execute(self, context):
        screen = context.screen
        if screen is None:
            return {'CANCELLED'}
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                for sp in area.spaces:
                    if sp.type == 'VIEW_3D':
                        sp.shading.color_type = 'VERTEX'
                area.tag_redraw()
        return {'FINISHED'}


CLASSI = (TURING_OT_prepare, TURING_OT_preset, TURING_OT_reset, TURING_OT_step,
          TURING_OT_play, TURING_OT_stop, TURING_OT_sculpt, TURING_OT_show_work,
          TURING_OT_show_colors)
