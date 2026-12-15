# SPDX-License-Identifier: GPL-3.0-or-later
# Turing Lab - Copyright (C) 2026 Drakan
#
# Preset di Gray-Scott (feed F, kill k), con diffusioni DA : DB = 2 : 1.
# Valori verificati su griglie e mesh irregolari (vedi NOTE_AVANZAMENTO.md): tutti
# riempiono la superficie partendo da poche macchie di innesco.

PRESET = {
    # chiave: (etichetta, F, k, descrizione)
    "SPOTS": ("Spots", 0.0367, 0.0649,
              "Round spots that divide and fill the surface"),
    "LABYRINTH": ("Labyrinth", 0.029, 0.057,
                  "Winding stripes, like a maze or a fingerprint"),
    "CORAL": ("Coral", 0.0545, 0.062,
              "Branching stripes with closed loops, like brain coral"),
    "WORMS": ("Worms", 0.058, 0.065,
              "Short separate worms; many loose pieces when cut"),
    "HOLES": ("Holes", 0.039, 0.058,
              "The opposite of spots: a net with round holes"),
}

ORDINE = ("SPOTS", "LABYRINTH", "CORAL", "WORMS", "HOLES")


def applica(props, chiave):
    _, F, k, _ = PRESET[chiave]
    props.feed = F
    props.kill = k


def corrisponde(props, chiave):
    _, F, k, _ = PRESET[chiave]
    return abs(props.feed - F) < 1e-5 and abs(props.kill - k) < 1e-5
