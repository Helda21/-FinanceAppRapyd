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

import pandas as pd
import numpy as np
import os
import uuid
from io import BytesIO
from datetime import datetime
from fastapi import HTTPException

# ==================== CONFIGURACIÓN ====================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMP_DIR = os.path.join(BASE_DIR, "temp_downloads") 

os.makedirs(TEMP_DIR, exist_ok=True)

# Mapeo de conceptos
MAPEO_CONCEPTOS_SIGMA = {
    'Contracargos Visa': ('Contracargos_ Visa', 'SUM.U_VALOR_BRUTO'),
    'Comision Contracargos Visa': ('Contracargos_ Visa', 'SUM.U_COSTO_CONTRACARGO'),
    'Comision local e internacional Visa': ('Abonos_Visa', 'SUM.U_COSTO_LOCAL_INTERNACIONAL'),
    'Comision local e internacional Mastercard': ('Abonos_Mastercard', 'SUM.U_COSTO_LOCAL_INTERNACIONAL'),
    'Costo de procesamiento Visa': ('Abonos_Visa', 'SUM.U_COSTO_PROCESAMIENTO_'),
    'Costo de procesamiento Mastercard': ('Abonos_Mastercard', 'SUM.U_COSTO_PROCESAMIENTO_'),
    'Impuesto ITBMS Visa': ('Abonos_Visa', 'SUM.U_IMPUESTO_ITBMS'),
    'Impuesto ITBMS Mastercard': ('Abonos_Mastercard', 'SUM.U_IMPUESTO_ITBMS')
}

MESES_ES = {
    1: 'Enero', 2: 'Febrero', 3: 'Marzo', 4: 'Abril',
    5: 'Mayo', 6: 'Junio', 7: 'Julio', 8: 'Agosto',
    9: 'Septiembre', 10: 'Octubre', 11: 'Noviembre', 12: 'Diciembre'
}

# Valores fijos
SUBSIDIARY = "Gelsa USD : Empresa principal : PayU_PA"
MONEDA = "US Dollar"
UBICACION = "Panama"
BANCOS = "Banistmo"
MEDIO_PAGO = "Metropago (SIGMA)"
APROBADOR = "Erika Mayerly Cespedes Aguirre"
TIPO_ENTRADA = "Liquidación Bancaria"
DEPARTMENT_OPERATIONS = "Operations : Reconciliations"

