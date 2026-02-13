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
import re
import csv
from io import BytesIO
import os
import json
from .gestion_relaciones import RelacionesWindow
from datetime import datetime
from typing import Optional, List, TYPE_CHECKING
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
REGLAS_PATH = BASE_DIR / "reglas_movimientos.json"


if TYPE_CHECKING:
    # Solo para type-checking usamos las firmas reales del módulo externo
    from .gestion_relaciones import cargar_relaciones, es_cuenta_protegida, _parse_codigo_from_label
else:
    # En tiempo de ejecución intentamos importar; si falla, usamos implementaciones de respaldo
    try:
        from .gestion_relaciones import cargar_relaciones, es_cuenta_protegida, _parse_codigo_from_label
    except Exception:
        def cargar_relaciones(pais: str = "MX") -> List[dict]:
            return []

        def es_cuenta_protegida(cuenta_label: str, pais: str = "MX") -> bool:
            return False

        def _parse_codigo_from_label(cuenta_label: str) -> Optional[str]:
            m = re.match(r'^\s*(\d{4,5})', str(cuenta_label or ""))
            return m.group(1) if m else None


# ======================================================
# 1. FUNCIONES PARA CARGA Y DETECCIÓN DE FORMATO
# ======================================================

def detectar_formato_real(path):
    # Si llega bytes/BytesIO por algún flujo, no intentes abrirlo como path
    if not isinstance(path, (str, os.PathLike)):
        print("⚠️ detectar_formato_real recibió bytes/objeto, asumiendo CSV")
        return "csv"

    try:
        with open(path, "rb") as f:
            signature = f.read(4)
        if signature == b"PK\x03\x04":
            return "xlsx"
        return "csv"
    except Exception as e:
        print(f"Error detectando formato: {e}")
        return "csv"


def cargar_archivo_seguro(path, **kwargs):
    """
    Carga un archivo detectando el formato real.
    """
    formato_real = detectar_formato_real(path)
    print(f"Formato real detectado para {path}: {formato_real}")
    
    if formato_real == "xlsx":
        excel_kwargs = {k: v for k, v in kwargs.items() if k in ['sheet_name', 'header', 'usecols']}
        return pd.read_excel(path, **excel_kwargs)
    elif formato_real == "csv":
        # filtrar kwargs que son válidos para read_csv (evitar pasar sheet_name, etc.)
        csv_kwargs = {k: v for k, v in kwargs.items() if k in {
            'sep','encoding','decimal','engine','on_bad_lines','quoting','header','names','usecols'
        }}
        return pd.read_csv(path, **csv_kwargs)
    else:
        raise ValueError(f"No se pudo determinar el formato del archivo: {path}")


# ======================================================
# 2. FUNCIONES DE LIMPIEZA Y NORMALIZACIÓN COMÚN
# ======================================================

def normalizar_columna_cuenta(df, col_name):
    """
    Normaliza una columna de cuenta para facilitar joins.
    """
    if col_name not in df.columns:
        raise ValueError(f"La columna '{col_name}' no existe en el DataFrame")
    
    df[col_name] = df[col_name].astype(str).str.strip().str.upper()
    col_norm = f"{col_name}_norm"
    df[col_norm] = df[col_name].str.replace(r"[\s\-]", "", regex=True)
    
    return df


def normalizar_montos(df, cols):
    """
    Convierte columnas a tipo numérico, convirtiendo comas a puntos si es necesario.
    """
    for col in cols:
        if col in df.columns:
            df[col] = (
                df[col]
                .astype(str)
                .str.replace(",", ".", regex=False)
                .str.replace(" ", "", regex=False)
            )
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
        else:
            print(f"Advertencia: columna {col} no encontrada para normalizar montos.")
    return df


# ======================================================
# 3. CARGA DE ARCHIVOS BBDD Y NETSUITE
# ======================================================

def cargar_bbdd_chile(path_bbdd):
    """
    Carga y prepara el archivo de BBDD Mexico desde un CSV/Excel
    """
    print(f"Cargando BBDD Mexico desde {path_bbdd}")
    
    df = cargar_archivo_seguro(path_bbdd, delimiter=";", encoding="latin-1")
    
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    
    posibles_cuentas = ['cuenta_id', 'payer_bank_account_id', 'id_cuenta', 'cuenta']
    col_cuenta = None
    for c in posibles_cuentas:
        if c in df.columns:
            col_cuenta = c
            break
    
    if not col_cuenta:
        raise ValueError("No se encontró columna de cuenta en BBDD.")
    
    df.rename(columns={col_cuenta: 'cuenta_id'}, inplace=True)
    
    df['cuenta_id'] = df['cuenta_id'].astype(str).str.strip()
    df['cuenta_id_norm'] = df['cuenta_id'].str.replace(r"[\s\-]", "", regex=True)
    
    montos = ['payer_commission', 'pol_comision', 'total_commision']
    df = normalizar_montos(df, montos)
    
    return df


def cargar_netsuite_chile(path_ns):
    """
    Carga y prepara el archivo de NetSuite Mexico
    """
    print(f"Cargando NetSuite Mexico desde {path_ns}")
    
    df = cargar_archivo_seguro(path_ns, sheet_name=0)
    
    df.columns = [c.strip() for c in df.columns]
    
    columnas_requeridas = ['Account', 'PL Medio Pago', 'PL Cuenta Interfaz', 'Sum of Subtotal', 'Memo (Main)']
    for col in columnas_requeridas:
        if col not in df.columns:
            raise ValueError(f"Columna requerida '{col}' no encontrada en NetSuite.")
    
    df['PL_Cuenta_Interfaz'] = df['PL Cuenta Interfaz'].astype(str).str.strip()
    df['PL_Cuenta_Interfaz_norm'] = df['PL_Cuenta_Interfaz'].str.replace(r"[\s\-]", "", regex=True)
    
    df = normalizar_montos(df, ['Sum of Subtotal'])
    
    return df


def _detectar_delimitador(path, encoding="utf-8"):
    # detecta delimitador leyendo una muestra
    with open(path, "r", encoding=encoding, errors="replace", newline="") as f:
        sample = f.read(10000)
    try:
        # csv.Sniffer.sniff acepta un string con posibles delimitadores, no una lista
        return csv.Sniffer().sniff(sample, delimiters=",;\t|").delimiter
    except Exception:
        # fallback razonable: si el header tiene muchas comas, usa coma
        return "," if sample.count(",") >= sample.count(";") else ";"

