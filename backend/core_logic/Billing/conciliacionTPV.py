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

import pandas as pd
import numpy as np
import re
from io import BytesIO
from pathlib import Path
from .gestion_relaciones import RelacionesWindow

def leer_archivo_universal(path):
    """
    Lee archivos de datos automáticamente detectando el formato:
    - CSV (con diferentes separadores)
    - Excel .xlsx (moderno)
    - Excel .xls (97-2003)
    """
    try:
        # Convertir a Path para manejo más fácil
        archivo = Path(path)
        
        # Verificar que el archivo existe
        if not archivo.exists():
            raise FileNotFoundError(f"El archivo no existe: {path}")
        
        # Obtener la extensión del archivo
        extension = archivo.suffix.lower()
        
        print(f"Intentando leer archivo: {archivo.name} (extensión: {extension})")
        
        # Intentar leer según la extensión
        if extension == '.csv':
            return leer_csv(path)
        
        elif extension in ['.xlsx', '.xlsm', '.xlsb']:
            return leer_excel_moderno(path)
        
        elif extension == '.xls':
            return leer_excel_antiguo(path)
        
        else:
            # Si no reconoce la extensión, intentar todos los métodos
            print(f"Extensión no reconocida ({extension}). Intentando detectar formato...")
            return detectar_y_leer(path)
            
    except Exception as e:
        raise ValueError(f"Error al leer el archivo '{path}': {str(e)}")

def leer_csv(path):
    """Lee archivos CSV probando diferentes separadores y codificaciones"""
    separadores = [',', ';', '\t', '|']
    codificaciones = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
    
    for encoding in codificaciones:
        for sep in separadores:
            try:
                df = pd.read_csv(path, sep=sep, encoding=encoding)
                # Verificar que tiene más de una columna (para evitar falsos positivos)
                if df.shape[1] > 1:
                    print(f"CSV leído exitosamente con separador '{sep}' y codificación '{encoding}'")
                    return df
            except:
                continue
    
    # Si ningún separador funcionó, intentar con detección automática
    try:
        df = pd.read_csv(path, sep=None, engine='python', encoding='utf-8')
        print("CSV leído con detección automática de separador")
        return df
    except:
        pass
    
    raise ValueError("No se pudo leer el archivo CSV con ningún separador o codificación")

def leer_excel_moderno(path):
    """Lee archivos Excel modernos (.xlsx, .xlsm, .xlsb)"""
    try:
        df = pd.read_excel(path, engine='openpyxl')
        print("Excel moderno leído exitosamente con openpyxl")
        return df
    except Exception as e:
        raise ValueError(f"Error al leer Excel moderno: {str(e)}")

def leer_excel_antiguo(path):
    """Lee archivos Excel antiguos (.xls)"""
    try:
        df = pd.read_excel(path, engine='xlrd')
        print("Excel antiguo leído exitosamente con xlrd")
        return df
    except Exception as e:
        raise ValueError(f"Error al leer Excel antiguo: {str(e)}")

def detectar_y_leer(path):
    """Intenta leer el archivo probando todos los métodos disponibles"""
    metodos = [
        ("CSV", leer_csv),
        ("Excel moderno", leer_excel_moderno),
        ("Excel antiguo", leer_excel_antiguo)
    ]
    
    errores = []
    
    for nombre_metodo, metodo in metodos:
        try:
            print(f"Intentando leer como {nombre_metodo}...")
            return metodo(path)
        except Exception as e:
            errores.append(f"{nombre_metodo}: {str(e)}")
            continue
    
    # Si ningún método funcionó, mostrar todos los errores
    raise ValueError(f"No se pudo leer el archivo con ningún método:\n" + "\n".join(errores))

