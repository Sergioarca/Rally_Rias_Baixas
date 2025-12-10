import uuid

class Participante:
    """
    Clase base para representar a cualquier persona que participe en el Rally.
    Puede ser un piloto o un copiloto.
    """
    def __init__(self, nombre: str, nacionalidad: str, equipo: str):
        self.id_participante: uuid.UUID = uuid.uuid4()
        self.nombre: str = nombre
        self.nacionalidad: str = nacionalidad
        self.equipo: str = equipo

    def __str__(self) -> str:
        return f"{self.nombre} ({self.nacionalidad}) - Equipo: {self.equipo}"


class Piloto(Participante):
    """
    Representa al piloto principal del equipo.
    """
    def __init__(self, nombre: str, nacionalidad: str, equipo: str, experiencia: int = 0, victorias: int = 0):
        super().__init__(nombre, nacionalidad, equipo)
        self.experiencia: int = experiencia
        self.victorias: int = victorias

    def __str__(self) -> str:
        return (f"Piloto: {self.nombre} ({self.nacionalidad}) - Equipo: {self.equipo} "
                f"- Experiencia: {self.experiencia} años - Victorias: {self.victorias}")


class Copiloto(Participante):
    """
    Representa al copiloto asociado al piloto principal.
    """
    def __init__(self, nombre: str, nacionalidad: str, equipo: str, sincronizacion: int = 0, campeonatos_juntos: int = 0):
        super().__init__(nombre, nacionalidad, equipo)
        self.sincronizacion: int = sincronizacion
        self.campeonatos_juntos: int = campeonatos_juntos

    def __str__(self) -> str:
        return (f"Copiloto: {self.nombre} ({self.nacionalidad}) - Equipo: {self.equipo} "
                f"- Sincronización: {self.sincronizacion}/10 - Campeonatos juntos: {self.campeonatos_juntos}")
