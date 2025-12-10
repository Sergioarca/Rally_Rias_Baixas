from models.coche import Coche
from models.participante import Piloto, Copiloto
from models.participacion import Participacion
from models.equipo import Equipo

class RallyService:
    """
    Gestiona la lógica principal del Rally Rías Baixas:
    equipos, participantes, coches y participaciones.
    """
    def __init__(self):
        self.equipos: list[Equipo] = []
        self.participaciones: list[Participacion] = []

    def registrar_equipo(self, equipo: Equipo):
        self.equipos.append(equipo)
        print(f"✅ Equipo registrado: {equipo.nombre}")

    def registrar_participacion(self, coche: Coche, piloto: Piloto, copiloto: Copiloto, resultado: str):
        participacion = Participacion(coche, piloto, copiloto, resultado)
        self.participaciones.append(participacion)
        print(f"🏁 Nueva participación registrada para {piloto.nombre} y {copiloto.nombre}")
        return participacion

    def mostrar_equipos(self):
        print("=== Equipos inscritos ===")
        for equipo in self.equipos:
            print(equipo, "\n")

    def mostrar_participaciones(self):
        print("=== Participaciones del Rally ===")
        for p in self.participaciones:
            print(p, "\n")
