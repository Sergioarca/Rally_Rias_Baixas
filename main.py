from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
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
from services.authservice import AuthService

# ============================================================
# CONFIGURACIÓN APP
# ============================================================

app = FastAPI(
    title="API Rally Rías Baixas",
    version="Proyecto Final",
    description="API con OAuth2, sistema de admins y gestión de rally"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

rally_service = RallyService()
auth_service = AuthService()

# ============================================================
# SEGURIDAD
# ============================================================

SECRET_KEY = "CAMBIA_ESTA_CLAVE_EN_PRODUCCION"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 180

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(token: str = Depends(oauth2_scheme)) -> str:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Token inválido")
        return username
    except JWTError:
        raise HTTPException(status_code=401, detail="Token inválido o expirado")


# ============================================================
# ESQUEMAS Pydantic
# ============================================================

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class AdminRegisterRequest(BaseModel):
    username: str
    password: str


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


class ParticipacionCreate(BaseModel):
    id_equipo: UUID
    id_coche: UUID
    id_piloto: UUID
    id_copiloto: UUID


class ParticipacionOut(BaseModel):
    id_participacion: UUID
    fecha: datetime
    resultado: str
    coche: CocheOut
    piloto: ParticipanteOut
    copiloto: ParticipanteOut


# ============================================================
# HELPERS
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
    }
    if isinstance(p, Piloto):
        base["experiencia"] = p.experiencia
        base["victorias"] = p.victorias
    if isinstance(p, Copiloto):
        base["sincronizacion"] = p.sincronizacion
        base["campeonatos_juntos"] = p.campeonatos_juntos
    return ParticipanteOut(**base)


