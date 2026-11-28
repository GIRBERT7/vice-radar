from pathlib import Path
from agents.narrator import narrate

def main():
    out=Path("output")
    out.mkdir(exist_ok=True)
    text="¿Qué secretos esconde Leonida? En Vice Radar exploramos cada detalle del mapa de GTA seis. Descubre con nosotros lo que hace único a este mundo."
    for voice in ("em_alex","em_santa","ef_dora"):
        narrate(text,out/(voice+".wav"),voice=voice)

if __name__=="__main__":
    main()
