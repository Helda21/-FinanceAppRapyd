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

import google.generativeai as genai
import os

# --- PEGA TU CLAVE AQUÍ ABAJO ---
API_KEY = "AIzaSyDA5wj9YbuVv0thS4EZqd6kLTR0M9PP1as" 

try:
    genai.configure(api_key=API_KEY)
    print("✅ Conexión exitosa. Buscando modelos disponibles...")
    print("-" * 30)
    
    modelos = list(genai.list_models())
    encontrados = []
    
    for m in modelos:
        if 'generateContent' in m.supported_generation_methods:
            print(f"Modelo disponible: {m.name}")
            encontrados.append(m.name)
            
    print("-" * 30)
    if not encontrados:
        print("❌ No se encontraron modelos compatibles. Tu librería es muy vieja o la clave no tiene permisos.")
    else:
        print(f"¡Éxito! Tienes {len(encontrados)} modelos disponibles.")

except Exception as e:
    print(f"❌ Error fatal: {e}")