def cargar_bbdd_mexico(path_bbdd):
    """
    Carga y prepara el archivo de BBDD Mexico
    (CSV o Excel)
    """
    print(f"Cargando BBDD Mexico desde {path_bbdd}")

    formato_real = detectar_formato_real(path_bbdd)

    if formato_real == "csv":
        # 1) intenta utf-8; si falla, cae a latin-1
        try:
            delim = _detectar_delimitador(path_bbdd, encoding="utf-8")
            encoding = "utf-8"
        except Exception:
            delim = _detectar_delimitador(path_bbdd, encoding="latin-1")
            encoding = "latin-1"

        print(f"ℹ️ MX: delimitador detectado = '{delim}' | encoding = {encoding}")

        # 2) lee según delimitador
        # usar typing para evitar que el analizador infiera tipos incorrectos
        read_kwargs: dict[str, object] = dict(
            sep=delim,
            encoding=encoding,
        )

        # Si viene con ; típico LATAM, suele traer coma decimal
        if delim == ";":
            df = pd.read_csv(
                path_bbdd,
                sep=delim,
                encoding=encoding,
                decimal=",",
                engine="python",
                on_bad_lines="skip",
                quoting=csv.QUOTE_NONE
            )
        else:
            df = pd.read_csv(path_bbdd, sep=delim, encoding=encoding)

    elif formato_real == "xlsx":
        df = pd.read_excel(path_bbdd)
    else:
        raise ValueError(f"Formato no soportado: {formato_real}")

    # Normalizar nombres de columnas
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    print(f"ℹ️ MX: columnas detectadas (primeras 12): {df.columns[:12].tolist()}")

    # Validar cuenta_id
    if "cuenta_id" not in df.columns:
        # esto te muestra el caso exacto cuando se volvió una sola columna gigante
        raise ValueError(
            f"No se encontró columna 'cuenta_id'. "
            f"Columnas disponibles: {df.columns.tolist()[:30]}"
        )

    # Normalizar cuenta
    df["cuenta_id"] = df["cuenta_id"].astype(str).str.strip()
    df["cuenta_id_norm"] = df["cuenta_id"].str.replace(r"[\s\-]", "", regex=True)

    # Normalizar montos
    montos = ["payer_commission", "pol_comision", "total_commision"]
    df = normalizar_montos(df, montos)

    return df


def normalizar_cuenta_id(valor):
    """
    Normaliza el identificador de cuenta / merchant para poder hacer match
    entre BBDD y NetSuite (elimina espacios, comas, guiones y el '.0' final).
    """
    if pd.isna(valor):
        return None
    
    texto = str(valor).strip()
    
    # Casos vacíos
    if texto.lower() in {"nan", "none", ""}:
        return None
    
    # Eliminar separadores
    texto = texto.replace(",", "").replace("-", "").replace(" ", "")
    
    # Corregir valores que vienen como float: '528878.0' -> '528878'
    if texto.endswith(".0"):
        texto = texto[:-2]
    
    return texto

def cargar_netsuite_mexico(path_ns):
    """
    Carga y prepara el archivo de NetSuite Mexico
    """
    print(f"Cargando NetSuite Mexico desde {path_ns}")

    # 1) Primero cargar el archivo
    df = cargar_archivo_seguro(path_ns, sheet_name=0)

    # Normalizar nombres de columnas
    df.columns = [c.strip() for c in df.columns]

    # 2) Validar si existe la columna clave
    if 'PL Cuenta Interfaz' not in df.columns:
        raise ValueError("No se encontró la columna 'PL Cuenta Interfaz' en NetSuite")

    # 3) Normalizar PL Cuenta Interfaz
    df['PL_Cuenta_Interfaz'] = (
        df['PL Cuenta Interfaz']
        .astype(str)
        .str.strip()
        .str.replace(r"[\s\-]", "", regex=True)
    )

    # 4) Normalizar Account también por si se usa luego
    if 'Account' in df.columns:
        df['Account_norm'] = (
            df['Account']
            .astype(str)
            .str.strip()
            .str.replace(r"[\s\-]", "", regex=True)
        )

    # 5) Asegurar columnas requeridas
    columnas_requeridas = [
        'Account', 'PL Medio Pago', 'PL Cuenta Interfaz',
        'Sum of Subtotal', 'Memo (Main)'
    ]

    for col in columnas_requeridas:
        if col not in df.columns:
            print(f"⚠ Advertencia: Falta la columna {col} en NetSuite")

    return df


# ======================================================
# 4. CLASIFICACIÓN DE CUENTAS CONTABLES
# ======================================================

def clasificar_cuentas_contables_cl(df_bbdd):
    """
    Clasifica movimientos en cuentas contables NetSuite para Mexico.
    """
    df_clasificado = df_bbdd.copy()
    
    df_clasificado['cuenta_contable_bbdd'] = ''
    
    cuentas = [
        '11205_Mandato_Marcas',
        '11108_Pendientes_Conciliar',
        '42001_Comision_Transaccion',
        '44007_Otros_Ingresos'
    ]
    
    for c in cuentas:
        df_clasificado[c] = 0.0
    
    registros_42001_aplicados = 0
    
    for idx, row in df_clasificado.iterrows():
        tipo_mov = str(row.get('tipos_de_movimiento', '')).strip()
        tipo_tx = str(row.get('tipo_de_transaccion', '')).strip()
        modelo = str(row.get('modelo_de_negocio', '')).strip()
        
        if tipo_mov in ['Mandato de Marcas', 'Mandato de Marcas 2']:
            df_clasificado.at[idx, '11205_Mandato_Marcas'] = row.get('total_commision', 0)
        
        if tipo_mov in ['Pendiente por conciliar', 'Otros pendientes']:
            df_clasificado.at[idx, '11108_Pendientes_Conciliar'] = row.get('total_commision', 0)
        
        if tipo_mov in ['Mandato de Marcas', 'Cobro por Reintentos']:
            df_clasificado.at[idx, '44007_Otros_Ingresos'] = row.get('total_commision', 0)

        if tipo_mov in ['Mandato de Marcas', 'Cobro por Reintentos']:
            df_clasificado.at[idx, '44007_Otros_Ingresos'] = row.get('total_commision', 0)        


    
    print(f"✅ Mexico: Clasificación completada.")
    return df_clasificado


def _normalizar_montos(df, cols):
    """Normaliza montos a float"""
    for c in cols:
        if c in df.columns:
            df[c] = pd.to_numeric(
                df[c].astype(str).str.replace(",", ".").str.replace(" ", ""),
                errors='coerce'
            ).fillna(0.0)
        else:
            df[c] = 0.0
    return df