def equipo_to_schema(e: Equipo) -> EquipoOut:
    return EquipoOut(
        id_equipo=e.id_equipo,
        nombre=e.nombre,
        pilotos=[participante_to_schema(p, "piloto") for p in e.pilotos],
        copilotos=[participante_to_schema(c, "copiloto") for c in e.copilotos],
        coches=[coche_to_schema(c) for c in e.coches],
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


# ============================================================
# ENDPOINTS
# ============================================================

@app.get("/")
def root():
    return RedirectResponse("/docs")


# ---------- AUTH ----------
@app.post("/auth/register", tags=["auth"])
def register_admin(body: AdminRegisterRequest):
    try:
        admin = auth_service.create_admin(body.username, body.password)
        return {"message": "Admin creado correctamente", "username": admin.username}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/auth/token", response_model=TokenResponse, tags=["auth"])
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    if not auth_service.authenticate(form_data.username, form_data.password):
        raise HTTPException(status_code=401, detail="Credenciales incorrectas")
    token = create_access_token({"sub": form_data.username})
    return TokenResponse(access_token=token)


# ---------- EQUIPOS ----------
@app.post("/equipos", response_model=EquipoOut, tags=["equipos"])
def crear_equipo(body: EquipoCreate, user: str = Depends(get_current_user)):
    equipo = Equipo(body.nombre)
    rally_service.registrar_equipo(equipo)
    return equipo_to_schema(equipo)


@app.get("/equipos", response_model=List[EquipoOut], tags=["equipos"])
def listar_equipos(user: str = Depends(get_current_user)):
    return [equipo_to_schema(e) for e in rally_service.equipos]


@app.get("/equipos/{id_equipo}", response_model=EquipoOut, tags=["equipos"])
def obtener_equipo(id_equipo: UUID, user: str = Depends(get_current_user)):
    equipo = next((e for e in rally_service.equipos if e.id_equipo == id_equipo), None)
    if not equipo:
        raise HTTPException(status_code=404, detail="Equipo no encontrado")
    return equipo_to_schema(equipo)


@app.delete("/equipos/{id_equipo}", tags=["equipos"])
def eliminar_equipo(id_equipo: UUID, user: str = Depends(get_current_user)):
    equipo = next((e for e in rally_service.equipos if e.id_equipo == id_equipo), None)
    if not equipo:
        raise HTTPException(status_code=404, detail="Equipo no encontrado")

    # borrar participaciones de ese equipo
    rally_service.participaciones = [
        p for p in rally_service.participaciones if p.coche.equipo != equipo.nombre
    ]
    # borrar el equipo
    rally_service.equipos = [e for e in rally_service.equipos if e.id_equipo != id_equipo]

    return {"message": "Equipo eliminado"}


# ---------- PILOTOS ----------
@app.post("/equipos/{id_equipo}/pilotos", response_model=EquipoOut, tags=["participantes"])
def agregar_piloto(id_equipo: UUID, body: PilotoCreate, user: str = Depends(get_current_user)):
    equipo = next((e for e in rally_service.equipos if e.id_equipo == id_equipo), None)
    if not equipo:
        raise HTTPException(status_code=404, detail="Equipo no encontrado")

    # no permitir mismo piloto por nombre en dos equipos ni duplicado
    for e in rally_service.equipos:
        for p in e.pilotos:
            if p.nombre.lower() == body.nombre.lower():
                if e.id_equipo == id_equipo:
                    raise HTTPException(status_code=400, detail="Ese piloto ya está registrado en este equipo")
                else:
                    raise HTTPException(
                        status_code=400,
                        detail=f"El piloto {body.nombre} ya está inscrito en el equipo {e.nombre}",
                    )

    piloto = Piloto(
        nombre=body.nombre,
        nacionalidad=body.nacionalidad,
        equipo=equipo.nombre,
        experiencia=body.experiencia,
        victorias=body.victorias,
    )
    equipo.agregar_piloto(piloto)
    return equipo_to_schema(equipo)


@app.delete("/equipos/{id_equipo}/pilotos/{id_piloto}", tags=["participantes"])
def eliminar_piloto(id_equipo: UUID, id_piloto: UUID, user: str = Depends(get_current_user)):
    equipo = next((e for e in rally_service.equipos if e.id_equipo == id_equipo), None)
    if not equipo:
        raise HTTPException(status_code=404, detail="Equipo no encontrado")

    # borrar participaciones donde aparezca ese piloto
    rally_service.participaciones = [
        p for p in rally_service.participaciones if p.piloto.id_participante != id_piloto
    ]
    equipo.pilotos = [p for p in equipo.pilotos if p.id_participante != id_piloto]
    return equipo_to_schema(equipo)


# ---------- COPILOTOS ----------
@app.post("/equipos/{id_equipo}/copilotos", response_model=EquipoOut, tags=["participantes"])
def agregar_copiloto(id_equipo: UUID, body: CopilotoCreate, user: str = Depends(get_current_user)):
    equipo = next((e for e in rally_service.equipos if e.id_equipo == id_equipo), None)
    if not equipo:
        raise HTTPException(status_code=404, detail="Equipo no encontrado")

    # no permitir mismo copiloto por nombre en dos equipos ni duplicado
    for e in rally_service.equipos:
        for c in e.copilotos:
            if c.nombre.lower() == body.nombre.lower():
                if e.id_equipo == id_equipo:
                    raise HTTPException(status_code=400, detail="Ese copiloto ya está registrado en este equipo")
                else:
                    raise HTTPException(
                        status_code=400,
                        detail=f"El copiloto {body.nombre} ya está inscrito en el equipo {e.nombre}",
                    )

    copiloto = Copiloto(
        nombre=body.nombre,
        nacionalidad=body.nacionalidad,
        equipo=equipo.nombre,
        sincronizacion=body.sincronizacion,
        campeonatos_juntos=body.campeonatos_juntos,
    )
    equipo.agregar_copiloto(copiloto)
    return equipo_to_schema(equipo)


@app.delete("/equipos/{id_equipo}/copilotos/{id_copiloto}", tags=["participantes"])
def eliminar_copiloto(id_equipo: UUID, id_copiloto: UUID, user: str = Depends(get_current_user)):
    equipo = next((e for e in rally_service.equipos if e.id_equipo == id_equipo), None)
    if not equipo:
        raise HTTPException(status_code=404, detail="Equipo no encontrado")

    rally_service.participaciones = [
        p for p in rally_service.participaciones if p.copiloto.id_participante != id_copiloto
    ]
    equipo.copilotos = [c for c in equipo.copilotos if c.id_participante != id_copiloto]
    return equipo_to_schema(equipo)


# ---------- COCHES ----------
@app.post("/equipos/{id_equipo}/coches", response_model=EquipoOut, tags=["coches"])
def agregar_coche(id_equipo: UUID, body: CocheCreate, user: str = Depends(get_current_user)):
    equipo = next((e for e in rally_service.equipos if e.id_equipo == id_equipo), None)
    if not equipo:
        raise HTTPException(status_code=404, detail="Equipo no encontrado")

    # no permitir mismo coche (marca+modelo+año) en otro equipo ni duplicado
    for e in rally_service.equipos:
        for c in e.coches:
            if (
                c.marca.lower() == body.marca.lower()
                and c.modelo.lower() == body.modelo.lower()
                and c.año == body.año
            ):
                if e.id_equipo == id_equipo:
                    raise HTTPException(status_code=400, detail="Ese coche ya está registrado en este equipo")
                else:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Este coche ya está inscrito en el equipo {e.nombre}",
                    )

    coche = Coche(
        modelo=body.modelo,
        marca=body.marca,
        grupo=body.grupo,
        año=body.año,
        equipo=equipo.nombre,
    )
    equipo.agregar_coche(coche)
    return equipo_to_schema(equipo)


