from passlib.context import CryptContext
from models.admin import Admin

# Algoritmo seguro sin dependencias externas
pwd_context = CryptContext(
    schemes=["pbkdf2_sha256"],
    deprecated="auto"
)


class AuthService:
    """
    Servicio encargado de gestionar administradores:
    - Registro de admins
    - Hash de contraseñas
    - Verificación de credenciales
    """

    def __init__(self):
        self.admins: list[Admin] = []

    def hash_password(self, password: str) -> str:
        return pwd_context.hash(password)

    def verify_password(self, plain: str, hashed: str) -> bool:
        return pwd_context.verify(plain, hashed)

    def create_admin(self, username: str, password: str) -> Admin:
        # Verificar si el usuario ya existe
        if any(a.username == username for a in self.admins):
            raise ValueError("El usuario ya existe")

        # Crear admin nuevo
        hashed = self.hash_password(password)
        admin = Admin(username=username, password_hash=hashed)
        self.admins.append(admin)
        return admin

    def authenticate(self, username: str, password: str) -> bool:
        for admin in self.admins:
            if admin.username == username and self.verify_password(password, admin.password_hash):
                return True
        return False