def clasificar_cuentas_contables_mx(df_bbdd):
    """
    Clasifica movimientos en cuentas contables para Mexico.
    Integra reglas duras + gestión de relaciones (prioritaria).
    """
    df = df_bbdd.copy()

    # =========================================================
    # 1️⃣ Normalización de texto
    # =========================================================
    for col in [
        'tipos_de_movimiento',
        'medio_de_pago',
        'metodo_de_pago',
        'tipo_de_transaccion',
        'modelo'
    ]:
        if col not in df.columns:
            df[col] = ''
        else:
            df[col] = df[col].astype(str).str.strip()

    # =========================================================
    # 2️⃣ Normalización de montos
    # =========================================================
    componentes = [
        'total_commision', 'pol_comision', 'comision_ach',
        'merchant_interest', 'payer_interest', 'payer_commission',
        'fee_for_promotion_months_without_interest',
        'months_without_interest_commision'
    ]
    df = _normalizar_montos(df, componentes)

    # =========================================================
    # 3️⃣ Crear columnas base
    # =========================================================
    columnas_base = {
        '42001_Comision_Transaccion',
        '42002_Comision_Financiacion',
        '42003_Comision_Transferencias',
        '42040_Comision_transferencias_FX',
        '43008_Costo_Administrativo',
    }
    for col in columnas_base:
        if col not in df.columns:
            df[col] = 0.0

    # =========================================================
    # 4️⃣ Gestión de relaciones (PRIORITARIA)
    # =========================================================
    from .gestion_relaciones import cargar_relaciones, _parse_codigo_from_label
    relaciones = cargar_relaciones(pais="MX")

    for r in relaciones:
        codigo = _parse_codigo_from_label(r["cuenta_label"])
        if codigo:
            col = f"{codigo}_Relacion"
            if col not in df.columns:
                df[col] = 0.0

    mask_relaciones_global = pd.Series(False, index=df.index)

    for r in relaciones:
        servicio = r["servicio"].strip().upper()
        codigo = _parse_codigo_from_label(r["cuenta_label"])
        if not codigo:
            continue

        col = f"{codigo}_Relacion"

        mask = (
            df['medio_de_pago'].str.upper().eq(servicio) |
            df['metodo_de_pago'].str.upper().eq(servicio)
        )

        df.loc[mask, col] += df.loc[mask, 'total_commision']
        mask_relaciones_global |= mask

    # 🚫 EXCLUSIÓN TOTAL para relaciones
    columnas_excluir = [
        '42001_Comision_Transaccion',
        '42002_Comision_Financiacion',
        '42003_Comision_Transferencias',
        '42040_Comision_transferencias_FX',
        '43008_Costo_Administrativo',
    ]
    for col in columnas_excluir:
        df.loc[mask_relaciones_global, col] = 0.0

    # =========================================================
    # 5️⃣ 42039 – Gross Settlement (EXCLUYENTE)
    # =========================================================
    if '42039_Agregador_Ingresos_Gross_Settlement' not in df.columns:
        df['42039_Agregador_Ingresos_Gross_Settlement'] = 0.0

    mask_42039 = (
        df['tipo_de_transaccion'].str.upper() == 'GROSS SETTLEMENT'
    )

    df.loc[mask_42039, '42039_Agregador_Ingresos_Gross_Settlement'] = (
        df.loc[mask_42039, 'total_commision']
    )

    for col in columnas_excluir:
        df.loc[mask_42039, col] = 0.0

    # =========================================================
    # 6️⃣ Reglas duras (excluyen relaciones y 42039)
    # =========================================================
    tmov_up = df['tipos_de_movimiento'].str.upper()
    mp_up = df['medio_de_pago'].str.upper()
    mdp_up = df['metodo_de_pago'].str.upper()
    ttrans_up = df['tipo_de_transaccion'].str.upper()
    ttrans_low = df['tipo_de_transaccion'].str.lower()

    mask_excluir = mask_relaciones_global | mask_42039

    # 42003
    mask_42003 = (
        (
            tmov_up.eq('ACH') |
            mp_up.eq('COMACH') |
            mdp_up.eq('COMACH') |
            ttrans_low.eq('payout')
        ) & (~mask_excluir)
    )
    df.loc[mask_42003, '42003_Comision_Transferencias'] = df.loc[mask_42003, 'comision_ach']

    # 43008
    mask_43008 = (
        (
            tmov_up.str.contains('COSTO ADMINISTRATIVO', na=False) |
            mp_up.str.contains('COSTO ADMINISTRATIVO', na=False) |
            mdp_up.str.contains('COSTO ADMINISTRATIVO', na=False)
        ) & (~mask_excluir)
    )
    df.loc[mask_43008, '43008_Costo_Administrativo'] = df.loc[mask_43008, 'total_commision']

    # 42040
    mask_42040 = (
        (ttrans_up.eq('DISCRETIONARYS')) &
        (
            tmov_up.str.contains('REVENUE_FX', na=False) |
            mp_up.str.contains('REVENUE_FX', na=False) |
            mdp_up.str.contains('REVENUE_FX', na=False)
        ) & (~mask_excluir)
    )
    df.loc[mask_42040, '42040_Comision_transferencias_FX'] = df.loc[mask_42040, 'total_commision']

    # 42001
    movimientos_42001 = ['AUTHORIZATION_AND_CAPTURE', 'REFUND', 'PARTIAL_REFUND', 'CHARGEBACK', 'CAPTURE']
    mask_42001 = tmov_up.isin(movimientos_42001) & (~mask_excluir)

    df.loc[mask_42001, '42001_Comision_Transaccion'] = (
        df.loc[mask_42001, 'pol_comision'] +
        df.loc[mask_42001, 'payer_commission']
    )

    # 42002
    df.loc[mask_42001, '42002_Comision_Financiacion'] = (
        df.loc[mask_42001, 'merchant_interest'] +
        df.loc[mask_42001, 'payer_interest'] +
        df.loc[mask_42001, 'fee_for_promotion_months_without_interest'] +
        df.loc[mask_42001, 'months_without_interest_commision']
    )

    return df.fillna(0.0)


# ======================================================
# 5. VALIDACIÓN Y CARGA DE REGLAS JSON
# ======================================================

def validar_reglas_json():
    """Valida que las reglas JSON están bien estructuradas"""
    try:
        print("\n=== VALIDACIÓN DE REGLAS JSON MEXICO ===")
        
        if not REGLAS_PATH.exists():
            print("❌ Archivo reglas_movimientos.json no encontrado")
            return False
        
        with open(REGLAS_PATH, "r", encoding="utf-8") as f:
            reglas = json.load(f)
        
        if not isinstance(reglas, list):
            print("❌ El JSON debe ser una lista")
            return False
        
        campos_requeridos = ["tipo de transaccion", "tipos de movimiento", "Tener en cuenta"]
        reglas_si = 0
        reglas_no = 0
        
        for i, regla in enumerate(reglas, 1):
            if not isinstance(regla, dict):
                print(f"❌ La regla {i} no es un objeto JSON")
                return False
            
            for campo in campos_requeridos:
                if campo not in regla:
                    print(f"❌ La regla {i} no tiene el campo requerido: {campo}")
                    return False
            
            tener_en_cuenta = regla["Tener en cuenta"].strip().lower()
            if tener_en_cuenta == "si":
                reglas_si += 1
            elif tener_en_cuenta == "no":
                reglas_no += 1
            else:
                print(f"❌ La regla {i} tiene un valor inválido en 'Tener en cuenta': {tener_en_cuenta}")
                return False
        
        print(f"✅ JSON válido: {len(reglas)} reglas totales")
        print(f"✅ Reglas a aplicar (Si): {reglas_si}")
        print(f"✅ Reglas a excluir (No): {reglas_no}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error validando reglas: {e}")
        return False


