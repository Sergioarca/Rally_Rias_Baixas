import uuid
import datetime
from models.coche import Coche
from models.participante import Piloto, Copiloto

class Participacion:
    """
    Representa una participación individual en una edición del Rally.
    Asocia un coche, piloto, copiloto y resultado final.
    """
    def __init__(self, coche: Coche, piloto: Piloto, copiloto: Copiloto, resultado: str):
        self.id_participacion: uuid.UUID = uuid.uuid4()
        self.fecha: datetime.datetime = datetime.datetime.now()
        self.coche = coche
        self.piloto = piloto
        self.copiloto = copiloto
        self.resultado = resultado

    def __str__(self) -> str:
        return (f"Participación [{self.id_participacion}]\n"
                f"Fecha: {self.fecha.strftime('%d/%m/%Y %H:%M:%S')}\n"
                f"Coche: {self.coche.marca} {self.coche.modelo}\n"
                f"Piloto: {self.piloto.nombre} / Copiloto: {self.copiloto.nombre}\n"
                f"Resultado: {self.resultado}")