# Función mejorada para leer lista de pagadores
def leer_lista_pagadores_ar(path_lista):
    """
    Lee la lista de cuentas ID para Argentina de manera ROBUSTA
    Detecta automáticamente la columna de cuenta_id
    """
    try:
        print(f"\n📋 CARGANDO LISTA DE PAGADORES AR desde: {path_lista}")
        
        df_lista = leer_archivo_universal(path_lista)
        
        print(f"✅ Archivo leído exitosamente")
        print(f"📊 Columnas encontradas: {list(df_lista.columns)}")
        print(f"📈 Total de filas: {len(df_lista)}")
        
        # MAPEO ROBUSTO DE COLUMNAS - buscar la columna correcta
        posibles_columnas_cuenta = [
            'cuenta_id', 'account_id', 'Account ID', 'Cuenta ID', 
            'merchant_id', 'Merchant ID', 'Account', 'Cuenta',
            'ID', 'id', 'ACCOUNT_ID', 'CUENTA_ID'
        ]
        
        columna_cuenta = None
        for col_posible in posibles_columnas_cuenta:
            if col_posible in df_lista.columns:
                columna_cuenta = col_posible
                print(f"✅ Columna de cuenta encontrada: '{columna_cuenta}'")
                break
        
        # Si no encontró columna, intentar con la primera columna que contenga números/texto
        if columna_cuenta is None:
            for col in df_lista.columns:
                # Verificar si la columna tiene datos que parecen IDs de cuenta
                muestra = df_lista[col].dropna().head(10)
                if len(muestra) > 0:
                    # Verificar si contiene números o texto alfanumérico
                    primer_valor = str(muestra.iloc[0]).strip()
                    if primer_valor.isdigit() or (len(primer_valor) > 3 and any(c.isdigit() for c in primer_valor)):
                        columna_cuenta = col
                        print(f"🔍 Usando columna detectada automáticamente: '{columna_cuenta}'")
                        break
        
        if columna_cuenta is None:
            raise ValueError(f"No se pudo identificar la columna de cuentas. Columnas disponibles: {list(df_lista.columns)}")
        
        # Mostrar info antes de limpiar
        print(f"🔍 Valores originales (primeros 10): {df_lista[columna_cuenta].head(10).tolist()}")
        
        # LIMPIEZA MEJORADA
        # Convertir la columna a string y limpiar
        cuentas_serie = df_lista[columna_cuenta].astype(str).str.strip()
        
        # Remover decimales (.0) si existen
        cuentas_serie = cuentas_serie.str.replace(r'\.0+$', '', regex=True)
        
        # Convertir a mayúsculas para consistencia
        cuentas_serie = cuentas_serie.str.upper()
        
        # Filtrar valores válidos
        cuentas_pagadores = []
        for cuenta in cuentas_serie:
            cuenta_limpia = cuenta.strip()
            # Filtrar valores no válidos
            if (cuenta_limpia and 
                cuenta_limpia not in ['NAN', 'NONE', 'NULL', '', 'NA'] and
                len(cuenta_limpia) > 0):
                cuentas_pagadores.append(cuenta_limpia)
        
        # Remover duplicados manteniendo orden
        cuentas_pagadores = list(dict.fromkeys(cuentas_pagadores))
        
        print(f"🧹 Valores después de limpiar (primeros 10): {cuentas_pagadores[:10]}")
        print(f"✅ Lista de pagadores AR cargada: {len(cuentas_pagadores)} cuentas válidas")
        
        # Validación adicional
        if len(cuentas_pagadores) == 0:
            raise ValueError("No se encontraron cuentas válidas en el archivo")
        
        if len(cuentas_pagadores) > 50000:
            print(f"⚠️ ADVERTENCIA: Se encontraron {len(cuentas_pagadores)} cuentas. ¿Es esto correcto?")
        
        return cuentas_pagadores
        
    except Exception as e:
        print(f"❌ Error al leer lista de pagadores AR: {str(e)}")
        raise ValueError(f"Error al leer lista de pagadores AR: {str(e)}")