def cargar_reglas_movimientos(path: str | Path | None = None):
    """Carga las combinaciones válidas desde reglas_movimientos.json (ruta estable)."""
    reglas_validas_local = set()

    p = Path(path) if path else REGLAS_PATH

    if not p.exists():
        print(f"⚠️ Archivo '{p}' no encontrado.")
        return reglas_validas_local

    with p.open("r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, list):
        print("⚠️ reglas_movimientos.json debe ser una lista de objetos.")
        return reglas_validas_local

    for regla in data:
        try:
            tener_en_cuenta = str(regla.get("Tener en cuenta", "")).strip().lower()
            if tener_en_cuenta != "si":
                continue

            tipo_tx = str(regla.get("tipo de transaccion", "")).strip()
            tipo_mov = str(regla.get("tipos de movimiento", "")).strip()

            if tipo_tx and tipo_mov:
                reglas_validas_local.add((tipo_mov, tipo_tx))
        except Exception:
            continue

    print(f"✅ Cargadas {len(reglas_validas_local)} reglas válidas desde '{p}'")
    return reglas_validas_local


try:
    reglas_validas = cargar_reglas_movimientos()
except Exception as e:
    print(f"⚠️ Error cargando reglas_movimientos.json: {e}")
    reglas_validas = set()


def diagnosticar_carga_reglas():
    """Diagnóstico rápido de carga de reglas"""
    print("\n=== DIAGNÓSTICO DE CARGA DE REGLAS ===")
    validar_reglas_json()
    global reglas_validas
    if not reglas_validas:
        reglas_validas = cargar_reglas_movimientos()
    print(f"Reglas válidas actualmente en memoria: {len(reglas_validas)}")


# ======================================================
# 6. MAPEO DE MEDIOS DE PAGO
# ======================================================

def cargar_mapeo_medios_pago(path="medios_pago.json"):
    """Carga el archivo medios_pago.json"""
    if not os.path.exists(path):
        print(f"⚠️ Archivo {path} no encontrado. Se usará un mapeo básico.")
        return crear_mapeo_por_defecto()
    
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    return data


def crear_mapeo_por_defecto():
    """Crea mapeo por defecto si no existe el JSON"""
    return {
        "version": "1.0",
        "ultima_actualizacion": "2024-01-15",
        "mapeos_estaticos": {
            "MASTERCARD": ["MASTER CARD", "MC"],
            "VISA": ["VISA"],
            "AMEX": ["AMEX", "AMERICAN EXPRESS"],
            "MANDATO DE MARCAS": ["MANDATO MARCAS", "MANDATE"],
            "COBRO POR REINTENTOS": ["Cobro por Reintentos", "Reintentos"],
            "REVENUE_FX": ["REVENUE-FX", "REVENUE FX"],
            "- NONE -": ["NONE", "SIN MEDIO"]
        },
        
        "config_fuzzy": {
            "umbral_minimo": 80,
            "usar_fuzzy": True,
            "scorer": "token_sort_ratio"
        }
    }


def encontrar_coincidencias_fuzzy(medios_bbdd, medios_ns, umbral=80):
    """
    Encuentra coincidencias fuzzy entre medios de pago.
    Maneja correctamente casos donde las columnas sean None,
    listas vacías o valores NaN.
    """

    try:
        from thefuzz import process, fuzz
    except ImportError:
        raise ImportError(
            "El paquete 'thefuzz' no está instalado. "
            "Instálalo con: pip install \"thefuzz[speedup]\""
        )

    print("🔍 Aplicando Fuzzy Matching...")

    # ---------------------------------------------------------
    # NORMALIZACIÓN SEGURA DE medios_bbdd
    # ---------------------------------------------------------
    if medios_bbdd is None:
        medios_bbdd = []
    else:
        # Si viene como Serie → convertir a lista
        if hasattr(medios_bbdd, "dropna"):
            medios_bbdd = (
                medios_bbdd.dropna()
                .astype(str)
                .str.strip()
                .tolist()
            )
        else:  
            # Si ya es lista → normalizar
            medios_bbdd = [str(x).strip() for x in medios_bbdd if x]

    # ---------------------------------------------------------
    # NORMALIZACIÓN SEGURA DE medios_ns
    # ---------------------------------------------------------
    if medios_ns is None:
        medios_ns = []
    else:
        if hasattr(medios_ns, "dropna"):
            medios_ns = (
                medios_ns.dropna()
                .astype(str)
                .str.strip()
                .tolist()
            )
        else:
            medios_ns = [str(x).strip() for x in medios_ns if x]

    # ---------------------------------------------------------
    # SI ALGUNA LISTA ESTÁ VACÍA → NO HAY MATCHING POSIBLE
    # ---------------------------------------------------------
    if len(medios_ns) == 0:
        print("⚠️ No se encontraron medios en NetSuite para comparar.")
        return {}

    if len(medios_bbdd) == 0:
        print("⚠️ No se encontraron medios en BBDD para comparar.")
        return {}

    # Set para rastrear no encontrados
    medios_ns_restantes = set(medios_ns)
    mapeo = {}

    # ---------------------------------------------------------
    # APLICAR FUZZY MATCHING
    # ---------------------------------------------------------
    for medio_ns in medios_ns:
        if not medio_ns:
            continue

        res = process.extractOne(
            medio_ns,
            medios_bbdd,
            scorer=fuzz.token_sort_ratio
        )

        if not res:
            print(f"   ⚠️ Sin resultados para '{medio_ns}'")
            continue

        # extractOne puede devolver (match, score) o (match, score, index)
        mejor_coincidencia = res[0]
        score = res[1] if len(res) > 1 else 0

        if score >= umbral and mejor_coincidencia:
            mapeo[medio_ns] = mejor_coincidencia
            medios_ns_restantes.discard(medio_ns)
            print(f"   ✅ '{medio_ns}' → '{mejor_coincidencia}' (score: {score})")
        else:
            print(f"   ⚠️ Sin match fuerte para '{medio_ns}' (score: {score})")

    # ---------------------------------------------------------
    # RESUMEN
    # ---------------------------------------------------------
    total = len(medios_ns)
    exitosos = len(mapeo)

    print("\n📊 Resultados Fuzzy:")
    print(f"   - Coincidencias encontradas: {exitosos}/{total}")
    if total > 0:
        print(f"   - Efectividad: {(exitosos / total * 100):.1f}%")

    if medios_ns_restantes:
        print(f"   - Medios sin coincidencia: {list(medios_ns_restantes)}")

    return mapeo


def conciliar_medios_pago_con_fuzzy(df_bbdd, df_ns, pais="CL"):
    """
    Concilia medios de pago usando mapeo estático + fuzzy matching
    """
    print("=" * 60)
    print(f"CONCILIACIÓN DE MEDIOS DE PAGO - {pais}")
    print("=" * 60)

    config = cargar_mapeo_medios_pago()
    mapeos_estaticos = config.get("mapeos_estaticos", {})
    config_fuzzy = config.get("config_fuzzy", {})

    umbral_fuzzy = config_fuzzy.get("umbral_minimo", 80)
    usar_fuzzy = config_fuzzy.get("usar_fuzzy", True)

    def norm_account(x):
        if pd.isna(x):
            return None
        s = str(x).strip()
        if s.lower() in {"nan", "none", ""}:
            return None
        s = s.replace(",", "").replace("-", "").replace(" ", "")
        if s.endswith(".0"):
            s = s[:-2]
        if s.replace(".", "", 1).isdigit():
            try:
                f = float(s)
                if f.is_integer():
                    s = str(int(f))
            except:
                pass
        return s

    # Detectar columna de medio de pago en BBDD
    col_medio_bbdd = None
    for c in ['medio_de_pago', 'metodo_de_pago', 'payment_method', 'payment_method_type']:
        if c in df_bbdd.columns:
            col_medio_bbdd = c
            break
    if not col_medio_bbdd:
        raise ValueError("No se encontró columna de medio de pago en BBDD.")
    
    print(f"ℹ️ Usando '{col_medio_bbdd}' como columna de medio de pago en BBDD")

    df_bbdd = df_bbdd.copy()
    df_ns = df_ns.copy()
    df_ns = filtrar_cuentas_excluidas_netsuite(
    df_ns,
    pais=pais)
    
    # Validar cuenta_id en BBDD
    if 'cuenta_id' not in df_bbdd.columns:
        alternativas = ['merchant_id', 'id_merchant', 'cuenta', 'account_id', 'payer_bank_account_id']
        for alt in alternativas:
            if alt in df_bbdd.columns:
                df_bbdd['cuenta_id'] = df_bbdd[alt]
                print(f"ℹ️ Usando '{alt}' como cuenta_id en BBDD")
                break
    
    if 'cuenta_id' not in df_bbdd.columns:
        raise ValueError("❌ No se encontró cuenta_id en BBDD ni alternativas")
    
    df_bbdd['cuenta_id_norm'] = df_bbdd['cuenta_id'].map(norm_account)
    
    # Validar total_commision
    if 'total_commision' not in df_bbdd.columns:
        alternativas = ['comision', 'commission', 'valor', 'amount', 'monto']
        for alt in alternativas:
            if alt in df_bbdd.columns:
                df_bbdd['total_commision'] = df_bbdd[alt]
                print(f"ℹ️ Usando '{alt}' como total_commision en BBDD")
                break
    
    if 'total_commision' not in df_bbdd.columns:
        raise ValueError("❌ No se encontró total_commision en BBDD ni alternativas")
    
    df_bbdd['total_commision'] = pd.to_numeric(df_bbdd['total_commision'], errors='coerce').fillna(0)
    
    # Normalizar NetSuite
    columnas_requeridas = {
        'PL Cuenta Interfaz': ['PL Cuenta Interfaz', 'Cuenta Interfaz', 'Account ID', 'Merchant ID', 'cuenta_id'],
        'PL Medio Pago': ['PL Medio Pago', 'Medio Pago', 'Payment Method', 'Metodo Pago'],
        'Sum of Subtotal': ['Sum of Subtotal', 'Sum of Total', 'Subtotal', 'Total', 'Amount', 'Monto', 'Valor', 'Valor Neto'],
        'Document Number': ['Document Number', 'Número Documento', 'Documento', 'Numero Documento'],
        'Memo (Main)': ['Memo (Main)', 'Memo', 'Description', 'Descripción'],
    }
    
    for target, alternativas in columnas_requeridas.items():
        if target not in df_ns.columns:
            for alt in alternativas:
                if alt in df_ns.columns:
                    df_ns[target] = df_ns[alt]
                    print(f"ℹ️ Usando '{alt}' como '{target}' en NetSuite")
                    break
        if target not in df_ns.columns:
            if target in ['Document Number', 'Memo (Main)']:
                df_ns[target] = ''
                print(f"ℹ️ Creando columna vacía para '{target}'")
            else:
                raise ValueError(f"❌ Falta columna '{target}' en NetSuite")
    
    # Filtrar "Overall Total"
    if 'Date' in df_ns.columns:
        df_ns = df_ns[df_ns['Date'].astype(str).str.strip().str.upper() != "OVERALL TOTAL"]
    
    # Extracción de medios desde Memo (Main)
    print("🔍 Extrayendo medios de pago desde 'Memo (Main)'...")
    
    def extract_medio_from_memo(row):
            # Normalizar campos
        pl_medio_raw = row.get('PL Medio Pago')
        pl_medio = str(pl_medio_raw).strip().upper() if pl_medio_raw is not None else ""

        account = str(row.get('Account', '')).strip()
        memo = str(row.get('Memo (Main)', '')).strip().upper()

        # --------------------------------------------
        # 🔴 REGLA ESPECIAL MX – COBRO POR REINTENTOS
        # --------------------------------------------
        if (
            account.startswith("44007")
            and pl_medio in {"", "NAN", "NONE", "N/A", "SIN MEDIO", "- NONE -", "-NONE-"}
            and "COBRO POR REINTENTOS" in memo
        ):
            return "COBRO POR REINTENTOS"

        # --------------------------------------------
        # Si PL Medio Pago ya viene válido → respetar
        # --------------------------------------------
        if pl_medio and pl_medio not in {"NAN", "NONE", "N/A", "SIN MEDIO", "- NONE -", "-NONE-"}:
            return pl_medio

        # --------------------------------------------
        # Inferencias estándar desde Memo
        # --------------------------------------------
        if "MANDATO DE MARCAS" in memo:
            return "MANDATO DE MARCAS"
        
        if "COBRO POR REINTENTOS" in memo:
            return "COBRO POR REINTENTOS"

        if "COSTO ADMINISTRATIVO" in memo:
            return "COSTO ADMINISTRATIVO"

        if "INGRESOS FX" in memo or "REVENUE FX" in memo or "REVENUE_FX" in memo:
            return "REVENUE_FX"

        return pl_medio
    
    df_ns['PL_Medio_Pago_Extraido'] = df_ns.apply(extract_medio_from_memo, axis=1)
    df_ns['PL Medio Pago'] = df_ns['PL_Medio_Pago_Extraido']
    
    df_ns['PL_Cuenta_Interfaz_norm'] = df_ns['PL Cuenta Interfaz'].map(norm_account)
    df_ns['Valor_NetSuite'] = pd.to_numeric(df_ns['Sum of Subtotal'], errors='coerce').fillna(0)
    df_ns['Document Number'] = df_ns['Document Number'].fillna('').astype(str)
    
    # Normalizar medios
    def norm_medio(x):
        if pd.isna(x):
            return ""
        s = str(x).strip().upper()
        s = " ".join(s.split())

        for destino, variantes in mapeos_estaticos.items():
            if s in variantes or s == destino:
                return destino

        return s

    df_bbdd['medio_norm'] = df_bbdd[col_medio_bbdd].map(norm_medio)
    df_ns['PL_Medio_Pago_Norm'] = df_ns['PL Medio Pago'].map(norm_medio)
    
    # Fuzzy matching
    if usar_fuzzy:
        medios_bbdd_no_mapeados = df_bbdd[
            df_bbdd['medio_norm'] == df_bbdd[col_medio_bbdd].str.upper()
        ]['medio_norm'].unique()

        medios_ns_no_mapeados = df_ns[
            df_ns['PL_Medio_Pago_Norm'] == df_ns['PL Medio Pago'].str.upper()
        ]['PL_Medio_Pago_Norm'].unique()

        print(f"\n🔍 Fuzzy Matching:")
        print(f"   - Medios no mapeados BBDD: {len(medios_bbdd_no_mapeados)}")
        print(f"   - Medios no mapeados NS: {len(medios_ns_no_mapeados)}")

        mapeo_fuzzy = encontrar_coincidencias_fuzzy(
            medios_bbdd_no_mapeados,
            medios_ns_no_mapeados,
            umbral_fuzzy
        )

        if mapeo_fuzzy:
            df_ns['PL_Medio_Pago_Final'] = df_ns['PL_Medio_Pago_Norm'].map(
                lambda x: mapeo_fuzzy.get(x, x)
            )
        else:
            df_ns['PL_Medio_Pago_Final'] = df_ns['PL_Medio_Pago_Norm']
    else:
        df_ns['PL_Medio_Pago_Final'] = df_ns['PL_Medio_Pago_Norm']

    # Agrupar datos
    print(f"\n📊 Agrupando datos...")
    
    bbdd_agrupado = (
        df_bbdd
        .groupby(['cuenta_id_norm', 'medio_norm'], dropna=False)
        .agg(Valor_BBDD=('total_commision', 'sum'))
        .reset_index()
        .rename(columns={'cuenta_id_norm': 'cuenta_id', 'medio_norm': 'Medio_Pago_BBDD'})
    )
    
    print(f"   - BBDD agrupado: {len(bbdd_agrupado)} registros")

    ns_agrupado = (
        df_ns
        .groupby(['PL_Cuenta_Interfaz_norm', 'PL_Medio_Pago_Final'], dropna=False)
        .agg(
            Valor_NetSuite=('Valor_NetSuite', 'sum'),
            Document_Number=('Document Number', lambda x: '|'.join([s for s in x if str(s).strip()]))
        )
        .reset_index()
        .rename(columns={
            'PL_Cuenta_Interfaz_norm': 'PL_Cuenta_Interfaz',
            'PL_Medio_Pago_Final': 'PL_Medio_Pago',
            'Document_Number': 'Document Number'
        })
    )
    
    print(f"   - NetSuite agrupado: {len(ns_agrupado)} registros")

    # Merge
    print(f"\n🔗 Realizando merge...")
    
    conciliacion = pd.merge(
        bbdd_agrupado, ns_agrupado,
        left_on=['cuenta_id', 'Medio_Pago_BBDD'],
        right_on=['PL_Cuenta_Interfaz', 'PL_Medio_Pago'],
        how='outer', indicator=True
    )
    
    matches = conciliacion['_merge'].value_counts()
    print(f"   - ✅ Matches exitosos (both): {matches.get('both', 0)}")
    print(f"   - ⚠️ Solo en BBDD (left_only): {matches.get('left_only', 0)}")
    print(f"   - ⚠️ Solo en NetSuite (right_only): {matches.get('right_only', 0)}")

    # Calcular diferencias
    conciliacion['Valor_BBDD'] = pd.to_numeric(conciliacion['Valor_BBDD'], errors='coerce').fillna(0)
    conciliacion['Valor_NetSuite'] = pd.to_numeric(conciliacion['Valor_NetSuite'], errors='coerce').fillna(0)
    conciliacion['Diferencia'] = conciliacion['Valor_NetSuite'] - conciliacion['Valor_BBDD']
    
    conciliacion['Diferencia'] = conciliacion['Diferencia'].apply(
        lambda x: 0.0 if -0.6 <= x <= 0.6 else x
    ).round(2)
    
    # Ordenar
    conciliacion = conciliacion.sort_values(
        by=['cuenta_id', 'PL_Cuenta_Interfaz', 'Medio_Pago_BBDD', 'PL_Medio_Pago'],
        na_position='last'
    )
    
    columnas_finales = [
        'cuenta_id', 'PL_Cuenta_Interfaz', 'Medio_Pago_BBDD', 'PL_Medio_Pago',
        'Document Number', 'Valor_BBDD', 'Valor_NetSuite', 'Diferencia'
    ]
    conciliacion = conciliacion[[c for c in columnas_finales if c in conciliacion.columns]]
    
    if '_merge' in conciliacion.columns:
        conciliacion = conciliacion.drop(columns=['_merge'])
    
    # Resumen
    print(f"\n💰 Resumen de valores:")
    total_bbdd = conciliacion['Valor_BBDD'].sum()
    total_ns = conciliacion['Valor_NetSuite'].sum()
    total_dif = conciliacion['Diferencia'].sum()
    
    print(f"   - Total BBDD: ${total_bbdd:,.2f}")
    print(f"   - Total NetSuite: ${total_ns:,.2f}")
    print(f"   - Diferencia Total: ${total_dif:,.2f}")
    
    con_dif = len(conciliacion[conciliacion['Diferencia'] != 0])
    sin_dif = len(conciliacion[conciliacion['Diferencia'] == 0])
    
    print(f"\n📈 Diferencias:")
    print(f"   - Con diferencias: {con_dif}")
    print(f"   - Sin diferencias: {sin_dif}")
    
    if len(conciliacion) > 0:
        precision = (sin_dif / len(conciliacion)) * 100
        print(f"   - Precisión: {precision:.1f}%")
    
    print(f"\n✅ {pais}: Conciliación de medios de pago completada: {len(conciliacion)} registros")
    print("=" * 60 + "\n")
    
    return conciliacion


# ======================================================
# 7. CONCILIACIÓN CUENTAS Y CONCEPTOS
# ======================================================

def conciliar_medios_pago_mx(df_bbdd_clasificado, df_ns_procesado):
    return conciliar_medios_pago_con_fuzzy(df_bbdd_clasificado, df_ns_procesado, pais="MX")




def conciliacion_concepto_mx(df_bbdd_clasificado, df_ns_procesado):
    """
    Conciliación por concepto para Mexico
    Match: cuenta_id (BBDD) vs PL Comercio Interfaz (NetSuite)
    Excluye cuentas TSP
    """

    print("=== MX: Conciliación por concepto ===")

    df_bbdd = df_bbdd_clasificado.copy()
    df_ns = df_ns_procesado.copy()

    # ---------------------------------------------------------
    # 🚫 Excluir cuentas TSP desde NetSuite (MX)
    # ---------------------------------------------------------
    df_ns = filtrar_cuentas_excluidas_netsuite(
        df_ns,
        pais="MX"
    )

    # ---------------------------------------------------------
    # Normalización de IDs
    # ---------------------------------------------------------
    df_bbdd["cuenta_id_norm"] = df_bbdd["cuenta_id"].apply(normalizar_cuenta_id)
    df_ns["cuenta_id_ns_norm"] = df_ns["PL Cuenta Interfaz"].apply(normalizar_cuenta_id)

    # ---------------------------------------------------------
    # Columnas wide de cuentas contables (BBDD)
    # ---------------------------------------------------------
    columnas_cuentas = [
        "42001_Comision_Transaccion",
        "42002_Comision_Financiacion",
        "42003_Comision_Transferencias",
        "42040_Comision_transferencias_FX",
        "43008_Costo_Administrativo",
    ]

    resultados = []

    for col in columnas_cuentas:
        codigo_cta = col.split("_")[0]      # Ej: "42001"
        descripcion = col.replace("_", " ")

        # -----------------------------
        # BBDD
        # -----------------------------
        df_bbdd_fil = df_bbdd[df_bbdd[col] != 0]

        if df_bbdd_fil.empty:
            continue

        bbdd_agg = (
            df_bbdd_fil
            .groupby(["usuario_id", "cuenta_id_norm"], dropna=False)[col]
            .sum()
            .reset_index()
            .rename(columns={
                col: "Valor_BBDD",
                "cuenta_id_norm": "cuenta_id"
            })
        )

        bbdd_agg["Cuenta Contable"] = codigo_cta

        # -----------------------------
        # NetSuite
        # -----------------------------
        patron = rf"^{codigo_cta}\b"
        df_ns_fil = df_ns[
            df_ns["Account"].astype(str).str.contains(patron, case=False, regex=True)
        ]

        if df_ns_fil.empty:
            ns_agg = pd.DataFrame(
                columns=[
                    "PL Comercio Interfaz",
                    "PL_Cuenta_Interfaz",
                    "Company Name",
                    "Memo (Main)",
                    "Valor_NetSuite"
                ]
            )
        else:
            ns_agg = (
                df_ns_fil
                .groupby(
                    [
                        "PL Comercio Interfaz",
                        "cuenta_id_ns_norm",
                        "Company Name",
                        "Memo (Main)"
                    ],
                    dropna=False
                )["Sum of Subtotal"]
                .sum()
                .reset_index()
                .rename(columns={
                    "cuenta_id_ns_norm": "PL_Cuenta_Interfaz",
                    "Sum of Subtotal": "Valor_NetSuite"
                })
            )

        # -----------------------------
        # Merge (Cuenta ID vs PL Comercio Interfaz)
        # -----------------------------
        df_merge = pd.merge(
            bbdd_agg,
            ns_agg,
            left_on="cuenta_id",
            right_on="PL_Cuenta_Interfaz",
            how="left"
        )

        # -----------------------------
        # Post-procesamiento
        # -----------------------------
        df_merge["Valor_NetSuite"] = df_merge["Valor_NetSuite"].fillna(0)
        df_merge["Diferencia"] = df_merge["Valor_BBDD"] - df_merge["Valor_NetSuite"]

        if "PL Comercio Interfaz" not in df_merge.columns:
            df_merge["PL Comercio Interfaz"] = ""

        if "Company Name" not in df_merge.columns:
            df_merge["Company Name"] = ""

        if "Memo (Main)" not in df_merge.columns:
            df_merge["Memo (Main)"] = ""

        resultados.append(df_merge)

    if not resultados:
        return pd.DataFrame()

    df_final = pd.concat(resultados, ignore_index=True)

    # ---------------------------------------------------------
    # Orden final de columnas (como solicitaste)
    # ---------------------------------------------------------
    columnas_finales = [
        "usuario_id",
        "PL Comercio Interfaz",
        "cuenta_id",
        "PL_Cuenta_Interfaz",
        "Company Name",
        "Memo (Main)",
        "Valor_BBDD",
        "Valor_NetSuite",
        "Diferencia",
    ]

    df_final = df_final[columnas_finales]

    print(f"MX: Conciliación por concepto completada ({len(df_final)} registros).")
    return df_final

CUENTAS_EXCLUIDAS_POR_PAIS = {
    "MX": {"41001", "43001", "43002", "44002"},
    "CL": set(),
    "PE": set()
}
# ======================================================
# 8. CONCILIACIÓN DE CUENTAS CONTABLES MEXICO
# ======================================================

def extraer_cuenta_num(texto):
    """
    Extrae los primeros 4–5 dígitos que representan la cuenta contable.
    Ejemplos:
      "43008 Maf : Cobro Administrativo" -> "43008"
      "42001 Agregador..." -> "42001"
    """
    m = re.match(r"^\s*(\d{4,5})", str(texto))
    return m.group(1) if m else None

def filtrar_cuentas_excluidas_netsuite(
    df_ns: pd.DataFrame,
    pais: str
) -> pd.DataFrame:
    """
    Excluye cuentas contables de NetSuite según país.
    Se usa SOLO en conciliación de cuentas contables.
    """
    cuentas_excluidas = CUENTAS_EXCLUIDAS_POR_PAIS.get(pais, set())

    if not cuentas_excluidas:
        print(f"ℹ️ {pais}: No hay cuentas excluidas configuradas")
        return df_ns

    if "Account" not in df_ns.columns:
        print(f"⚠️ {pais}: NetSuite no tiene columna 'Account', no se puede filtrar")
        return df_ns

    df_filtrado = df_ns.copy()
    df_filtrado["codigo_cuenta"] = df_filtrado["Account"].apply(extraer_cuenta_num)

    filas_antes = len(df_filtrado)
    df_filtrado = df_filtrado[
        ~df_filtrado["codigo_cuenta"].isin(cuentas_excluidas)
    ]
    filas_despues = len(df_filtrado)

    print(
        f"🚫 {pais}: Excluidas cuentas {cuentas_excluidas} "
        f"({filas_antes - filas_despues} filas eliminadas de NetSuite)"
    )

    return df_filtrado.drop(columns=["codigo_cuenta"], errors="ignore")

def conciliar_cuentas_contables_mx(df_bbdd_clasificado, df_ns_procesado):
    """
    Concilia cuentas contables para Mexico.
    - Usa columnas wide de BBDD (42001_, 42002_, 42003_, 42040_, 43008_)
    - Usa NetSuite filtrando por Account (42001, 42002, 42003, 42040, 43008)
    - Match principal por cuenta_id_norm <-> cuenta_id_ns_norm
    - Aplica tolerancia contable: diferencias entre -9 y +9 se fuerzan a 0
    """
    print("\n=== MX: Iniciando conciliación de cuentas contables ===")

    if df_bbdd_clasificado is None or df_bbdd_clasificado.empty:
        print("❌ MX: BBDD clasificado vacío")
        return pd.DataFrame()

    if df_ns_procesado is None or df_ns_procesado.empty:
        print("❌ MX: NetSuite procesado vacío")
        return pd.DataFrame()

    df_bbdd = df_bbdd_clasificado.copy()
    df_ns = filtrar_cuentas_excluidas_netsuite(
        df_ns_procesado,
        pais="MX"
    )
    # Validaciones NetSuite
    if 'Account' not in df_ns.columns or 'PL Cuenta Interfaz' not in df_ns.columns:
        raise ValueError("NetSuite debe contener 'Account' y 'PL Cuenta Interfaz'")
    if 'Sum of Subtotal' not in df_ns.columns:
        raise ValueError("NetSuite debe contener 'Sum of Subtotal'")

    # Normalización IDs
    if 'cuenta_id' not in df_bbdd.columns:
        print("❌ MX: No se encontró cuenta_id en BBDD")
        return pd.DataFrame()

    df_bbdd['cuenta_id_norm'] = df_bbdd['cuenta_id'].apply(normalizar_cuenta_id)
    df_ns['cuenta_id_ns_norm'] = df_ns['PL Cuenta Interfaz'].apply(normalizar_cuenta_id)
    df_ns['monto_ns'] = pd.to_numeric(df_ns['Sum of Subtotal'], errors='coerce').fillna(0)

    cuentas_a_procesar = {
        '42001': {
            'col_bbdd': '42001_Comision_Transaccion',
            'patron_ns': r'^\s*42001\b',
            'desc': 'Comisión Por Transacción Agregador'
        },
        '42002': {
            'col_bbdd': '42002_Comision_Financiacion',
            'patron_ns': r'^\s*42002\b',
            'desc': 'Comisión Por Financiación'
        },
        '42003': {
            'col_bbdd': '42003_Comision_Transferencias',
            'patron_ns': r'^\s*42003\b',
            'desc': 'Comisión Transferencias'
        },
        '42040': {
            'col_bbdd': '42040_Comision_transferencias_FX',
            'patron_ns': r'^\s*42040\b',
            'desc': 'Comisión Transferencias FX'
        },
        '43008': {
            'col_bbdd': '43008_Costo_Administrativo',
            'patron_ns': r'^\s*43008\b',
            'desc': 'Costo Administrativo'
        },
        '42039': {
            'col_bbdd': '42039_Agregador_Ingresos_Gross_Settlement',
            'patron_ns': r'^\s*42039\b',
            'desc': 'Agregador Ingresos PSP – Gross Settlement'
        },
    }

    resultados = []

    for codigo, cfg in cuentas_a_procesar.items():
        col_bbdd = cfg['col_bbdd']
        patron = cfg['patron_ns']

        print(f"\n🔄 MX: Procesando {codigo} - {cfg['desc']}")

        if col_bbdd not in df_bbdd.columns:
            print(f"  ⚠️ Columna '{col_bbdd}' no existe en BBDD")
            continue

        df_bbdd_filtrado = df_bbdd[df_bbdd[col_bbdd] != 0]
        if df_bbdd_filtrado.empty:
            print(f"  ⚠️ Sin valores BBDD para {codigo}")
            continue

        bbdd_grupo = (
            df_bbdd_filtrado
            .groupby('cuenta_id_norm', dropna=False)[col_bbdd]
            .sum()
            .reset_index()
            .rename(columns={'cuenta_id_norm': 'cuenta_id', col_bbdd: 'Valor_BBDD'})
        )
        bbdd_grupo['Cuenta Contable'] = codigo

        print(f"  📊 BBDD {codigo}: {bbdd_grupo['Valor_BBDD'].sum():,.2f}")

        mascara_ns = df_ns['Account'].astype(str).str.contains(patron, case=False, na=False, regex=True)
        ns_filtrado = df_ns[mascara_ns]

        if not ns_filtrado.empty:
            ns_grupo = (
                ns_filtrado
                .groupby('cuenta_id_ns_norm', dropna=False)['monto_ns']
                .sum()
                .reset_index()
                .rename(columns={'cuenta_id_ns_norm': 'cuenta_id_ns', 'monto_ns': 'Valor_NetSuite'})
            )
        else:
            ns_grupo = pd.DataFrame(columns=['cuenta_id_ns', 'Valor_NetSuite'])

        conciliado = pd.merge(
            bbdd_grupo,
            ns_grupo,
            left_on='cuenta_id',
            right_on='cuenta_id_ns',
            how='outer'
        )

        conciliado['Valor_BBDD'] = conciliado['Valor_BBDD'].fillna(0)
        conciliado['Valor_NetSuite'] = conciliado['Valor_NetSuite'].fillna(0)
        conciliado['Diferencia'] = conciliado['Valor_NetSuite'] - conciliado['Valor_BBDD']

        # 🔧 TOLERANCIA CONTABLE ±9
        mask_tol = conciliado['Diferencia'].between(-9, 9)
        if mask_tol.any():
            print(f"  🧹 Ajuste tolerancia {codigo}: {mask_tol.sum()} registros → 0")
            conciliado.loc[mask_tol, 'Diferencia'] = 0

        conciliado['Cuenta Contable'] = codigo
        resultados.append(conciliado)

    if not resultados:
        print("❌ MX: No se generaron resultados")
        return pd.DataFrame()

    df_final = pd.concat(resultados, ignore_index=True)

    df_final = df_final[[
        'cuenta_id',
        'cuenta_id_ns',
        'Cuenta Contable',
        'Valor_BBDD',
        'Valor_NetSuite',
        'Diferencia'
    ]]

    print("\n✅ MX: Conciliación de cuentas contables completada")
    print(f"   📊 Total registros: {len(df_final)}")

    return df_final

# ======================================================
# 9. FLUJOS DE ALTO NIVEL: MEXICO
# ======================================================


def conciliar_archivos_mx(path_bbdd, path_ns):
    """Flujo completo de conciliación para Mexico"""
    print("=== INICIANDO CONCILIACIÓN MEXICO ===")

    df_bbdd = cargar_bbdd_mexico(path_bbdd)
    df_ns = cargar_netsuite_mexico(path_ns)

    df_bbdd_clasificado = clasificar_cuentas_contables_mx(df_bbdd)
    df_ns_procesado = df_ns

    conc_medios = conciliar_medios_pago_mx(df_bbdd_clasificado, df_ns_procesado)
    conc_cuentas = conciliar_cuentas_contables_mx(df_bbdd_clasificado, df_ns_procesado)
    conc_conceptos = conciliacion_concepto_mx(df_bbdd_clasificado, df_ns_procesado)

    # Calcular total payer_commission para cuentas especiales
    cuentas_especiales = ['546194', '809066', '536344']
    total_payer_commission = 0.0

    try:
        df_bbdd_clasificado['cuenta_id'] = df_bbdd_clasificado['cuenta_id'].astype(str).str.strip()
        if 'payer_commission' in df_bbdd_clasificado.columns:
            mask_pc = df_bbdd_clasificado['cuenta_id'].isin(cuentas_especiales)
            total_payer_commission = df_bbdd_clasificado.loc[mask_pc, 'payer_commission'].sum()
    except Exception as e:
        print(f"⚠️ Error calculando payer_commission especial: {e}")

    resultado = {
        "bbdd_clasificado": df_bbdd_clasificado,
        "netsuite_procesado": df_ns_procesado,
        "medios_pago": conc_medios,
        "cuentas_contables": conc_cuentas,
        "conciliacion_concepto": conc_conceptos,
        "payer_commission_especial": total_payer_commission
    }

    return resultado


# ======================================================
# 11. MAIN
# ======================================================

if __name__ == "__main__":
    diagnosticar_carga_reglas()

