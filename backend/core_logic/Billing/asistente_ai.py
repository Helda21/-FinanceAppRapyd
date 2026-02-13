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
# בקרו בקישורים לעיבל למידע נוסף על המפתח.
################################################################################

import ollama
import pandas as pd
import os
import requests
from datetime import datetime

class AsistenteConciliacion:
    def __init__(self, api_key=None):
        # Usamos el modelo ligero para velocidad
        self.model_name = "llama3.2"  
        self.memoria_path = "memoria_conciliaciones.txt"
        self.contexto_actual = ""
        self.historial_chat = []

        # Inicializar memoria si no existe
        if not os.path.exists(self.memoria_path):
            with open(self.memoria_path, "w", encoding="utf-8") as f:
                f.write(f"MEMORIA FINANCIERA (Iniciada: {datetime.now()})\n=========================================\n")

    def _verificar_ollama(self):
        """Verifica si el servidor de Ollama está respondiendo"""
        try:
            requests.get("http://localhost:11434", timeout=2)
            return True
        except:
            return False

    def _generar_reglas_negocio(self):
        """
        Define el 'Manual de Instrucciones' para que la IA entienda los datos
        y no invente errores técnicos.
        """
        return """
        ### REGLAS DE NEGOCIO Y CONTEXTO TÉCNICO (LEER ATENTAMENTE):
        
        1. INTERPRETACIÓN DE VALORES VACÍOS (NaN / None):
           - Si ves 'NaN', 'nan' o espacios vacíos en las columnas de valores, NO SON ERRORES DE SISTEMA.
           - SIGNIFICADO: El registro existe en un lado (ej. NetSuite) pero NO cruzó con el otro (BBDD).
           - ACCIÓN: Debes reportarlo como una "Partida Conciliatoria" o "Pendiente de cobro/pago".

        2. REGLAS DE PROCESAMIENTO APLICADAS (PYTHON):
           - Tolerancia: Se aplicó un margen de ±0.6 unidades. Diferencias menores a esto son 0.
           - Chile (CL): Los conceptos 'Ingresos FX' en NetSuite fueron transformados a 'Revenue_fx'.
           - Argentina (AR): Se agruparon pagadores usando lógica difusa (Fuzzy Matching).
           - Panamá (PA): Se filtraron transacciones 'Tpv_Guarantee'.

        3. TU ROL:
           - Eres un Auditor Senior de Finanzas (FinOps).
           - Tu objetivo es explicar las diferencias financieras.
           - NUNCA digas que hay "errores de memoria", "corrupción de base de datos" o "fallos de servidor".
           - Si faltan datos, asume que es un tema de negocio (falta facturar, falta liquidar), no técnico.
        """

    def _guardar_aprendizaje(self, texto):
        """Guarda el contexto en el archivo de texto local"""
        try:
            fecha = datetime.now().strftime("%Y-%m-%d %H:%M")
            entrada = f"\n\n--- SESIÓN {fecha} ---\n{texto}\n----------------"
            with open(self.memoria_path, "a", encoding="utf-8") as f:
                f.write(entrada)
        except:
            pass

    def preparar_contexto(self, resumen_data):
        """
        Convierte los datos en texto e inyecta las reglas de negocio.
        """
        # 1. Inyectar el manual de reglas primero
        texto_completo = self._generar_reglas_negocio()
        texto_completo += "\n\n### DATOS DE LA CONCILIACIÓN ACTUAL:\n"
        
        # 2. Procesar los DataFrames
        if isinstance(resumen_data, pd.DataFrame):
             # Caso TPV
             texto_completo += self._procesar_dataframe(resumen_data, "Conciliación TPV")
        elif isinstance(resumen_data, dict):
            # Caso Ingresos: Priorizar tablas críticas
            orden_prioridad = ['medios_pago', 'cuentas_contables', 'conciliacion_concepto', 'netsuite_procesado']
            
            # Procesar prioritarios
            for nombre in orden_prioridad:
                if nombre in resumen_data and isinstance(resumen_data[nombre], pd.DataFrame):
                    texto_completo += self._procesar_dataframe(resumen_data[nombre], nombre)
            
            # Procesar el resto
            for nombre, df in resumen_data.items():
                if nombre not in orden_prioridad and isinstance(df, pd.DataFrame) and not df.empty:
                    texto_completo += self._procesar_dataframe(df, nombre)
        
        self.contexto_actual = texto_completo
        
        # Guardar en memoria histórica
        self._guardar_aprendizaje(texto_completo)

    def _procesar_dataframe(self, df, nombre):
        """Convierte un DataFrame a texto, priorizando errores"""
        if df.empty:
            return ""
            
        txt = f"\n--- TABLA: {nombre} ---\n"
        
        # Limpieza de columnas técnicas que la IA no necesita
        cols_a_ignorar = ['_merge', 'abs_diff', 'fila_hash', 'primeros_bytes', 'index']
        cols_validas = [c for c in df.columns if c not in cols_a_ignorar]
        df_limpio = df[cols_validas].copy()

        # Estrategia: Mostrar primero lo que está mal (Diferencias)
        if 'Diferencia' in df_limpio.columns:
            # Filtrar donde la diferencia NO es cero
            df_diferencias = df_limpio[df_limpio['Diferencia'] != 0]
            
            if not df_diferencias.empty:
                txt += f"⚠️ ESTADO: Se encontraron {len(df_diferencias)} registros con diferencias.\n"
                txt += "DETALLE DE LAS DIFERENCIAS (Analizar esto):\n"
                # Usamos to_string para formato simple que entiende Llama3
                try:
                    txt += df_diferencias.head(15).to_markdown(index=False) + "\n\n"
                except:
                    txt += df_diferencias.head(15).to_string(index=False) + "\n\n"
            else:
                txt += "✅ ESTADO: Conciliación cuadrada (Diferencia = 0).\n"
                if 'Valor_NetSuite' in df_limpio.columns:
                    total = df_limpio['Valor_NetSuite'].sum()
                    txt += f"Monto total conciliado: ${total:,.2f}\n"
        else:
            # Si no hay columna diferencia, mostrar resumen general
            try:
                txt += df_limpio.head(5).to_markdown(index=False) + "\n"
            except:
                txt += df_limpio.head(5).to_string(index=False) + "\n"
            
        return txt

    def enviar_mensaje(self, mensaje_usuario):
        """Envía la consulta a Ollama con el contexto enriquecido"""
        
        # 1. Verificar conexión
        if not self._verificar_ollama():
            return "⚠️ Error: Ollama no está ejecutándose en tu PC.\nAbre una terminal y escribe: 'ollama run llama3.2'"

        try:
            # 2. Construir el Prompt Maestro
            prompt_sistema = f"""
            {self.contexto_actual}
            
            PREGUNTA DEL USUARIO: "{mensaje_usuario}"
            
            INSTRUCCIONES DE RESPUESTA:
            - Responde únicamente basándote en los datos de arriba.
            - Si preguntas por diferencias, enfócate en la tabla que muestra diferencias.
            - Recuerda: NaN significa que falta el dato en ese lado, no es un error técnico.
            - Sé breve y profesional.
            """

            messages = [{'role': 'user', 'content': prompt_sistema}]
            
            # 3. Llamar a la IA Local
            response = ollama.chat(model=self.model_name, messages=messages)
            return response['message']['content']

        except Exception as e:
            return f"Error interno de IA: {str(e)}"