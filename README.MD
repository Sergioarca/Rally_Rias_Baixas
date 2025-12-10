# API Rally Rías Baixas

Proyecto final de **Arquitectura de Software** basado en un microservicio en **Python + FastAPI** para la gestión del Rally Rías Baixas:

- Gestión de **equipos**, **pilotos**, **copilotos** y **coches**.  
- Registro de **participaciones** en el rally.  
- Autenticación mediante **JWT**.  
- Despliegue como contenedor **Docker**.  
- Interfaz web (`Panel_Gestion_Rally.html`) para interactuar con la API de forma visual.

---

## 1. Estructura del proyecto

RallyRiasBaixas/
├── main.py                    # API FastAPI (endpoints, JWT, CORS)
├── models/                    # Clases de dominio (Coche, Equipo, Piloto, Copiloto, Participacion...)
├── services/
│   └── rallyservice.py        # Lógica de negocio (RallyService)
├── requirements.txt           # Dependencias de Python
├── Dockerfile                 # Imagen Docker del microservicio
└── Panel_Gestion_Rally.html   # Interfaz web para la demo

## 2. Requisitos previos

Para ejecutar el proyecto sin Docker:

Python 3.12 o 3.13

pip instalado

Para ejecutarlo con Docker:

Docker Desktop (o compatible) instalado y en ejecución.

## 3. Ejecución local (sin Docker)

### 3.1. Clonar el repositorio
git clone https://github.com/tu-usuario/tu-repo.git
cd tu-repo/RallyRiasBaixas


Ajusta la URL y la ruta según el nombre real de tu repositorio.

###  3.2. (Opcional) Crear y activar entorno virtual
python -m venv venv
#### Windows
venv\Scripts\activate
#### Linux/Mac
source venv/bin/activate

### 3.3. Instalar dependencias
pip install -r requirements.txt

### 3.4. Lanzar el servidor FastAPI
uvicorn main:app --reload --port 8080

El servidor arrancará en:

http://127.0.0.1:8080

### 3.5. Probar la API

Documentación interactiva (Swagger):
http://localhost:8080/docs

## 4. Autenticación (JWT)

La API usa un usuario de prueba en memoria:

Usuario: admin

Contraseña: admin

Para obtener un token JWT:

En http://localhost:8080/docs, usar POST /auth/login.

Enviar:

{
  "username": "admin",
  "password": "admin"
}


Copiar el access_token devuelto y pulsar Authorize en Swagger.

En el cuadro, poner:

Bearer <token>


A partir de ahí se pueden usar los endpoints protegidos (/equipos, /participaciones, etc.).

## 5. Ejecución con Docker

### 5.1. Construir la imagen

Desde la carpeta RallyRiasBaixas:

docker build -t api-rally .

### 5.2. Ejecutar el contenedor
docker run -p 8080:8080 api-rally


La API quedará disponible en:

http://localhost:8080


Swagger: http://localhost:8080/docs

Mismo flujo de login (usuario admin, contraseña admin).

## 6. Interfaz web (Panel_Gestion_Rally.html)

El proyecto incluye una interfaz ligera en HTML/JS que consume la API:

Archivo: Panel_Gestion_Rally.html

Funcionalidades:

Login y almacenamiento del token JWT.

Crear equipos.

Listar equipos.

Seleccionar un equipo y ver:

Pilotos

Copilotos

Coches

Añadir pilotos, copilotos y coches al equipo seleccionado.

### 6.1. Cómo usar la interfaz

Asegurarse de que la API está corriendo en http://localhost:8080.

Abrir Panel_Gestion_Rally.html en el navegador (doble clic o “Open with browser”).

En la interfaz:

Introducir usuario y contraseña (admin / admin) y pulsar Iniciar sesión.

Crear un equipo con el formulario de “Nuevo equipo”.

Pulsar Cargar equipos y seleccionar uno.

Añadir pilotos, copilotos y coches desde la columna derecha.

FastAPI está configurado con CORS para permitir llamadas desde el HTML local.

### 7. Principales endpoints

Todos los endpoints están documentados en http://localhost:8080/docs.
Algunos de los más importantes:

POST /auth/login
Devuelve token JWT a partir de usuario y contraseña.

POST /equipos
Crea un nuevo equipo.

GET /equipos
Lista todos los equipos.

GET /equipos/{id_equipo}
Detalle de un equipo (pilotos, copilotos, coches).

POST /equipos/{id_equipo}/pilotos
Añadir piloto a un equipo.

POST /equipos/{id_equipo}/copilotos
Añadir copiloto a un equipo.

POST /equipos/{id_equipo}/coches
Añadir coche a un equipo.

POST /participaciones
Registrar una participación (coche + piloto + copiloto + resultado).

GET /participaciones
Listar participaciones registradas.

Todos los endpoints (excepto POST /auth/login) requieren un token JWT válido en la cabecera:

Authorization: Bearer <token>

## 8. Notas para la corrección

El proyecto muestra:

Modelo de dominio orientado a objetos (clases en models/).

Lógica de negocio encapsulada en RallyService (services/rallyservice.py).

Exposición de la lógica como API REST con FastAPI.

Autenticación con JWT.

Despliegue en contenedor Docker (Dockerfile).

Interfaz HTML sencilla (Panel_Gestion_Rally.html) consumiendo la API vía fetch.

Se recomienda probar primero la API desde http://localhost:8080/docs y después utilizar la interfaz Panel_Gestion_Rally.html para mostrar un flujo más visual en la demo:

Login

Crear equipo

Añadir pilotos / copilotos / coches

Consultar el detalle del equipo
