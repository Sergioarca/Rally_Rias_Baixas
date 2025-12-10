from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import RedirectResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from uuid import UUID
from datetime import datetime, timedelta
from jose import jwt, JWTError

from models.coche import Coche
from models.participante import Piloto, Copiloto, Participante
from models.equipo import Equipo
from models.participacion import Participacion
from services.rallyservice import RallyService

# ============================================================
# CONFIGURACIÓN FastAPI
# ============================================================

app = FastAPI(
    title="API Rally Rías Baixas",
    version="1.0.0",
    description="Sistema de gestión de equipos, coches, pilotos y participaciones del Rally Rías Baixas"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

rally_service = RallyService()  # instancia única para toda la API


# ============================================================
# CONFIGURACIÓN JWT / SEGURIDAD
# ============================================================

SECRET_KEY = "CAMBIA_ESTA_CLAVE_EN_PRODUCCION"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

security = HTTPBearer()


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: Optional[str] = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Token inválido")
        return username
    except JWTError:
        raise HTTPException(status_code=401, detail="Token inválido o expirado")


# Usuario "fijo" de ejemplo (admin de la API)
FAKE_USER = {
    "username": "admin",
    "password": "admin123"
}


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ============================================================
# SCHEMAS Pydantic (entrada / salida)
# ============================================================

# --------- EQUIPOS / PARTICIPANTES / COCHES ---------

class EquipoCreate(BaseModel):
    nombre: str


class CocheCreate(BaseModel):
    modelo: str
    marca: str
    grupo: str
    año: int


class ParticipanteBase(BaseModel):
    nombre: str
    nacionalidad: str


class PilotoCreate(ParticipanteBase):
    experiencia: int = 0
    victorias: int = 0


class CopilotoCreate(ParticipanteBase):
    sincronizacion: int = 0
    campeonatos_juntos: int = 0


class CocheOut(BaseModel):
    id_coche: UUID
    modelo: str
    marca: str
    grupo: str
    año: int
    equipo: str


class ParticipanteOut(BaseModel):
    id_participante: UUID
    nombre: str
    nacionalidad: str
    equipo: str
    rol: str
    experiencia: Optional[int] = None
    victorias: Optional[int] = None
    sincronizacion: Optional[int] = None
    campeonatos_juntos: Optional[int] = None


class EquipoOut(BaseModel):
    id_equipo: UUID
    nombre: str
    pilotos: List[ParticipanteOut]
    copilotos: List[ParticipanteOut]
    coches: List[CocheOut]


# --------- PARTICIPACIONES ---------

class ParticipacionCreate(BaseModel):
    id_coche: UUID
    id_piloto: UUID
    id_copiloto: UUID
    resultado: str


class ParticipacionOut(BaseModel):
    id_participacion: UUID
    fecha: datetime
    resultado: str
    coche: CocheOut
    piloto: ParticipanteOut
    copiloto: ParticipanteOut


# ============================================================
# FUNCIONES AUXILIARES (buscar por id + conversiones)
# ============================================================

def coche_to_schema(c: Coche) -> CocheOut:
    return CocheOut(
        id_coche=c.id_coche,
        modelo=c.modelo,
        marca=c.marca,
        grupo=c.grupo,
        año=c.año,
        equipo=c.equipo,
    )


def participante_to_schema(p: Participante, rol: str) -> ParticipanteOut:
    base = {
        "id_participante": p.id_participante,
        "nombre": p.nombre,
        "nacionalidad": p.nacionalidad,
        "equipo": p.equipo,
        "rol": rol,
        "experiencia": None,
        "victorias": None,
        "sincronizacion": None,
        "campeonatos_juntos": None,
    }

    if isinstance(p, Piloto):
        base["experiencia"] = p.experiencia
        base["victorias"] = p.victorias
    if isinstance(p, Copiloto):
        base["sincronizacion"] = p.sincronizacion
        base["campeonatos_juntos"] = p.campeonatos_juntos

    return ParticipanteOut(**base)


def equipo_to_schema(e: Equipo) -> EquipoOut:
    pilotos = [participante_to_schema(p, "piloto") for p in e.pilotos]
    copilotos = [participante_to_schema(c, "copiloto") for c in e.copilotos]
    coches = [coche_to_schema(c) for c in e.coches]

    return EquipoOut(
        id_equipo=e.id_equipo,
        nombre=e.nombre,
        pilotos=pilotos,
        copilotos=copilotos,
        coches=coches,
    )


def participacion_to_schema(p: Participacion) -> ParticipacionOut:
    return ParticipacionOut(
        id_participacion=p.id_participacion,
        fecha=p.fecha,
        resultado=p.resultado,
        coche=coche_to_schema(p.coche),
        piloto=participante_to_schema(p.piloto, "piloto"),
        copiloto=participante_to_schema(p.copiloto, "copiloto"),
    )


def buscar_equipo_por_id(id_equipo: UUID) -> Equipo:
    for e in rally_service.equipos:
        if e.id_equipo == id_equipo:
            return e
    raise HTTPException(status_code=404, detail="Equipo no encontrado")


def buscar_coche_por_id(id_coche: UUID) -> Coche:
    for e in rally_service.equipos:
        for c in e.coches:
            if c.id_coche == id_coche:
                return c
    raise HTTPException(status_code=404, detail="Coche no encontrado")


def buscar_piloto_por_id(id_piloto: UUID) -> Piloto:
    for e in rally_service.equipos:
        for p in e.pilotos:
            if p.id_participante == id_piloto:
                return p
    raise HTTPException(status_code=404, detail="Piloto no encontrado")


def buscar_copiloto_por_id(id_copiloto: UUID) -> Copiloto:
    for e in rally_service.equipos:
        for c in e.copilotos:
            if c.id_participante == id_copiloto:
                return c
    raise HTTPException(status_code=404, detail="Copiloto no encontrado")


# ============================================================
# ENDPOINTS
# ============================================================

@app.get("/")
def root():
    return RedirectResponse(url="/docs")


# ---------- AUTENTICACIÓN ----------

@app.post("/auth/login", response_model=TokenResponse, tags=["auth"])
def login(data: LoginRequest):
    if data.username != FAKE_USER["username"] or data.password != FAKE_USER["password"]:
        raise HTTPException(status_code=401, detail="Credenciales incorrectas")

    token = create_access_token({"sub": data.username})
    return TokenResponse(access_token=token)


# ---------- EQUIPOS ----------

@app.post("/equipos", response_model=EquipoOut, tags=["equipos"])
def crear_equipo(
    body: EquipoCreate,
    current_user: str = Depends(get_current_user),
):
    equipo = Equipo(body.nombre)
    rally_service.registrar_equipo(equipo)
    return equipo_to_schema(equipo)


@app.get("/equipos", response_model=List[EquipoOut], tags=["equipos"])
def listar_equipos(
    current_user: str = Depends(get_current_user),
):
    return [equipo_to_schema(e) for e in rally_service.equipos]


@app.get("/equipos/{id_equipo}", response_model=EquipoOut, tags=["equipos"])
def obtener_equipo(
    id_equipo: UUID,
    current_user: str = Depends(get_current_user),
):
    equipo = buscar_equipo_por_id(id_equipo)
    return equipo_to_schema(equipo)


# ---------- PILOTOS / COPILOTOS / COCHES ----------

@app.post("/equipos/{id_equipo}/pilotos", response_model=EquipoOut, tags=["participantes"])
def agregar_piloto_a_equipo(
    id_equipo: UUID,
    body: PilotoCreate,
    current_user: str = Depends(get_current_user),
):
    equipo = buscar_equipo_por_id(id_equipo)
    piloto = Piloto(
        nombre=body.nombre,
        nacionalidad=body.nacionalidad,
        equipo=equipo.nombre,
        experiencia=body.experiencia,
        victorias=body.victorias,
    )
    equipo.agregar_piloto(piloto)
    return equipo_to_schema(equipo)


@app.post("/equipos/{id_equipo}/copilotos", response_model=EquipoOut, tags=["participantes"])
def agregar_copiloto_a_equipo(
    id_equipo: UUID,
    body: CopilotoCreate,
    current_user: str = Depends(get_current_user),
):
    equipo = buscar_equipo_por_id(id_equipo)
    copiloto = Copiloto(
        nombre=body.nombre,
        nacionalidad=body.nacionalidad,
        equipo=equipo.nombre,
        sincronizacion=body.sincronizacion,
        campeonatos_juntos=body.campeonatos_juntos,
    )
    equipo.agregar_copiloto(copiloto)
    return equipo_to_schema(equipo)


@app.post("/equipos/{id_equipo}/coches", response_model=EquipoOut, tags=["coches"])
def agregar_coche_a_equipo(
    id_equipo: UUID,
    body: CocheCreate,
    current_user: str = Depends(get_current_user),
):
    equipo = buscar_equipo_por_id(id_equipo)
    coche = Coche(
        modelo=body.modelo,
        marca=body.marca,
        grupo=body.grupo,
        año=body.año,
        equipo=equipo.nombre,
    )
    equipo.agregar_coche(coche)
    return equipo_to_schema(equipo)


# ---------- PARTICIPACIONES ----------

@app.post("/participaciones", response_model=ParticipacionOut, tags=["participaciones"])
def registrar_participacion(
    body: ParticipacionCreate,
    current_user: str = Depends(get_current_user),
):
    coche = buscar_coche_por_id(body.id_coche)
    piloto = buscar_piloto_por_id(body.id_piloto)
    copiloto = buscar_copiloto_por_id(body.id_copiloto)

    participacion = rally_service.registrar_participacion(
        coche=coche,
        piloto=piloto,
        copiloto=copiloto,
        resultado=body.resultado,
    )
    return participacion_to_schema(participacion)


@app.get("/participaciones", response_model=List[ParticipacionOut], tags=["participaciones"])
def listar_participaciones(
    current_user: str = Depends(get_current_user),
):
    return [participacion_to_schema(p) for p in rally_service.participaciones]
