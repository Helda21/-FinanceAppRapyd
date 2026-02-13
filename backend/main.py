################################################################################
# AUTHOR / AUTOR: Helio David Espinosa Contreras
# LinkedIn: https://www.linkedin.com/in/hdecontable/
# GitHub: https://github.com/Helda21
#
# 🔷 ENGLISH 🔷
# This project was created by Helio David Espinosa Contreras.
# Visit the links above for more information about the developer.
#
# 🔷 ESPAÑOL 🔷
# Este proyecto fue creado por Helio David Espinosa Contreras.
# Visite los enlaces anteriores para más información sobre el desarrollador.
#
# 🔷 עברית - HEBREW 🔷
# פרויקט זה נוצר על ידי Helio David Espinosa Contreras.
# בקרו בקישורים לעיל למידע נוסף על המפתח.
################################################################################

# ==========================================
# IMPORTS BASE
# ==========================================
import os
import shutil
import pandas as pd
import numpy as np

from fastapi import (
    FastAPI,
    UploadFile,
    File,
    Form,
    HTTPException,
    Depends,
    status
)
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.staticfiles import StaticFiles

# ==========================================
# SEGURIDAD
# ==========================================
import auth_utils

# ==========================================
# CORE LOGIC - BILLING
# ==========================================
from core_logic.Billing import conciliadorPA as cpPA
from core_logic.Billing import conciliadorCL as cpCL
from core_logic.Billing import conciliadorCO as cpCO
from core_logic.Billing import conciliadorAR as cpAR
from core_logic.Billing import conciliacionTPV as cf

# ==========================================
# CORE LOGIC - BI
# ==========================================
from core_logic.BI_analytics import bi_analytics as bi_logic
# ==========================================
# CORE LOGIC - CONTABILIDAD
# ==========================================
from core_logic.contabilidad import crear_Liquidacion_CSV_panama as liq_pa

# ==========================================
# PATHS BASE
# ==========================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMP_DIR = os.path.join(BASE_DIR, "temp_uploads")
FRONTEND_DIR = os.path.join(BASE_DIR, "../frontend")

os.makedirs(TEMP_DIR, exist_ok=True)

