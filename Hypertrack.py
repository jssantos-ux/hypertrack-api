from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from supabase import create_client, Client
from datetime import date

# 1. Inicializar la app de FastAPI
app = FastAPI(title="HyperTrack API - MVP")

# 2. Configuración y Conexión con Supabase
SUPABASE_URL = "https://kjttsiwahgxcuvkiylay.supabase.co"

# ⚠️ PEGA AQUÍ TU API KEY COMPLETA (la que copiaste de Publishable Key)
SUPABASE_KEY = "sb_publishable_-l8a1vGq9zBenoNhhzDVqw_lsEgn..." 

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)


# 3. Modelo de datos para recibir la información desde la app
class RegistroCreate(BaseModel):
    ejercicio_id: str
    peso_kg: float
    repeticiones: int
    fecha: date | None = None  # Opcional: si no se envía, toma la fecha de hoy


# --- RUTAS DE LA API (ENDPOINTS) ---

# Ruta de bienvenida para saber si la API está encendida
@app.get("/")
def inicio():
    return {"mensaje": "API de Hipertrofia activa y lista para el MVP"}


# 1. RUTA PARA OBTENER TODOS LOS EJERCICIOS (Llenar desplegable en la app)
@app.get("/ejercicios")
def obtener_ejercicios():
    respuesta = supabase.table("ejercicios").select("*").execute()
    return respuesta.data


# 2. RUTA PARA GUARDAR UN ENTRENAMIENTO DE HOY
@app.post("/registro")
def guardar_registro(datos: RegistroCreate):
    payload = {
        "ejercicio_id": datos.ejercicio_id,
        "peso_kg": datos.peso_kg,
        "repeticiones": datos.repeticiones
    }
    if datos.fecha:
        payload["fecha"] = str(datos.fecha)

    respuesta = supabase.table("registros").insert(payload).execute()
    
    if not respuesta.data:
        raise HTTPException(status_code=400, detail="Error al guardar el registro")
        
    return {"estado": "éxito", "datos": respuesta.data}


# 3. RUTA PARA OBTENER EL HISTORIAL PARA LA GRÁFICA
@app.get("/progreso/{ejercicio_id}")
def obtener_progreso_ejercicio(ejercicio_id: str):
    respuesta = (
        supabase.table("registros")
        .select("fecha, peso_kg, repeticiones")
        .eq("ejercicio_id", ejercicio_id)
        .order("fecha", desc=False)
        .execute()
    )
    return respuesta.data
