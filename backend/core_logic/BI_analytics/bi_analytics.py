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

def cargar_datos_bi(path):
    """
    Carga el archivo, valida columnas y devuelve los países disponibles.
    """
    try:
        if path.endswith('.csv'):
            df = pd.read_csv(path)
        else:
            df = pd.read_excel(path)
            
        # Normalizar columnas
        df.columns = [c.strip().lower() for c in df.columns]
        
        # Validación mínima
        required = {'dia', 'pais', 'usuario_id', 'tpv', 'total_commision'}
        missing = required - set(df.columns)
        
        if missing:
            # Intentar mapeo inteligente si fallan los nombres exactos
            if 'total_commission' in df.columns: 
                df.rename(columns={'total_commission': 'total_commision'}, inplace=True)
            elif 'comision' in df.columns:
                df.rename(columns={'comision': 'total_commision'}, inplace=True)
            
            # Re-verificar
            missing = required - set(df.columns)
            if missing:
                return {"error": f"Faltan columnas: {', '.join(missing)}"}

        # Normalizar fechas
        df['dia'] = pd.to_datetime(df['dia'], errors='coerce')
        df = df.dropna(subset=['dia']) # Eliminar fechas inválidas
        
        # Convertir numéricos
        for col in ['tpv', 'total_commision']:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

        # Obtener lista de países únicos para el filtro
        paises = sorted(df['pais'].dropna().unique().tolist())
        
        return {"status": "success", "paises": paises}
        
    except Exception as e:
        return {"status": "error", "message": str(e)}

def procesar_dashboard(path, pais_filtro="ALL"):
    """
    Procesa el archivo y devuelve los datos calculados para los gráficos.
    """
    try:
        if path.endswith('.csv'):
            df = pd.read_csv(path)
        else:
            df = pd.read_excel(path)
            
        # Normalización (repetimos limpieza rápida)
        df.columns = [c.strip().lower() for c in df.columns]
        # Parche para nombre de columna común
        if 'total_commission' in df.columns: df.rename(columns={'total_commission': 'total_commision'}, inplace=True)
        
        df['dia'] = pd.to_datetime(df['dia'], errors='coerce')
        for col in ['tpv', 'total_commision']:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

        # --- FILTRADO ---
        if pais_filtro != "ALL":
            df = df[df['pais'] == pais_filtro]

        if df.empty:
            return {"status": "empty"}

        # --- CÁLCULO DE KPIS ---
        kpis = {
            "total_tpv": df['tpv'].sum(),
            "total_comision": df['total_commision'].sum(),
            "dias_analizados": int(df['dia'].nunique()),
            "merchants_activos": int(df['usuario_id'].nunique())
        }

        # --- SERIES TEMPORALES (GRÁFICOS DE LÍNEA) ---
        # Agrupar por día
        daily = df.groupby('dia').agg({'tpv': 'sum', 'total_commision': 'sum'}).reset_index().sort_values('dia')
        
        # Formato fecha string para JSON
        fechas = pd.to_datetime(daily['dia']).dt.strftime('%Y-%m-%d').tolist()
        
        charts_data = {
            "fechas": fechas,
            "tpv_diario": daily['tpv'].tolist(),
            "comision_diaria": daily['total_commision'].tolist()
        }

        # --- TOP MERCHANTS (GRÁFICOS DE BARRA) ---
        # Top TPV
        top_tpv = df.groupby('usuario_id')['tpv'].sum().sort_values(ascending=False).head(10)
        charts_data["top_tpv_labels"] = top_tpv.index.astype(str).tolist()
        charts_data["top_tpv_values"] = top_tpv.values.tolist()

        # Top Comisión
        top_comm = df.groupby('usuario_id')['total_commision'].sum().sort_values(ascending=False).head(10)
        charts_data["top_comm_labels"] = top_comm.index.astype(str).tolist()
        charts_data["top_comm_values"] = top_comm.values.tolist()

        return {
            "status": "success",
            "kpis": kpis,
            "charts": charts_data
        }

    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"status": "error", "message": str(e)}