def calcular_pagadores_ar(df_bbdd, cuentas_pagadores):
    """
    Versión CORREGIDA que suma correctamente por cuenta y medio de pago
    SIN duplicar registros
    """
    try:
        print(f"\n🇦🇷 INICIANDO CÁLCULO DE PAGADORES AR")
        print(f"📊 Cuentas en listado: {len(cuentas_pagadores)}")
        print(f"📈 Registros en BBDD: {len(df_bbdd)}")
        
        # ==============================================
        # PASO 1: VERIFICAR Y MAPEAR COLUMNAS EN BBDD
        # ==============================================
        print("\n🔍 VERIFICANDO COLUMNAS EN BBDD...")
        columnas_bbdd = list(df_bbdd.columns)
        print(f"Columnas disponibles: {columnas_bbdd}")
        
        # Mapear columna de cuenta
        posibles_columnas_cuenta_bbdd = [
            'account_id', 'Account ID', 'cuenta_id', 'Cuenta ID',
            'merchant_id', 'Merchant ID', 'Account', 'Cuenta'
        ]
        
        columna_cuenta_bbdd = None
        for col_posible in posibles_columnas_cuenta_bbdd:
            if col_posible in df_bbdd.columns:
                columna_cuenta_bbdd = col_posible
                break
        
        if columna_cuenta_bbdd is None:
            raise ValueError(f"No se encontró columna de cuenta en BBDD. Columnas: {columnas_bbdd}")
        
        print(f"✅ Columna de cuenta en BBDD: '{columna_cuenta_bbdd}'")
        
        # Mapear columna de payer_commission
        posibles_columnas_payer = [
            'payer_commission', 'Payer Commission', 'payer_interest', 'Payer Interest',
            'comision_pagador', 'Comision Pagador', 'payerCommission'
        ]
        
        columna_payer = None
        for col_posible in posibles_columnas_payer:
            if col_posible in df_bbdd.columns:
                columna_payer = col_posible
                break
        
        if columna_payer is None:
            print("⚠️ No se encontró columna de payer_commission/payer_interest")
            print("📝 Creando columna con valores 0")
            df_bbdd['payer_commission'] = 0.0
            columna_payer = 'payer_commission'
        
        print(f"✅ Columna de payer commission: '{columna_payer}'")
        
        # Mapear columna de medio de pago
        posibles_columnas_payment = [
            'payment_method_main', 'Payment Method Main', 'payment_method',
            'metodo_pago', 'medio_pago', 'Payment Method'
        ]
        
        columna_payment = None
        for col_posible in posibles_columnas_payment:
            if col_posible in df_bbdd.columns:
                columna_payment = col_posible
                break
        
        if columna_payment is None:
            print("⚠️ No se encontró columna de payment_method")
            print("📝 Creando columna con valores 'N/A'")
            df_bbdd['payment_method_main'] = 'N/A'
            columna_payment = 'payment_method_main'
        
        print(f"✅ Columna de método de pago: '{columna_payment}'")
        
        # ==============================================
        # PASO 2: LIMPIEZA DE DATOS
        # ==============================================
        print("\n🧹 LIMPIANDO DATOS...")
        
        # Limpiar columna de cuenta
        df_bbdd[columna_cuenta_bbdd] = (df_bbdd[columna_cuenta_bbdd]
                                        .astype(str)
                                        .str.strip()
                                        .str.upper()
                                        .str.replace(r'\.0+$', '', regex=True))
        
        # Limpiar columna de payer commission
        def limpiar_payer_commission(valor):
            if pd.isna(valor) or valor == '' or valor is None:
                return 0.0
            valor_str = str(valor).strip()
            if not valor_str or valor_str.upper() in ['NAN', 'NONE', 'NULL']:
                return 0.0
            # Remover caracteres no numéricos excepto punto y guión
            valor_limpio = re.sub(r'[^\d.-]', '', valor_str)
            if not valor_limpio:
                return 0.0
            try:
                return float(valor_limpio)
            except ValueError:
                return 0.0
        
        df_bbdd[columna_payer] = df_bbdd[columna_payer].apply(limpiar_payer_commission)
        
        print(f"📊 Registros con payer_commission > 0: {len(df_bbdd[df_bbdd[columna_payer] > 0])}")
        
        # ==============================================
        # PASO 3: FILTRAR SOLO CUENTAS EN EL LISTADO PRIMERO
        # ==============================================
        print("\n🎯 FILTRANDO SOLO CUENTAS EN LISTADO DE PAGADORES...")
        
        # IMPORTANTE: Filtrar primero solo las cuentas que están en el listado
        df_filtrado = df_bbdd[df_bbdd[columna_cuenta_bbdd].isin(cuentas_pagadores)].copy()
        
        print(f"📊 Registros originales: {len(df_bbdd)}")
        print(f"📊 Registros de cuentas en listado: {len(df_filtrado)}")
        
        if len(df_filtrado) == 0:
            print("⚠️ No se encontraron registros para las cuentas del listado")
            df_bbdd['pagadores'] = "Sin pagadores"
            return df_bbdd
        
        # ==============================================
        # PASO 4: AGRUPACIÓN CORRECTA
        # ==============================================
        print("\n📊 AGRUPANDO POR CUENTA Y MEDIO DE PAGO...")
        
        # Agrupar por cuenta y medio de pago, sumando payer_commission
        df_agrupado = df_filtrado.groupby(
            [columna_cuenta_bbdd, columna_payment], 
            as_index=False
        ).agg({
            columna_payer: 'sum'  # Sumar payer_commission por cuenta y medio de pago
        })
        
        # Filtrar solo registros con valores > 0
        df_agrupado = df_agrupado[df_agrupado[columna_payer] > 0].copy()
        
        print(f"📈 Grupos después de agrupar y filtrar > 0: {len(df_agrupado)}")
        
        # DEBUG: Mostrar algunos ejemplos
        if len(df_agrupado) > 0:
            print("\n🔍 EJEMPLOS DE AGRUPACIÓN:")
            ejemplos = df_agrupado.head(10)
            for _, row in ejemplos.iterrows():
                cuenta = row[columna_cuenta_bbdd]
                metodo = row[columna_payment]
                valor = row[columna_payer]
                print(f"  {cuenta} | {metodo} | ${valor:,.2f}")
        
        # ==============================================
        # PASO 5: GENERAR ETIQUETAS POR CUENTA
        # ==============================================
        print("\n🏷️ GENERANDO ETIQUETAS DE PAGADORES...")
        
        def generar_etiqueta_para_cuenta(account_id):
            # Obtener todos los medios de pago para esta cuenta
            medios_cuenta = df_agrupado[df_agrupado[columna_cuenta_bbdd] == account_id]
            
            if len(medios_cuenta) == 0:
                return "Sin pagadores"
            
            # Crear lista de textos por medio de pago
            textos_medios = []
            total_cuenta = 0
            
            for _, row in medios_cuenta.iterrows():
                metodo = str(row[columna_payment]).strip()
                if metodo in ['', 'nan', 'NaN', 'None', 'NULL']:
                    metodo = "N/A"
                
                valor_payer = float(row[columna_payer])
                total_cuenta += valor_payer
                
                # Aplicar IVA (21%)
                valor_con_iva = valor_payer * 1.21
                textos_medios.append(f"{metodo} (${valor_con_iva:,.2f})")
            
            # DEBUG: Imprimir cálculo para verificar
            if len(textos_medios) > 0:
                print(f"🔍 Cuenta {account_id}: Total sin IVA: ${total_cuenta:,.2f}")
            
            return " | ".join(textos_medios) if textos_medios else "Sin pagadores"
        
        # ==============================================
        # PASO 6: APLICAR A TODO EL DATAFRAME ORIGINAL
        # ==============================================
        print("\n🔄 APLICANDO RESULTADOS AL DATAFRAME ORIGINAL...")
        
        # Obtener todas las cuentas únicas del listado que aparecen en la BBDD
        cuentas_con_datos = df_agrupado[columna_cuenta_bbdd].unique()
        
        # Crear mapeo solo para las cuentas que tienen datos
        mapeo_pagadores = {}
        for cuenta in cuentas_con_datos:
            mapeo_pagadores[cuenta] = generar_etiqueta_para_cuenta(cuenta)
        
        # Aplicar al DataFrame original
        def aplicar_pagador(account_id):
            if account_id in mapeo_pagadores:
                return mapeo_pagadores[account_id]
            else:
                return "Sin pagadores"
        
        df_bbdd['pagadores'] = df_bbdd[columna_cuenta_bbdd].apply(aplicar_pagador)
        
        # ==============================================
        # PASO 7: VALIDACIÓN Y REPORTE DETALLADO
        # ==============================================
        print("\n" + "="*60)
        print("📊 REPORTE FINAL DE PAGADORES AR:")
        print(f"Total cuentas en listado: {len(cuentas_pagadores)}")
        print(f"Cuentas con datos en BBDD: {len(cuentas_con_datos)}")
        
        # Estadísticas del resultado
        sin_pagadores = (df_bbdd['pagadores'] == "Sin pagadores").sum()
        con_pagadores = len(df_bbdd) - sin_pagadores
        
        print(f"Registros 'Sin pagadores': {sin_pagadores}")
        print(f"Registros 'Con pagadores': {con_pagadores}")
        
        # Mostrar ejemplos detallados
        if len(cuentas_con_datos) > 0:
            print(f"\n📋 EJEMPLOS DE CÁLCULO DETALLADO:")
            for cuenta in list(cuentas_con_datos)[:3]:  # Primeras 3 cuentas
                medios_cuenta = df_agrupado[df_agrupado[columna_cuenta_bbdd] == cuenta]
                print(f"\n  Cuenta: {cuenta}")
                total_sin_iva = 0
                for _, row in medios_cuenta.iterrows():
                    metodo = row[columna_payment]
                    valor = row[columna_payer]
                    valor_con_iva = valor * 1.21
                    total_sin_iva += valor
                    print(f"    {metodo}: ${valor:,.2f} → con IVA: ${valor_con_iva:,.2f}")
                print(f"    TOTAL SIN IVA: ${total_sin_iva:,.2f}")
                print(f"    ETIQUETA: {mapeo_pagadores[cuenta]}")
        
        print("="*60)
        
        return df_bbdd
        
    except Exception as e:
        print(f"❌ Error crítico en cálculo de pagadores: {str(e)}")
        import traceback
        traceback.print_exc()
        df_bbdd['pagadores'] = f"Error: {str(e)}"
        return df_bbdd


