import uuid
from models.participante import Piloto, Copiloto, Participante
from models.coche import Coche

class Equipo:
    """
    Representa un equipo o escudería participante en el Rally.
    Contiene pilotos, copilotos y coches.
    """
    def __init__(self, nombre: str):
        self.id_equipo: uuid.UUID = uuid.uuid4()
        self.nombre: str = nombre
        self.pilotos: list[Piloto] = []
        self.copilotos: list[Copiloto] = []
        self.coches: list[Coche] = []

    def agregar_piloto(self, piloto: Piloto):
        self.pilotos.append(piloto)

    def agregar_copiloto(self, copiloto: Copiloto):
        self.copilotos.append(copiloto)

    def agregar_coche(self, coche: Coche):
        self.coches.append(coche)

    def __str__(self) -> str:
        return (f"Equipo: {self.nombre}\n"
                f"  Pilotos: {[p.nombre for p in self.pilotos]}\n"
                f"  Copilotos: {[c.nombre for c in self.copilotos]}\n"
                f"  Coches: {[c.modelo for c in self.coches]}")