def procesar_liquidacion_panama_preview(content_sigma: bytes, content_params: bytes):
    """
    Procesa los archivos en memoria y devuelve JSON compatible con FastAPI.
    """
    try:
        # 1. Cargar Parámetros
        try:
            df_params = pd.read_excel(BytesIO(content_params), sheet_name='liquidacion_panama')
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Error en archivo de Parámetros: {str(e)}")

        # 2. Cargar Excel SIGMA
        try:
            df_sigma = pd.read_excel(BytesIO(content_sigma), sheet_name='SIGMA')
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Error en archivo SIGMA: {str(e)}")

        # 3. Obtener Periodo
        try:
            ano = int(df_sigma['U_ANO_ABONO_'].mode()[0])
            mes = int(df_sigma['U_MES_ABONO'].mode()[0])
        except Exception:
            raise HTTPException(status_code=400, detail="No se encontraron columnas de Año/Mes en SIGMA.")

        # 4. Procesar Datos
        registros = []
        
        for concepto, (tipo_transaccion, columna_valor) in MAPEO_CONCEPTOS_SIGMA.items():
            if 'U_TIPO_TRANSACCION' not in df_sigma.columns: continue
            if tipo_transaccion not in df_sigma['U_TIPO_TRANSACCION'].values: continue

            df_filtrado = df_sigma[df_sigma['U_TIPO_TRANSACCION'] == tipo_transaccion].copy()
            
            if df_filtrado.empty or columna_valor not in df_filtrado.columns: continue
            
            valor_total = df_filtrado[columna_valor].sum()
            
            if pd.isna(valor_total) or valor_total == 0: continue

            param = df_params[df_params['Concepto'] == concepto]
            if param.empty: continue
            
            cta_contable = param.iloc[0]['Cuenta contable']
            cta_contra = param.iloc[0]['Cuenta Contrapartida']
            naturaleza = str(param.iloc[0]['Naturaleza']).strip()
            franquicia = param.iloc[0]['Franquicia']
            nombre_partida = param.iloc[0]['Nombre Partida']
            nombre_contrapartida = param.iloc[0]['Nombre Contrapartida']
            
            invertir = False
            if (naturaleza == '+' and valor_total < 0) or (naturaleza == '-' and valor_total > 0):
                invertir = True
            
            valor_abs = abs(valor_total)
            # Formatear para CSV (coma decimal)
            val_fmt = f"{valor_abs:.2f}".replace('.', ',')
            
            deb1, cred1 = (val_fmt, '0') if not invertir else ('0', val_fmt)
            deb2, cred2 = ('0', val_fmt) if not invertir else (val_fmt, '0')

            suffix_franq = 'Mastercard' if tipo_transaccion == 'Abonos_Mastercard' else 'Visa'
            external_id = f"Sigma Dolares_{MESES_ES[mes]}-{ano}_{suffix_franq}"
            descripcion = f"Liquidación TC {suffix_franq} - {MESES_ES[mes]} {ano}"
            
            ultimo_dia = pd.Timestamp(ano, mes, 1) + pd.offsets.MonthEnd(0)
            fecha_str = ultimo_dia.strftime('%d/%m/%Y')
            primer_dia = pd.Timestamp(ano, mes, 1).strftime('%d/%m/%Y')

            dept_cont = DEPARTMENT_OPERATIONS if str(cta_contable).startswith('5') else ""
            dept_contra = DEPARTMENT_OPERATIONS if str(cta_contra).startswith('5') else ""

            nom_p = nombre_partida if pd.notna(nombre_partida) else ''
            nom_c = nombre_contrapartida if pd.notna(nombre_contrapartida) else ''

            r1 = {
                'ID Externo': external_id, 'Subsidiary': SUBSIDIARY, 'Descripción entrada de Diario': descripcion,
                'Nota': f"{concepto} {MESES_ES[mes]}-{ano}", 'Fecha': fecha_str, 'Moneda': MONEDA,
                'Account': str(cta_contable), 'Débito': deb1, 'Crédito': cred1, 'Department': dept_cont,
                'Ubicación': UBICACION, 'Memo': f"{concepto} {MESES_ES[mes]} {ano}", 'Nombre': nom_p,
                'Banco': BANCOS, 'Medio de Pago': MEDIO_PAGO, 'Franquicia': franquicia,
                'Aprobador Entrada Diario': APROBADOR, 'PL TIPO DE ENTRADA DE DIARIO': TIPO_ENTRADA,
                'Fecha Inicial Servicio': primer_dia, 'Fecha Final Servicio': fecha_str
            }
            registros.append(r1)

            r2 = r1.copy()
            r2.update({
                'Account': str(cta_contra), 'Débito': deb2, 'Crédito': cred2, 
                'Department': dept_contra, 'Nombre': nom_c
            })
            registros.append(r2)

        df_resultado = pd.DataFrame(registros)

        if df_resultado.empty:
            raise HTTPException(status_code=400, detail="El archivo fue procesado pero no generó registros (verifique parámetros).")

        # 5. Calcular Resumen (CONVERTIR NUMPY A PYTHON NATIVO)
        def clean_float(x):
            return float(str(x).replace(',', '.')) if isinstance(x, str) else float(x)

        total_debito = float(df_resultado['Débito'].apply(clean_float).sum())  # Convertir a float nativo
        total_credito = float(df_resultado['Crédito'].apply(clean_float).sum()) # Convertir a float nativo
        total_rows = int(len(df_resultado)) # Convertir a int nativo
        diferencia = float(total_debito - total_credito)
        
        # Convertir np.bool_ a bool nativo de Python
        balanceado = bool(abs(diferencia) < 0.01)

        resumen = {
            "filas_totales": total_rows,
            "total_debito": f"${total_debito:,.2f}",
            "total_credito": f"${total_credito:,.2f}",
            "diferencia": f"${diferencia:,.2f}",
            "balanceado": balanceado, # Ahora es un bool de Python
            "periodo": f"{MESES_ES[mes]} {ano}",
            # Convertir el DataFrame a dict y reemplazar NaN con None para JSON válido
            "preview_data": df_resultado.head(5).replace({np.nan: None}).to_dict(orient="records")
        }

        # 6. Guardar CSV temporalmente
        file_id = str(uuid.uuid4())
        filename = f"Liquidacion_Bancaria_Panama_{MESES_ES[mes]}_{ano}_{file_id}.csv"
        filepath = os.path.join(TEMP_DIR, filename)
        
        df_resultado.to_csv(filepath, index=False, sep=';', encoding='latin-1')

        return {
            "status": "success",
            "data": resumen,
            "download_token": filename
        }

    except Exception as e:
        print(f"Error en lógica: {e}")
        raise HTTPException(status_code=500, detail=f"Error procesando archivos: {str(e)}")