# Función adicional para validar la lista de pagadores
def validar_lista_pagadores(path_lista):
    """
    Función mejorada para validar la lista de pagadores
    """
    try:
        print(f"\n🔍 VALIDANDO LISTA DE PAGADORES:")
        print(f"Archivo: {path_lista}")
        
        df_lista = leer_archivo_universal(path_lista)
        
        print(f"📊 Columnas encontradas: {list(df_lista.columns)}")
        print(f"📈 Total de registros: {len(df_lista)}")
        
        # Detectar automáticamente la columna
        posibles_columnas = [
            'cuenta_id', 'account_id', 'Account ID', 'Cuenta ID', 
            'merchant_id', 'Merchant ID', 'Account', 'Cuenta'
        ]
        
        columna_encontrada = None
        for col in posibles_columnas:
            if col in df_lista.columns:
                columna_encontrada = col
                break
        
        if columna_encontrada:
            print(f"✅ Columna de cuenta detectada: '{columna_encontrada}'")
            print(f"📊 Valores únicos: {df_lista[columna_encontrada].nunique()}")
            print(f"📋 Primeros 10 valores: {df_lista[columna_encontrada].head(10).tolist()}")
            
            # Mostrar estadísticas
            valores_no_nulos = df_lista[columna_encontrada].dropna()
            print(f"📊 Valores no nulos: {len(valores_no_nulos)}")
            
            return True
        else:
            print("❌ No se encontró una columna de cuenta válida")
            print("💡 Sugerencias de nombres de columna:")
            for col in posibles_columnas:
                print(f"  - {col}")
            return False
            
    except Exception as e:
        print(f"❌ Error validando lista de pagadores: {e}")
        return False

