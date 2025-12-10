import uuid

class Coche:
    """
    Representa un coche participante en el Rally Rías Baixas.
    """
    def __init__(self, modelo: str, marca: str, grupo: str, año: int, equipo: str):
        self.id_coche: uuid.UUID = uuid.uuid4()
        self.modelo: str = modelo
        self.marca: str = marca
        self.grupo: str = grupo
        self.año: int = año
        self.equipo: str = equipo

    def __str__(self) -> str:
        return (f"{self.marca} {self.modelo} ({self.grupo}, {self.año}) "
                f"- Equipo: {self.equipo}")
