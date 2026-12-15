# SPDX-License-Identifier: GPL-3.0-or-later
# Turing Lab - Copyright (C) 2026 Drakan
#
# This program is free software: you can redistribute it and/or modify it under the terms
# of the GNU General Public License as published by the Free Software Foundation, either
# version 3 of the License, or (at your option) any later version.
# This program is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY;
# without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
# See the GNU General Public License for more details: <https://www.gnu.org/licenses/>.

bl_info = {
    "name": "Turing Lab",
    "author": "Drakan",
    "version": (1, 0, 0),
    "blender": (4, 2, 0),
    "location": "View3D > Sidebar (N) > Turing",
    "description": "Reaction-diffusion (Turing patterns) growing on any mesh, turned "
                   "into a relief or a perforated sculpture",
    "category": "Mesh",
}

import bpy

from . import operators, panel, properties, turing_i18n
from .stato import azzera_tutto

CLASSI = (properties.TuringLabProperties,) + operators.CLASSI + panel.CLASSI


def register():
    bpy.app.translations.register(__name__, turing_i18n.traduzioni())
    for c in CLASSI:
        bpy.utils.register_class(c)
    bpy.types.Scene.turing_lab = bpy.props.PointerProperty(
        type=properties.TuringLabProperties)


def unregister():
    azzera_tutto()                     # una crescita in corso si ferma al prossimo giro
    del bpy.types.Scene.turing_lab
    for c in reversed(CLASSI):
        bpy.utils.unregister_class(c)
    bpy.app.translations.unregister(__name__)
