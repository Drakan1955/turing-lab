# SPDX-License-Identifier: GPL-3.0-or-later
# Turing Lab - Copyright (C) 2026 Drakan
#
# Proprieta' della scena (Scene.turing_lab). I testi sono in inglese; la traduzione
# italiana e' in turing_i18n.py, nel contesto proprio dell'addon CTX (cosi' le traduzioni
# di Blender per parole comuni come "Thickness" non prendono il posto delle nostre).

import bpy
from bpy.props import (BoolProperty, EnumProperty, FloatProperty, IntProperty,
                       StringProperty)

CTX = "TuringLab"

METODI = [
    ("AUTO", "Auto", "Voxel remesh for closed meshes, subdivision for open meshes"),
    ("VOXEL", "Voxel", "Even remesh with voxels: only for closed meshes (it would close "
                       "or thicken an open one)"),
    ("SUBDIVIDE", "Split", "Splits the long edges until they fit the pattern: keeps "
                               "open borders and sharp edges"),
    ("KEEP", "Keep", "Uses the mesh as it is (only triangulated)"),
]

AVVII = [
    ("SPOTS", "Spots", "The pattern grows from a few starting spots at random places "
                       "(Seeds)"),
    ("EVERYWHERE", "Everywhere", "Starting spots all over the surface: the pattern "
                                 "covers it quickly"),
    ("SELECTION", "Selection", "The pattern grows from the vertices selected in Edit "
                               "Mode on the working mesh"),
]

MODI = [
    ("RELIEF", "Relief", "The pattern is raised from the surface"),
    ("HOLES", "Holes", "The pattern is cut through the surface along a clean contour"),
]


class TuringLabProperties(bpy.types.PropertyGroup):
    # --- mesh
    pattern_size: FloatProperty(
        name="Pattern size", translation_context=CTX,
        description="Typical distance between two spots or two stripes, in scene units. "
                    "It does not depend on the mesh resolution and can be changed while "
                    "the pattern grows",
        default=0.12, min=0.001, soft_max=10.0, subtype='DISTANCE', unit='LENGTH',
        precision=3)
    detail: FloatProperty(
        name="Detail", translation_context=CTX,
        description="Vertices for each pattern size when the mesh is prepared: more "
                    "gives smoother contours, but a slower growth",
        default=10.0, min=6.0, max=24.0, precision=1)
    method: EnumProperty(name="Mesh", translation_context=CTX, items=METODI,
                         default='AUTO')
    work_name: StringProperty(options={'HIDDEN'})

    # --- motivo
    feed: FloatProperty(name="Feed (F)", translation_context=CTX,
                        description="Gray-Scott feed rate",
                        default=0.029, min=0.0, max=0.12, step=0.01, precision=4)
    kill: FloatProperty(name="Kill (k)", translation_context=CTX,
                        description="Gray-Scott kill rate",
                        default=0.057, min=0.0, max=0.08, step=0.01, precision=4)
    seeds: IntProperty(name="Seeds", translation_context=CTX,
                       description="Number of starting spots, at random places",
                       default=30, min=1, max=2000)
    seed: IntProperty(name="Random seed", translation_context=CTX,
                      description="Changes the places of the starting spots",
                      default=1, min=0)
    start: EnumProperty(name="Start", translation_context=CTX, items=AVVII,
                        default='SPOTS')

    # --- crescita
    step_count: IntProperty(name="Steps", translation_context=CTX,
                            description="Steps computed by the Step button",
                            default=200, min=1, max=20000)
    play_steps: IntProperty(name="Steps per Play", translation_context=CTX,
                            description="Play stops by itself after this many steps "
                                        "(0: only Stop or Esc stop it). Press Play again "
                                        "to go on",
                            default=3000, min=0)

    # --- scultura
    mode: EnumProperty(name="Sculpture", translation_context=CTX, items=MODI,
                       default='RELIEF')
    threshold: FloatProperty(
        name="Threshold", translation_context=CTX,
        description="Level of the pattern where the contour of the holes passes "
                    "(0-1); also the middle of the relief",
        default=0.5, min=0.05, max=0.95, precision=2)
    invert: BoolProperty(
        name="Invert", translation_context=CTX,
        description="Swaps full and empty parts (holes) or raised and lowered parts "
                    "(relief)", default=False)
    smooth: IntProperty(name="Smoothing", translation_context=CTX,
                        description="Smoothing passes of the pattern before the "
                                    "sculpture is built",
                        default=2, min=0, max=30)
    height: FloatProperty(name="Height", translation_context=CTX,
                          description="Height of the relief, along the normals",
                          default=0.02, soft_min=-1.0, soft_max=1.0, subtype='DISTANCE',
                          unit='LENGTH', precision=3)
    min_island: FloatProperty(
        name="Min island", translation_context=CTX,
        description="Loose pieces smaller than this share of the largest piece are "
                    "removed", default=5.0, min=0.0, max=100.0, subtype='PERCENTAGE',
        precision=1)
    use_solidify: BoolProperty(name="Solidify", translation_context=CTX,
                               description="Adds a Solidify modifier (Even Thickness off)",
                               default=True)
    thickness: FloatProperty(name="Thickness", translation_context=CTX,
                             description="Thickness of the Solidify modifier",
                             default=0.01, min=0.0, soft_max=1.0, subtype='DISTANCE',
                             unit='LENGTH', precision=3)
    result_name: StringProperty(options={'HIDDEN'})