# ==========================================
# APP FASTAPI
# ==========================================
app = FastAPI(title="FinanceApp API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================
# AUTH JWT
# ==========================================
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


async def get_current_user(token: str = Depends(oauth2_scheme)) -> str:
    user = auth_utils.decode_token(token)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales inválidas",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


@app.post("/token")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    users_db = auth_utils.get_users_db()

    username = form_data.username
    password = form_data.password

    if username not in users_db:
        raise HTTPException(status_code=400, detail="Usuario o contraseña incorrectos")

    stored_pass = users_db[username]["password"]

    if not auth_utils.verify_password(password, stored_pass):
        raise HTTPException(status_code=400, detail="Usuario o contraseña incorrectos")

    access_token = auth_utils.create_access_token(data={"sub": username})
    return {"access_token": access_token, "token_type": "bearer"}

# ==========================================
# UTILIDADES
# ==========================================
def save_upload_file(upload_file: UploadFile, destination: str) -> None:
    with open(destination, "wb") as buffer:
        shutil.copyfileobj(upload_file.file, buffer)
    upload_file.file.close()


def clean_dataframe(df: pd.DataFrame):
    """
    Convierte NaN a None (JSON null) de forma segura y sin warnings de typing.
    """
    df = df.replace({np.nan: None})
    return df.to_dict(orient="records")

# ==========================================
# ENDPOINT CONCILIACIONES (BILLING)
# ==========================================
@app.post("/api/conciliar/{pais}")
async def conciliar(
    pais: str,
    file_ns: UploadFile = File(...),
    file_bbdd: UploadFile = File(...),
    current_user: str = Depends(get_current_user)
):
    filename_ns = file_ns.filename or "netsuite.xlsx"
    filename_bbdd = file_bbdd.filename or "bbdd.xlsx"

    ns_path = os.path.join(TEMP_DIR, filename_ns)
    bbdd_path = os.path.join(TEMP_DIR, filename_bbdd)

    save_upload_file(file_ns, ns_path)
    save_upload_file(file_bbdd, bbdd_path)

    try:
        if pais == "PA":
            resumen = cpPA.conciliar_archivos_pa(bbdd_path, ns_path)
        elif pais == "CL":
            resumen = cpCL.conciliar_archivos_cl(bbdd_path, ns_path)
        elif pais == "CO":
            resumen = cpCO.conciliar_archivos_co(bbdd_path, ns_path)
        elif pais == "AR":
            resumen = cpAR.conciliar_archivos_ar(bbdd_path, ns_path)
        elif pais == "TPV_GENERIC":
            df = cf.conciliar_archivos(
                path_ns=ns_path,
                path_bbdd=bbdd_path,
                pais="GENERIC"
            )
            return JSONResponse(
                content={
                    "status": "success",
                    "data": {"tpv_result": clean_dataframe(df)}
                }
            )
        else:
            raise HTTPException(status_code=400, detail="País no soportado")

        return JSONResponse(
            content={
                "status": "success",
                "data": {
                    "medios_pago": clean_dataframe(
                        resumen.get("medios_pago", pd.DataFrame())
                    ),
                    "cuentas_contables": clean_dataframe(
                        resumen.get("cuentas_contables", pd.DataFrame())
                    ),
                    "conciliacion_concepto": clean_dataframe(
                        resumen.get("conciliacion_concepto", pd.DataFrame())
                    ),
                },
            }
        )

    finally:
        if os.path.exists(ns_path):
            os.remove(ns_path)
        if os.path.exists(bbdd_path):
            os.remove(bbdd_path)

# ==========================================
# ENDPOINT CONTABILIDAD – LIQUIDACIÓN PANAMÁ
# ==========================================

# 1. Endpoint para procesar y ver la vista previa (JSON)
# AHORA RECIBE 2 ARCHIVOS
@app.post("/api/liquidacion/panama/preview")
async def preview_liquidacion_panama(
    file_sigma: UploadFile = File(...),
    file_params: UploadFile = File(...) 
):
    # Leemos ambos archivos en memoria
    content_sigma = await file_sigma.read()
    content_params = await file_params.read()
    
    # Enviamos ambos a la función de lógica
    return liq_pa.procesar_liquidacion_panama_preview(content_sigma, content_params)

# 2. Endpoint para descargar (ESTE SE QUEDA IGUAL)
@app.get("/api/liquidacion/panama/download/{filename}")
async def download_liquidacion_panama(filename: str):
    file_path = os.path.join(liq_pa.TEMP_DIR, filename)

    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="El archivo ha expirado o no existe.")

    return FileResponse(file_path, filename=filename, media_type="text/csv")

# ==========================================
# BI ANALYTICS
# ==========================================
@app.post("/api/bi/upload")
async def upload_bi_file(
    file_bi: UploadFile = File(...),
    current_user: str = Depends(get_current_user)
):
    filename_bi = file_bi.filename or "bi_data.xlsx"
    path = os.path.join(TEMP_DIR, filename_bi)
    save_upload_file(file_bi, path)
    return bi_logic.cargar_datos_bi(path)


@app.get("/api/bi/data")
async def get_bi_data(
    filename: str,
    pais: str = "ALL",
    current_user: str = Depends(get_current_user)
):
    path = os.path.join(TEMP_DIR, filename)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Archivo no encontrado")
    return bi_logic.procesar_dashboard(path, pais)

# ==========================================
# FRONTEND
# ==========================================
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


@app.get("/")
async def root():
    return FileResponse(os.path.join(FRONTEND_DIR, "login.html"))


@app.get("/{filename}")
async def serve_html(filename: str):
    file_path = os.path.join(FRONTEND_DIR, filename)
    if os.path.exists(file_path):
        return FileResponse(file_path)
    raise HTTPException(status_code=404, detail="Archivo no encontrado")

# ==========================================
# RUN LOCAL
# ==========================================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )