import uuid

class Admin:
    """
    Representa un administrador del sistema.
    """
    def __init__(self, username: str, password_hash: str):
        self.id_admin = uuid.uuid4()
        self.username = username
        self.password_hash = password_hash