@app.delete("/equipos/{id_equipo}/coches/{id_coche}", tags=["coches"])
def eliminar_coche(id_equipo: UUID, id_coche: UUID, user: str = Depends(get_current_user)):
    equipo = next((e for e in rally_service.equipos if e.id_equipo == id_equipo), None)
    if not equipo:
        raise HTTPException(status_code=404, detail="Equipo no encontrado")

    rally_service.participaciones = [
        p for p in rally_service.participaciones if p.coche.id_coche != id_coche
    ]
    equipo.coches = [c for c in equipo.coches if c.id_coche != id_coche]
    return equipo_to_schema(equipo)


# ---------- PARTICIPACIONES (INSCRIPCIONES) ----------
@app.post("/participaciones", response_model=ParticipacionOut, tags=["participaciones"])
def registrar_participacion(body: ParticipacionCreate, user: str = Depends(get_current_user)):
    equipo = next((e for e in rally_service.equipos if e.id_equipo == body.id_equipo), None)
    if not equipo:
        raise HTTPException(status_code=404, detail="Equipo no encontrado")

    coche = next((c for c in equipo.coches if c.id_coche == body.id_coche), None)
    if not coche:
        raise HTTPException(status_code=400, detail="Ese coche no pertenece al equipo")

    piloto = next((p for p in equipo.pilotos if p.id_participante == body.id_piloto), None)
    if not piloto:
        raise HTTPException(status_code=400, detail="Ese piloto no pertenece al equipo")

    copiloto = next((c for c in equipo.copilotos if c.id_participante == body.id_copiloto), None)
    if not copiloto:
        raise HTTPException(status_code=400, detail="Ese copiloto no pertenece al equipo")

    # El piloto no puede inscribirse con otro equipo
    for part in rally_service.participaciones:
        if part.piloto.id_participante == body.id_piloto and part.coche.equipo != equipo.nombre:
            raise HTTPException(status_code=400, detail="El piloto ya participó con otro equipo")

    # El copiloto tampoco
    for part in rally_service.participaciones:
        if part.copiloto.id_participante == body.id_copiloto and part.coche.equipo != equipo.nombre:
            raise HTTPException(status_code=400, detail="El copiloto ya participó con otro equipo")

    # Registro como inscripción
    participacion = rally_service.registrar_participacion(
        coche=coche,
        piloto=piloto,
        copiloto=copiloto,
        resultado="Inscrito",
    )
    return participacion_to_schema(participacion)


@app.get("/participaciones", response_model=List[ParticipacionOut], tags=["participaciones"])
def listar_participaciones(user: str = Depends(get_current_user)):
    return [participacion_to_schema(p) for p in rally_service.participaciones]


@app.delete("/participaciones/{id_participacion}", tags=["participaciones"])
def eliminar_participacion(id_participacion: UUID, user: str = Depends(get_current_user)):
    participacion = next(
        (p for p in rally_service.participaciones if p.id_participacion == id_participacion),
        None
    )
    if not participacion:
        raise HTTPException(status_code=404, detail="Participación no encontrada")

    rally_service.participaciones = [
        p for p in rally_service.participaciones if p.id_participacion != id_participacion
    ]

    return {"message": "Participación eliminada"}