# FUNCIÓN ORIGINAL MODIFICADA - Mantener compatibilidad hacia atrás
def leer_archivo_excel(path):
    """
    FUNCIÓN LEGACY: Lee archivos Excel tanto .xlsx como .xls (97-2003)
    AHORA TAMBIÉN SOPORTA CSV
    """
    return leer_archivo_universal(path)

def obtener_medios_pago(path_bbdd):
    """
    Obtiene información de medios de pago desde archivo (CSV, Excel .xls o .xlsx)
    """
    try:
        # Usar la función universal en lugar de pd.read_excel
        df = leer_archivo_universal(path_bbdd)
        
        if not {'payment_method_main', 'tpv'}.issubset(df.columns):
            return {
                'total_medios': 0,
                'detalle_medios': 'Columnas no encontradas'
            }
        
        medios = df.groupby('payment_method_main')['tpv'].agg(['sum', 'count'])
        medios = medios.sort_values('sum', ascending=False)
        
        detalle = "\n".join([
            f"{mp}: ${total:,.2f} ({count} trans)"
            for mp, (total, count) in medios.iterrows()
        ])
        
        return {
            'total_medios': len(medios),
            'detalle_medios': detalle
        }
        
    except Exception as e:
        return {
            'total_medios': 0,
            'detalle_medios': f"Error al procesar: {str(e)}"
        }

