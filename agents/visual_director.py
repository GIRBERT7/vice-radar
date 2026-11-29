"""Choose original visual treatments without inventing game geography."""
def direct(sentence, category, index):
    text=sentence.casefold()
    if category=="mapa" or any(word in text for word in ("mapa","regiones","destinos","geografía")):
        return {"visual":"original_abstract_map","motion":"pan" if index%2 else "zoom"}
    if any(word in text for word in ("postales","ilustraciones","póster","tamaños")):
        return {"visual":"original_typography","motion":"slide" if index%2 else "pulse"}
    return {"visual":"original_radar","motion":"pan" if index%2 else "pulse"}
