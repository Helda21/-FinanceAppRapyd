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

import requests
from requests_oauthlib import OAuth1

# --- 1. CONFIGURACIÓN DE CREDENCIALES ---
# (Copia aquí los datos que me pasaste)
ACCOUNT_ID = "3773733_SB1"
CONSUMER_KEY = "d31d061cd5065236a258fa30b50caf76e68de2ad1a3b275ed75750f79b8ce5d4"
CONSUMER_SECRET = "b524d0af7f219b48af4741e91f5195bc1bdf6dbe162147f3afeae9e6e44b7b5f"
TOKEN_ID = "6f44cb4a9af92e07c3eaab570293fc112f2bec79a36233f9598c2afcac9cedae"
TOKEN_SECRET = "29f6444eaf45ec04eecf9ef05696b36a94afd341d9b342581ddc63bd0c885726"

# --- 2. CONFIGURACIÓN DE LA URL ---
# Mañana, cuando tengas el script, actualizaremos esta variable.
# Una URL de RESTlet se ve usualmente así:
# https://<accountID>.restlets.api.netsuite.com/app/site/hosting/restlet.nl?script=XXX&deploy=XXX

# Lógica para convertir el Account ID al formato de URL (SB1 usa guiones medios)
url_account_id = ACCOUNT_ID.lower().replace('_', '-')
BASE_URL = f"https://{url_account_id}.restlets.api.netsuite.com"

# AQUÍ PONDREMOS LA RUTA FINAL MAÑANA (Ejemplo: /app/site/hosting/restlet.nl?script=123&deploy=1)
RESTLET_PATH = "" 

# --- 3. CREAR LA AUTENTICACIÓN OAUTH 1.0 ---
auth = OAuth1(
    CONSUMER_KEY,
    client_secret=CONSUMER_SECRET,
    resource_owner_key=TOKEN_ID,
    resource_owner_secret=TOKEN_SECRET,
    realm=ACCOUNT_ID, # Importante: NetSuite requiere el realm
    signature_method='HMAC-SHA256' # NetSuite usa SHA256
)

# --- 4. FUNCIÓN DE PRUEBA ---
def test_connection():
    if not RESTLET_PATH:
        print("❌ Error: Falta la URL del RESTlet. Esperando configuración...")
        return

    full_url = BASE_URL + RESTLET_PATH
    
    print(f"Intentando conectar a: {full_url}")
    
    headers = {
        "Content-Type": "application/json"
    }

    try:
        # Ejemplo de petición GET (Cambiar a POST si el RESTlet espera datos)
        response = requests.get(full_url, auth=auth, headers=headers)
        
        print(f"Código de Estado: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ Conexión Exitosa!")
            print("Respuesta:", response.json())
        else:
            print("⚠️ Error en la conexión:")
            print(response.text)
            
    except Exception as e:
        print(f"Error crítico: {e}")

if __name__ == "__main__":
    test_connection()