def conciliar_archivos(path_ns, path_bbdd, pais=None, tasa_conversion=None, tolerancia=0.05, path_lista_pagadores_ar=None):
    """
    Realiza la conciliación entre archivos de NetSuite y Base de Datos con tolerancia para diferencias pequeñas
    AHORA SOPORTA CSV, EXCEL .XLS Y .XLSX AUTOMÁTICAMENTE
    INCLUYE FUNCIONALIDAD DE PAGADORES PARA ARGENTINA
    
    Parámetros:
    path_ns: Ruta del archivo de NetSuite (CSV, .xls o .xlsx)
    path_bbdd: Ruta del archivo de Base de Datos (CSV, .xls o .xlsx)
    pais: Código de país para conversiones de moneda (opcional)
    tasa_conversion: Tasa de conversión para moneda USD (opcional)
    tolerancia: Margen para considerar diferencias como cero (default 0.05)
    path_lista_pagadores_ar: Ruta del archivo con lista de cuentas pagadoras para AR (opcional)
    
    Retorna:
    DataFrame con el resultado de la conciliación
    """
    try:
        # 1. Leer archivos con soporte UNIVERSAL (CSV, .xls y .xlsx)
        print("=" * 60)
        print("LEYENDO ARCHIVO NETSUITE:")
        df_ns = leer_archivo_universal(path_ns)
        
        print("\nLEYENDO ARCHIVO BASE DE DATOS:")
        df_bbdd = leer_archivo_universal(path_bbdd)
        print("=" * 60)

        # Verificar columnas obligatorias
        required_ns_columns = ["PL Cuenta Interfaz", "TOTAL","Date"]
        
        # Columnas requeridas actualizadas para BBDD
        required_bbdd_columns = ["account_id", "tpv", "merchant_id", "nombre", "type"]
        
        # Columnas opcionales para funcionalidad completa
        optional_bbdd_columns = [
            "month", "day", "country", "currency", "model", "payment_method_main", 
            "t_type", "tpt", "comision", "comision_ach", "comision_pol", 
            "merchant_interest", "payer_interest", "payer_commission", 
            "fee_for_promotion_months_without_interest", 
            "months_without_interest_commision", "pm_network_value"
        ]
        
        for col in required_ns_columns:
            if col not in df_ns.columns:
                raise ValueError(f"Columna '{col}' no encontrada en NetSuite")
        
        for col in required_bbdd_columns:
            if col not in df_bbdd.columns:
                raise ValueError(f"Columna '{col}' no encontrada en BBDD")

        # 2. FUNCIONALIDAD ESPECIAL PARA ARGENTINA - PAGADORES
        if pais == "AR" and path_lista_pagadores_ar:
            try:
                print("\n🇦🇷 PROCESANDO LISTA DE PAGADORES PARA ARGENTINA:")
                cuentas_pagadores = leer_lista_pagadores_ar(path_lista_pagadores_ar)
                df_bbdd = calcular_pagadores_ar(df_bbdd, cuentas_pagadores)
                print(f"✅ Información de pagadores procesada para {len(cuentas_pagadores)} cuentas")
            except Exception as e:
                print(f"⚠️ Error al procesar pagadores AR: {str(e)}")
                df_bbdd['pagadores'] = "Error al cargar lista de pagadores"

        # 3. Limpieza de datos
        def safe_strip(value):
            """Limpia espacios en blanco de strings"""
            if isinstance(value, str):
                return value.strip()
            return value

        # Limpieza para NetSuite
        df_ns = df_ns.apply(lambda col: col.map(safe_strip) if col.dtype == object else col)
        df_ns.columns = df_ns.columns.str.strip()
        
        # Limpieza para BBDD
        df_bbdd = df_bbdd.apply(lambda col: col.map(safe_strip) if col.dtype == object else col)
        df_bbdd.columns = df_bbdd.columns.str.strip()

        # 4. Filtrar filas de totales en NetSuite (más robusto)
        def es_fila_total_ns(fila):
            """Identifica filas que son totales o están vacías"""
            try:
                # Verificar si es la última fila con muchos NaN
                nan_count = fila.isna().sum()
                if nan_count >= 3:  # Ajusta este número según tus datos
                    return True
                
                # Verificar si contiene "total" en cualquier campo
                texto = " ".join(str(x).lower() for x in fila.values if pd.notna(x))
                if "total" in texto:
                    return True
                    
                return False
            except Exception as e:
                print(f"Error analizando fila: {e}")
                return False

        # Aplicar filtro
        mask = df_ns.apply(es_fila_total_ns, axis=1)
        df_ns = df_ns[~mask].copy()

        # 5. Conversión CORRECTA de números con comas decimales
        def convertir_numero(valor):
            """Convierte strings numéricos con formatos diversos a float"""
            if isinstance(valor, (int, float)):
                return float(valor)
            if isinstance(valor, str):
                # Reemplazar puntos como separadores de miles y comas como decimales
                valor = valor.replace('.', '').replace(',', '.')
                try:
                    return float(valor)
                except:
                    return 0.0
            return 0.0

        df_ns["PL Cuenta Interfaz"] = df_ns["PL Cuenta Interfaz"].astype(str).str.strip().str.upper().str.replace(r'\.0$', '', regex=True)
        df_ns["TOTAL"] = df_ns["TOTAL"].apply(convertir_numero)

        # 6. Procesar BBDD
        df_bbdd = df_bbdd[df_bbdd.isnull().sum(axis=1) <= 3]  # Filtrar filas con muchos nulos
        df_bbdd["account_id"] = df_bbdd["account_id"].astype(str).str.strip().str.upper().str.replace(r'\.0$', '', regex=True)
        df_bbdd["tpv"] = df_bbdd["tpv"].apply(convertir_numero)

        # 7. Ajuste de moneda para Perú
        if pais == "PE" and tasa_conversion is not None and "currency" in df_bbdd.columns:
            df_bbdd.loc[df_bbdd["currency"] == "USD", "tpv"] *= tasa_conversion

        # 8. Agrupar BBDD por account_id y marcar cuentas con Transactional_Guarantee
        df_bbdd["es_guarantee"] = df_bbdd["type"].str.contains("Transactional_Guarantee", case=False, na=False)
        
        # Preparar columnas para agrupación
        columnas_agrupacion = ["merchant_id", "account_id", "nombre"]
        columnas_agregacion = {
            "tpv": "sum",
            "es_guarantee": "any"  # True si al menos un registro tiene Transactional_Guarantee
        }
        
        # Agregar columna de pagadores si existe (para AR)
        if 'pagadores' in df_bbdd.columns:
            columnas_agregacion["pagadores"] = "first"  # Tomar el primer valor (debería ser igual para todos los registros del mismo account_id)
        
        df_bbdd_grouped = df_bbdd.groupby(
            columnas_agrupacion, 
            as_index=False
        ).agg(columnas_agregacion)

        # 9. Conciliación
        df_merged = pd.merge(
            df_ns,
            df_bbdd_grouped,
            how="outer",
            left_on="PL Cuenta Interfaz",
            right_on="account_id",
            indicator=True
        )

        # 10. Generar resumen con las columnas necesarias
        columnas_base = [
            "Date","merchant_id", "account_id", "nombre", 
            "Document Number", "TOTAL", "tpv", "es_guarantee"
        ]
        
        # Agregar columna de pagadores si existe
        if 'pagadores' in df_merged.columns:
            columnas_base.append("pagadores")
        
        # Seleccionar solo las columnas que existen
        columnas_disponibles = [col for col in columnas_base if col in df_merged.columns]
        resumen = df_merged[columnas_disponibles + ["_merge"]].copy()
        
        # Calcular diferencia con tolerancia
        diferencia = resumen["TOTAL"] - resumen["tpv"]
        resumen["Diferencia"] = np.where(
            abs(diferencia) <= tolerancia,
            0,  # Considerar como conciliado
            diferencia  # Mantener diferencia real
        )
        
        # Traducir origen a español y agregar columna de garantía
        resumen["Origen"] = resumen["_merge"].map({
            "both": "Está en ambos documentos",
            "left_only": "Solo en NetSuite",
            "right_only": "Solo en Base de Datos"
        })
        
        resumen["Tiene Guarantee"] = np.where(
            resumen["es_guarantee"] == True,
            "Sí",
            "No"
        )
        
        # Renombrar columnas
        columnas_renombradas = {
            "Date": "Fecha",
            "merchant_id": "Merchant ID",
            "account_id": "Cuenta ID",
            "nombre": "Nombre",
            "Document Number": "Documento",
            "TOTAL": "Valor NetSuite",
            "tpv": "Valor BBDD"
        }
        
        # Agregar renombrado de pagadores si existe
        if 'pagadores' in resumen.columns:
            columnas_renombradas["pagadores"] = "Pagadores"
        
        resumen = resumen.rename(columns=columnas_renombradas).round(2)

        # Definir el orden deseado de columnas
        orden_columnas = [
            'Fecha','Merchant ID', 'Cuenta ID', 'Nombre', 'Documento',
            'Valor BBDD','Valor NetSuite', 'Diferencia', 
            'Origen', 'Tiene Guarantee'
        ]
        
        # Agregar Pagadores al orden si existe
        if 'Pagadores' in resumen.columns:
            orden_columnas.append('Pagadores')
        
        # Seleccionar solo las columnas que existen en el DataFrame
        orden_columnas = [col for col in orden_columnas if col in resumen.columns]
        
        # Ordenar por diferencia absoluta (mayores primero) y devolver con columnas ordenadas
        return resumen[orden_columnas].sort_values(by="Diferencia", key=abs, ascending=False)

    except Exception as e:
        print(f"Error durante la conciliación: {str(e)}")
        return pd.DataFrame()

