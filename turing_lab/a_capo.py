# SPDX-License-Identifier: GPL-3.0-or-later
# Turing Lab - Copyright (C) 2026 Drakan
#
# Etichette del pannello mandate a capo secondo la larghezza reale della barra laterale
# (stesso schema di Differential Growth): ogni parola viene misurata con blf, con il
# carattere e la scala dell'interfaccia, quindi le righe non vengono piu' tagliate con
# "..." quando la barra e' stretta o in italiano i testi sono piu' lunghi.

import blf
import bpy


def _spezza(testo, larghezza, misura):
    righe, riga = [], ""
    for parola in testo.split():
        prova = parola if not riga else riga + " " + parola
        if riga and misura(prova) > larghezza:
            righe.append(riga)
            riga = parola
        else:
            riga = prova
    if riga:
        righe.append(riga)
    return righe or [""]


def scrivi(layout, testo, icona='NONE'):
    """Etichetta a capo automatico. 'testo' e' gia' tradotto."""
    icona = None if icona in (None, 'NONE') else icona
    prefs = bpy.context.preferences
    scala = prefs.system.ui_scale or 1.0
    try:
        blf.size(0, prefs.ui_styles[0].widget.points * scala)
        misura = lambda t: blf.dimensions(0, t)[0]      # noqa: E731
    except (AttributeError, IndexError, TypeError, ValueError):
        misura = lambda t: 7.0 * scala * len(t)         # noqa: E731
    regione = getattr(bpy.context, "region", None)
    larghezza = regione.width if regione is not None else 300 * scala
    disponibile = max(80 * scala, larghezza - (88 if icona else 62) * scala)
    righe = _spezza(testo, disponibile, misura)
    col = layout.column(align=True)
    for i, riga in enumerate(righe):
        if icona:
            col.label(text=riga, translate=False, icon=icona if i == 0 else 'BLANK1')
        else:
            col.label(text=riga, translate=False)
