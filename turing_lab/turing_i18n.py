# SPDX-License-Identifier: GPL-3.0-or-later
# Turing Lab - Copyright (C) 2026 Drakan
#
# Traduzione italiana dell'interfaccia (contesto proprio "TuringLab", piu' "*" e
# "Operator" per le etichette che Blender cerca li').

IT = {
    # pannello e scheda
    "Turing Lab": "Turing Lab",
    "Mesh": "Mesh",
    "Pattern": "Motivo",
    "Growth": "Crescita",
    "Sculpture": "Scultura",
    "open": "aperta",
    "closed": "chiusa",
    "%s: %s, about %d vertices": "%s: %s, circa %d vertici",
    "Open mesh: Voxel is not allowed, use Split or Auto":
        "Mesh aperta: Voxel non è ammesso, usare Dividi o Auto",
    "Select a mesh object, then Prepare mesh":
        "Selezionare un oggetto mesh, poi Prepara mesh",
    "Working mesh: %s (%d vertices)": "Mesh di lavoro: %s (%d vertici)",
    "Step %d": "Passo %d",
    "%.0f steps/s": "%.0f passi/s",
    "%d substeps, %.1f vertices per pattern": "%d sottopassi, %.1f vertici per motivo",
    "Esc in the 3D view stops": "Esc nella vista 3D ferma la crescita",
    "Esc to stop": "Esc per fermare",
    "Colors in Solid view": "Colori nella vista Solid",

    # proprieta'
    "Pattern size": "Grandezza del motivo",
    "Typical distance between two spots or two stripes, in scene units. It does not "
    "depend on the mesh resolution and can be changed while the pattern grows":
        "Distanza tipica fra due macchie o due strisce, in unità della scena. Non "
        "dipende dalla risoluzione della mesh e si può cambiare mentre il motivo cresce",
    "Detail": "Dettaglio",
    "Vertices for each pattern size when the mesh is prepared: more gives smoother "
    "contours, but a slower growth":
        "Vertici per ogni grandezza del motivo quando si prepara la mesh: di più danno "
        "contorni più lisci, ma una crescita più lenta",
    "Auto": "Auto",
    "Voxel": "Voxel",
    "Split": "Dividi",
    "Keep": "Mantieni",
    "Voxel remesh for closed meshes, subdivision for open meshes":
        "Remesh a voxel per le mesh chiuse, suddivisione per le mesh aperte",
    "Even remesh with voxels: only for closed meshes (it would close or thicken an "
    "open one)":
        "Remesh uniforme a voxel: solo per le mesh chiuse (una aperta verrebbe chiusa "
        "o ispessita)",
    "Splits the long edges until they fit the pattern: keeps open borders and sharp "
    "edges":
        "Divide i lati lunghi finché non sono adatti al motivo: conserva i bordi aperti "
        "e gli spigoli vivi",
    "Uses the mesh as it is (only triangulated)":
        "Usa la mesh così com'è (solo triangolata)",
    "Feed (F)": "Alimentazione (F)",
    "Gray-Scott feed rate": "Tasso di alimentazione di Gray-Scott",
    "Kill (k)": "Rimozione (k)",
    "Gray-Scott kill rate": "Tasso di rimozione di Gray-Scott",
    "Seeds": "Inneschi",
    "Number of starting spots, at random places":
        "Numero di macchie di partenza, in punti casuali",
    "Random seed": "Seme casuale",
    "Changes the places of the starting spots":
        "Cambia la posizione delle macchie di partenza",
    "Start": "Avvio",
    "Everywhere": "Ovunque",
    "Selection": "Selezione",
    "The pattern grows from a few starting spots at random places (Seeds)":
        "Il motivo cresce da poche macchie di partenza in punti casuali (Inneschi)",
    "Starting spots all over the surface: the pattern covers it quickly":
        "Macchie di partenza su tutta la superficie: il motivo la copre in fretta",
    "The pattern grows from the vertices selected in Edit Mode on the working mesh":
        "Il motivo cresce dai vertici selezionati in Edit Mode sulla mesh di lavoro",
    "Steps": "Passi",
    "Steps computed by the Step button": "Passi calcolati dal pulsante Passo",
    "Steps per Play": "Passi per Play",
    "Play stops by itself after this many steps (0: only Stop or Esc stop it). Press "
    "Play again to go on":
        "Play si ferma da solo dopo questi passi (0: lo fermano solo Stop o Esc). "
        "Premere di nuovo Play per proseguire",
    "Relief": "Rilievo",
    "Holes": "Trafori",
    "The pattern is raised from the surface": "Il motivo sporge dalla superficie",
    "The pattern is cut through the surface along a clean contour":
        "Il motivo viene tagliato attraverso la superficie lungo un contorno pulito",
    "Threshold": "Soglia",
    "Level of the pattern where the contour of the holes passes (0-1); also the middle "
    "of the relief":
        "Livello del motivo in cui passa il contorno dei trafori (0-1); è anche la metà "
        "del rilievo",
    "Invert": "Inverti",
    "Swaps full and empty parts (holes) or raised and lowered parts (relief)":
        "Scambia pieni e vuoti (trafori) o parti in rilievo e parti basse (rilievo)",
    "Smoothing": "Levigatura",
    "Smoothing passes of the pattern before the sculpture is built":
        "Passate di levigatura del motivo prima di costruire la scultura",
    "Height": "Altezza",
    "Height of the relief, along the normals": "Altezza del rilievo, lungo le normali",
    "Min island": "Isola minima",
    "Loose pieces smaller than this share of the largest piece are removed":
        "I pezzi staccati più piccoli di questa quota del pezzo più grande vengono tolti",
    "Solidify": "Solidify",
    "Adds a Solidify modifier (Even Thickness off)":
        "Aggiunge un modificatore Solidify (Even Thickness spento)",
    "Thickness": "Spessore",
    "Thickness of the Solidify modifier": "Spessore del modificatore Solidify",

    # preset
    "Spots": "Macchie",
    "Labyrinth": "Labirinto",
    "Coral": "Corallo",
    "Worms": "Vermi",
    "Round spots that divide and fill the surface":
        "Macchie rotonde che si dividono e riempiono la superficie",
    "Winding stripes, like a maze or a fingerprint":
        "Strisce sinuose, come un labirinto o un'impronta digitale",
    "Branching stripes with closed loops, like brain coral":
        "Strisce ramificate con anelli chiusi, come il corallo cervello",
    "Short separate worms; many loose pieces when cut":
        "Vermi corti e separati; tagliati danno molti pezzi staccati",
    "The opposite of spots: a net with round holes":
        "L'opposto delle macchie: una rete con buchi rotondi",

    # operatori
    "Prepare mesh": "Prepara mesh",
    "Makes the working mesh from the active object (the original is kept and hidden): "
    "even triangles sized on Pattern size and Detail. With the working mesh or the "
    "sculpture active, prepares the original again":
        "Crea la mesh di lavoro dall'oggetto attivo (l'originale resta, nascosto): "
        "triangoli uniformi, dimensionati su Grandezza del motivo e Dettaglio. Con la "
        "mesh di lavoro o la scultura attiva, prepara di nuovo l'originale",
    "Preset": "Preset",
    "Sets Feed and Kill of the preset (the growth goes on from here)":
        "Imposta Alimentazione e Rimozione del preset (la crescita prosegue da qui)",
    "Reset": "Ricomincia",
    "Starts again from the seeds (Seeds, Random seed or the selection)":
        "Riparte dagli inneschi (Inneschi, Seme casuale o la selezione)",
    "Step": "Passo",
    "Computes the number of steps set beside the button, in one go":
        "Calcola in una volta il numero di passi indicato accanto al pulsante",
    "Play": "Play",
    "Grows the pattern in real time, until Stop, Esc or Steps per Play":
        "Fa crescere il motivo in tempo reale, fino a Stop, Esc o Passi per Play",
    "Stop": "Stop",
    "Stops the growth (the pattern stays as it is)":
        "Ferma la crescita (il motivo resta com'è)",
    "Make sculpture": "Crea scultura",
    "Builds (or updates) the relief or the perforated surface from the current "
    "pattern, as a separate object":
        "Costruisce (o aggiorna) il rilievo o la superficie traforata dal motivo "
        "attuale, come oggetto separato",
    "Show working mesh": "Mostra la mesh di lavoro",
    "Shows the working mesh with the pattern again, selects it and hides the sculpture":
        "Mostra di nuovo la mesh di lavoro con il motivo, la seleziona e nasconde la "
        "scultura",
    "Show pattern colors": "Mostra i colori del motivo",
    "Sets the Solid view of this screen to show the color attribute (Viewport Shading "
    "> Color > Attribute)":
        "Imposta la vista Solid di questa schermata per mostrare l'attributo colore "
        "(Viewport Shading > Color > Attribute)",

    # messaggi
    "The original object is gone: select a mesh to prepare":
        "L'oggetto originale non c'è più: selezionare una mesh da preparare",
    "Working mesh ready: %d vertices (%s, %s), %.1f s":
        "Mesh di lavoro pronta: %d vertici (%s, %s), %.1f s",
    "Seeds placed: press Play": "Inneschi pronti: premere Play",
    "Working mesh ready. Select the starting vertices in Edit Mode, then press Reset":
        "Mesh di lavoro pronta. Selezionare i vertici di partenza in Edit Mode, poi "
        "premere Ricomincia",
    "Stopped": "Fermato",
    "Stopped at step %d": "Fermato al passo %d",
    "Stopped at step %d (Steps per Play): press Play to go on":
        "Fermato al passo %d (Passi per Play): premere Play per proseguire",
    "The pattern died out: use more Seeds or another preset":
        "Il motivo si è spento: usare più Inneschi o un altro preset",
    "The working mesh no longer exists": "La mesh di lavoro non esiste più",
    "The working mesh is empty": "La mesh di lavoro è vuota",
    "Prepare a mesh first (select a mesh object and press Prepare)":
        "Prima preparare una mesh (selezionare un oggetto mesh e premere Prepara)",
    "Start is Selection, but no vertex of the working mesh is selected (select them "
    "in Edit Mode)":
        "L'avvio è Selezione, ma nessun vertice della mesh di lavoro è selezionato "
        "(selezionarli in Edit Mode)",
    "Pattern size is too small for this mesh (%.1f vertices per pattern): the pattern "
    "cannot form. Raise Pattern size or prepare the mesh again":
        "La grandezza del motivo è troppo piccola per questa mesh (%.1f vertici per "
        "motivo): il motivo non può formarsi. Aumentare la grandezza o preparare di "
        "nuovo la mesh",
    "Pattern size is very large for this mesh: the pattern is computed smaller than "
    "asked. Lower Pattern size or prepare the mesh again":
        "La grandezza del motivo è molto grande per questa mesh: il motivo viene "
        "calcolato più piccolo del richiesto. Ridurre la grandezza o preparare di nuovo "
        "la mesh",
    "The object has no faces": "L'oggetto non ha facce",
    "This mesh is open: Voxel would close its borders or double the surface. Use "
    "Split (or Auto)":
        "Questa mesh è aperta: Voxel ne chiuderebbe i bordi o raddoppierebbe la "
        "superficie. Usare Dividi (o Auto)",
    "About %d vertices needed: raise Pattern size or lower Detail (limit %d)":
        "Servirebbero circa %d vertici: aumentare la grandezza del motivo o ridurre il "
        "Dettaglio (limite %d)",
    "Too many vertices: raise Pattern size or lower Detail (limit %d)":
        "Troppi vertici: aumentare la grandezza del motivo o ridurre il Dettaglio "
        "(limite %d)",
    "Too many vertices (%d): raise Pattern size or lower Detail (limit %d)":
        "Troppi vertici (%d): aumentare la grandezza del motivo o ridurre il Dettaglio "
        "(limite %d)",
    "Voxel remesh gave an empty mesh: the object is too thin for this Pattern size. "
    "Use Split":
        "Il remesh a voxel ha dato una mesh vuota: l'oggetto è troppo sottile per "
        "questa grandezza del motivo. Usare Dividi",
    "There is no pattern yet: press Play or Step first":
        "Non c'è ancora un motivo: prima premere Play o Passo",
    "Nothing is left at this Threshold: lower it or use Invert":
        "Con questa Soglia non resta nulla: abbassarla o usare Inverti",
    "Relief ready: %d vertices": "Rilievo pronto: %d vertici",
    "Small islands removed: %d. Separate pieces left: %d, the sculpture is not in one "
    "piece (raise Min island, or change Threshold or Invert)":
        "Isole piccole tolte: %d. Pezzi separati rimasti: %d, la scultura non è in un "
        "solo pezzo (aumentare Isola minima, o cambiare Soglia o Inverti)",
    "Holes ready, in one piece. Small islands removed: %d":
        "Trafori pronti, in un solo pezzo. Isole piccole tolte: %d",
}


def traduzioni():
    """Dizionario per bpy.app.translations.register."""
    voci = {}
    for en, it in IT.items():
        for ctx in ("TuringLab", "*", "Operator"):
            voci[(ctx, en)] = it
    return {"it_IT": voci, "it": voci}