# Función adicional para obtener información del archivo
def info_archivo(path):
    """Devuelve información básica sobre el archivo"""
    archivo = Path(path)
    return {
        'nombre': archivo.name,
        'extension': archivo.suffix.lower(),
        'tamaño_mb': round(archivo.stat().st_size / (1024*1024), 2),
        'existe': archivo.exists()
    }

# Ejemplo de uso
if __name__ == "__main__":
    print("SISTEMA DE CONCILIACIÓN UNIVERSAL CON PAGADORES AR")
    print("Soporta: CSV, Excel .xls (97-2003), Excel .xlsx (moderno)")
    print("Nueva funcionalidad: Pagadores para Argentina")
    print("=" * 60)
    
    # Ejemplo de uso
    try:
        # Estos archivos pueden ser .csv, .xls o .xlsx
        path_netsuite = "datos_netsuite.xlsx"  # o .csv, .xls
        path_bbdd = "datos_bbdd.csv"           # o .xlsx, .xls
        path_lista_ar = "lista_pagadores_ar.xlsx"  # Solo para AR
        
        # Información de archivos
        print("Información de archivos:")
        print(f"NetSuite: {info_archivo(path_netsuite)}")
        print(f"BBDD: {info_archivo(path_bbdd)}")
        
        # Realizar conciliación para Argentina con pagadores
        resultado = conciliar_archivos(
            path_ns=path_netsuite,
            path_bbdd=path_bbdd,
            pais="AR",  # Argentina
            tasa_conversion=None,  # No aplica para AR
            tolerancia=0.05,
            path_lista_pagadores_ar=path_lista_ar  # Lista de cuentas pagadoras
        )
        
        if not resultado.empty:
            print(f"\n✅ Conciliación completada exitosamente!")
            print(f"Total de registros procesados: {len(resultado)}")
            if 'Pagadores' in resultado.columns:
                pagadores_si = len(resultado[resultado['Pagadores'].str.contains('Tiene pagadores', na=False)])
                print(f"Cuentas con pagadores: {pagadores_si}")
            print("\nPrimeros 5 registros:")
            print(resultado.head())
        else:
            print("❌ La conciliación falló o no se encontraron datos")
            
    except Exception as e:
        print(f"❌ Error en el ejemplo: {e}")