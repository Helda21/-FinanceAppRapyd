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
from io import BytesIO
from pathlib import Path
import os
import xml.etree.ElementTree as ET
import json
import warnings
warnings.simplefilter(action='ignore', category=pd.errors.PerformanceWarning)
from .gestion_relaciones import cargar_relaciones, es_cuenta_protegida, _parse_codigo_from_label

# Verificar que pandas esté correctamente importado
print(f"✅ Pandas versión: {pd.__version__}")

def diagnosticar_carga_reglas():
    """
    Función para diagnosticar si las reglas JSON se están cargando correctamente
    """
    import os
    import json
    
    print("\n=== DIAGNÓSTICO DE CARGA DE REGLAS JSON ===")
    
    # 1. Verificar directorio actual
    print(f"Directorio actual: {os.getcwd()}")
    
    # 2. Listar archivos en el directorio
    archivos = [f for f in os.listdir('.') if f.endswith('.json')]
    print(f"Archivos JSON encontrados: {archivos}")
    
    # 3. Verificar específicamente reglas_movimientos.json
    archivo_reglas = "reglas_movimientos.json"
    if os.path.exists(archivo_reglas):
        print(f"✅ {archivo_reglas} ENCONTRADO")
        try:
            with open(archivo_reglas, "r", encoding="utf-8") as f:
                reglas = json.load(f)
            print(f"✅ JSON válido con {len(reglas)} reglas")
            
            # Mostrar primeras 3 reglas
            print("Primeras 3 reglas:")
            for i, regla in enumerate(reglas[:3]):
                print(f"  {i+1}. {regla}")
            
            # Contar reglas "Si"
            reglas_si = [r for r in reglas if r["Tener en cuenta"].strip().lower() == "si"]
            print(f"✅ Reglas a aplicar (Si): {len(reglas_si)}")
            
            return reglas
            
        except Exception as e:
            print(f"❌ Error leyendo JSON: {e}")
            return None
    else:
        print(f"❌ {archivo_reglas} NO ENCONTRADO")
        
        # Buscar en otras ubicaciones
        rutas_alternativas = [
            os.path.join(os.path.dirname(__file__), archivo_reglas),
            os.path.join(".", archivo_reglas),
            os.path.join("..", archivo_reglas)
        ]
        
        for ruta in rutas_alternativas:
            if os.path.exists(ruta):
                print(f"✅ Encontrado en: {ruta}")
                return ruta
        
        print("❌ No encontrado en ninguna ubicación")
        return None
    

def cargar_reglas_movimientos():
    """
    Carga las reglas de movimientos desde el JSON de manera más robusta
    VERSIÓN CON MÁS DEBUG
    """
    try:
        print("\n=== INICIANDO CARGA DE REGLAS MOVIMIENTOS ===")
        
        # Buscar el archivo en varias ubicaciones posibles
        rutas_posibles = [
            "reglas_movimientos.json",
            os.path.join(os.path.dirname(__file__), "reglas_movimientos.json"),
            os.path.join(".", "reglas_movimientos.json")
        ]
        
        print(f"Directorio de trabajo: {os.getcwd()}")
        print(f"Directorio del script: {os.path.dirname(__file__)}")
        
        for i, ruta in enumerate(rutas_posibles, 1):
            print(f"Probando ruta {i}: {ruta}")
            if os.path.exists(ruta):
                print(f"✅ ARCHIVO ENCONTRADO en: {ruta}")
                with open(ruta, "r", encoding="utf-8") as f:
                    reglas = json.load(f)
                    
                print(f"✅ JSON cargado correctamente: {len(reglas)} reglas totales")
                
                # Construir set de combinaciones válidas
                reglas_validas = {
                    (reg["tipos de movimiento"], reg["tipo de transaccion"])  # Orden correcto
                    for reg in reglas
                    if reg["Tener en cuenta"].strip().lower() == "si"
                }
                
                print(f"✅ Chile: Reglas cargadas desde {ruta} - {len(reglas_validas)} combinaciones válidas")
                
                # Mostrar muestra de reglas válidas
                print("Muestra de reglas válidas:")
                for i, regla in enumerate(list(reglas_validas)[:5]):
                    print(f"  {i+1}. {regla[0]} + {regla[1]}")
                
                return reglas_validas
            else:
                print(f"❌ No encontrado en: {ruta}")
        
        print("⚠️ Chile: No se encontró reglas_movimientos.json en ninguna ubicación")
        print("⚠️ Chile: Usando reglas por defecto")
        return crear_reglas_por_defecto()
        
    except Exception as e:
        print(f"❌ Chile: Error cargando reglas: {e}")
        import traceback
        traceback.print_exc()
        return crear_reglas_por_defecto()

def crear_reglas_por_defecto():
    """
    Reglas por defecto actualizadas para Chile con todas las combinaciones necesarias
    """
    return {
        ('Tpv_Guarantee', 'Tpv_Guarantee'),
        ('REFUND', 'Payer Interest MX'),
        ('REFUND', 'Transactional'),
        ('REFUND', 'Transactional_Interes_cuota_simple'),
        ('PARTIAL_REFUND', 'Transactional'),
        ('PARTIAL_REFUND', 'Transactional - Not In ETL'),
        ('Guarantee_Fee', 'Transactional_Guarantee'),
        ('Guarantee_Fee', 'Discretionarys_Guarantee'),
        ('Guarantee_Fee', 'Transactional'),
        ('DISCRECIONAL', 'Discretionarys'),
        ('CHARGEBACK', 'Payer Interest MX'),
        ('CHARGEBACK', 'Transactional'),
        ('CHARGEBACK', 'Gross Settlement'),
        ('CAPTURE', 'Transactional'),  # AÑADIDO - CLAVE PARA TU CASO
        ('CAPTURE', 'Gross Settlement'),  # AÑADIDO
        ('AUTHORIZATION_AND_CAPTURE', 'Transactional'),
        ('AUTHORIZATION_AND_CAPTURE', 'Transactional_Interes_cuota_simple'),
        ('AUTHORIZATION_AND_CAPTURE', 'Payer Interest MX'),
        ('AUTHORIZATION_AND_CAPTURE', 'Gross Settlement'),  # AÑADIDO
        ('Revenue_fx', 'Revenue_fx'),  # AÑADIDO
        ('Costo Administrativo', 'Transactional'),  # AÑADIDO
        ('3DS_Fee', 'Discretionarys_Validation_3DS')  # AÑADIDO
    }

reglas_validas = cargar_reglas_movimientos()


def leer_archivo_universal(path):
    """
    Lee archivos de datos automaticamente detectando el formato REAL del archivo
    Versión SUPER ROBUSTA que maneja archivos corruptos y mal formateados
    """
    try:
        archivo = Path(path)
        
        if not archivo.exists():
            raise FileNotFoundError(f"El archivo no existe: {path}")
        
        extension = archivo.suffix.lower()
        print(f"Intentando leer archivo: {archivo.name} (extensión: {extension})")
        
        # Detectar formato real
        formato_real = detectar_formato_real(path)
        print(f"Formato real detectado: {formato_real}")
        
        # ESTRATEGIA MÚLTIPLE: Intentar varios enfoques
        return intentar_lectura_robusta(path, formato_real, extension)
    
    except Exception as e:
        raise ValueError(f"Error al leer el archivo: '{path}': {str(e)}")

def detectar_formato_real(path):
    """
    Detecta el formato real del archivo con análisis más profundo
    """
    try:
        with open(path, 'rb') as f:
            # Leer más bytes para mejor análisis
            primeros_bytes = f.read(100)
            
            # Detectar formato por contenido
            if primeros_bytes.startswith(b'PK\x03\x04'):
                return 'xlsx_zip'  # ZIP válido
            elif primeros_bytes.startswith(b'\xd0\xcf\x11\xe0'):
                return 'xls_ole'   # OLE2 válido
            elif primeros_bytes.startswith(b'<?xml'):
                # Es XML, pero ¿qué tipo?
                contenido_str = primeros_bytes.decode('utf-8', errors='ignore')
                if 'spreadsheetml' in contenido_str or 'worksheet' in contenido_str:
                    return 'xml_excel'  # XML de Excel
                else:
                    return 'xml_generico'
            elif any(sep in primeros_bytes for sep in [b',', b';', b'\t', b'|']):
                return 'csv'
            else:
                return 'desconocido'
                
    except Exception as e:
        print(f"Error detectando formato: {e}")
        return 'desconocido'
    
def leer_xml_como_excel(path):
    try:
        # Intenta leer directamente como XML
        return pd.read_html(path)[0]  # Lee la primera tabla del XML
    except Exception as e:
        print(f"No se pudo leer como XML: {e}")
        # Si falla, intenta parsear manualmente
        try:
            with open(path, 'r', encoding='utf-8') as f:
                contenido = f.read()
            # Extraer tablas del contenido XML
            return pd.read_html(contenido)[0]
        except:
            raise ValueError("El archivo XML no contiene tablas reconocibles")

def intentar_lectura_robusta(path, formato_real, extension):
    """
    Intenta leer el archivo con múltiples estrategias según el formato detectado
    """
    print(f"Aplicando estrategia para formato: {formato_real}")
    
    # Estrategia 1: Formato ZIP válido (xlsx normal)
    if formato_real == 'xlsx_zip':
        try:
            return leer_excel_moderno(path)
        except Exception as e1:
            print(f"❌ Falló lectura xlsx normal: {str(e1)[:50]}...")
    
    # Estrategia 2: Archivo OLE2 válido (xls normal)
    if formato_real == 'xls_ole':
        try:
            return leer_excel_antiguo(path)
        except Exception as e2:
            print(f"❌ Falló lectura xls normal: {str(e2)[:50]}...")
    
    # Estrategia 3: XML de Excel (archivo corrupto o mal exportado)
    if formato_real == 'xml_excel':
        try:
            return leer_xml_excel(path)
        except Exception as e3:
            print(f"❌ Falló lectura XML Excel: {str(e3)[:50]}...")
    
    # Estrategia 4: CSV
    if formato_real == 'csv' or extension == '.csv':
        try:
            return leer_csv(path)
        except Exception as e4:
            print(f"❌ Falló lectura CSV: {str(e4)[:50]}...")
    
    # Estrategia 5: FUERZA BRUTA - Probar todos los métodos
    print("🔄 Aplicando estrategia de fuerza bruta...")
    return fuerza_bruta_lectura(path)

def leer_xml_excel(path):
    """
    Intenta leer un archivo XML que contiene datos de Excel
    """
    print("Intentando leer como XML de Excel...")
    
    try:
        # Método 1: Intentar leer como HTML (a veces funciona)
        df = pd.read_html(path)[0]
        print("✅ Leído correctamente como HTML/XML")
        return df
    except:
        pass
    
    try:
        # Método 2: Leer como XML y parsear manualmente
        with open(path, 'r', encoding='utf-8') as f:
            contenido = f.read()
        
        # Buscar tabla en el XML
        if '<table>' in contenido.lower() or '<tr>' in contenido.lower():
            df = pd.read_html(contenido)[0]
            print("✅ Leído correctamente parseando XML con tabla")
            return df
    except:
        pass
    
    raise ValueError("No se pudo leer el archivo XML de Excel")

def fuerza_bruta_lectura(path):
    """
    Prueba TODOS los métodos posibles de lectura
    """
    encs = [None, 'latin-1', 'cp1252']  # None=default utf-8
    metodos = [
        # CSVs (varios separadores x varias codificaciones)
        *[(f"CSV con comas ({enc or 'utf-8'})",
           (lambda sep=',', enc=enc: pd.read_csv(path, sep=sep, encoding=enc, engine='python')))
          for enc in encs],
        *[(f"CSV con punto y coma ({enc or 'utf-8'})",
           (lambda sep=';', enc=enc: pd.read_csv(path, sep=sep, encoding=enc, engine='python')))
          for enc in encs],
        *[(f"CSV con tabulación ({enc or 'utf-8'})",
           (lambda sep='\t', enc=enc: pd.read_csv(path, sep=sep, encoding=enc, engine='python')))
          for enc in encs],
        # Automático de pandas
        ("CSV automático", lambda: pd.read_csv(path, sep=None, engine='python')),
        # Excel
        ("Excel moderno openpyxl", lambda: pd.read_excel(path, engine='openpyxl')),
        ("Excel antiguo xlrd",     lambda: pd.read_excel(path, engine='xlrd')),
        # HTML/XML
        ("HTML/XML tabla", lambda: pd.read_html(path)[0]),
        ("XML como texto con comas",        lambda: leer_como_texto_csv(path, ',')),
        ("XML como texto con punto y coma", lambda: leer_como_texto_csv(path, ';')),
        # Texto plano (detecta separador)
        ("Texto plano delimitado", lambda: leer_texto_delimitado(path)),
    ]

    errores = []
    for nombre, funcion in metodos:
        try:
            print(f"🔧 Probando: {nombre}")
            df = funcion()
            print(f"✅ Método exitoso: {nombre}")
            return df
        except Exception as e:
            msg = str(e)
            print(f"❌ Falló {nombre}: {msg[:80]}")
            errores.append(f"{nombre}: {msg}")

    raise ValueError("Ningún método funcionó. Errores:\n" + "\n".join(errores[:5]))

def leer_como_texto_csv(path, separador):
    """
    Lee el archivo como texto y lo trata como CSV
    """
    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
        contenido = f.read()
    
    # Buscar líneas que parezcan datos
    lineas = contenido.split('\n')
    lineas_datos = []
    
    for linea in lineas:
        if separador in linea and not linea.strip().startswith('<'):
            lineas_datos.append(linea)
    
    if len(lineas_datos) < 2:
        raise ValueError("No se encontraron datos delimitados")
    
    # Crear archivo temporal y leer como CSV
    datos_csv = '\n'.join(lineas_datos)
    from io import StringIO
    return pd.read_csv(StringIO(datos_csv), sep=separador)

def leer_texto_delimitado(path):
    """
    Intenta leer archivo como texto delimitado detectando separador
    """
    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
        muestra = f.read(2000)
    
    # Detectar separador más común
    separadores = [',', ';', '\t', '|']
    contador_sep = {sep: muestra.count(sep) for sep in separadores}
    sep_mejor = max(contador_sep, key=contador_sep.get)
    
    if contador_sep[sep_mejor] < 5:
        raise ValueError("No se detectó separador válido")
    
    return pd.read_csv(path, sep=sep_mejor, encoding='utf-8', on_bad_lines='skip')

def leer_csv(path):
    """
    Lee un archivo CSV con múltiples intentos
    """
    separadores = [',', ';', '\t', '|']
    codificaciones = ['utf-8', 'latin1', 'iso-8859-1', 'cp1252']
    
    for encoding in codificaciones:
        for sep in separadores:
            try:
                df = pd.read_csv(path, sep=sep, encoding=encoding, on_bad_lines='skip')
                if df.shape[1] > 1 and len(df) > 0:
                    print(f"CSV leído con separador '{sep}' y codificación '{encoding}'")
                    return df
            except:
                continue
    
    raise ValueError("No se pudo leer como CSV")

def leer_excel_moderno(path):
    """
    Lee archivo Excel moderno con manejo de errores
    """
    try:
        df = pd.read_excel(path, engine='openpyxl')
        print(f"Excel moderno leído correctamente: {Path(path).name}")
        return df
    except Exception as e:
        raise ValueError(f"Error al leer Excel moderno: {str(e)}")

def leer_excel_antiguo(path):
    """
    Lee archivo Excel antiguo con manejo de errores
    """
    try:
        df = pd.read_excel(path, engine='xlrd')
        print("Excel antiguo leído correctamente con xlrd")
        return df
    except Exception as e:
        raise ValueError(f"Error al leer Excel antiguo: {str(e)}")

def info_archivo(path):
    """
    Obtiene información detallada del archivo
    """
    try:
        archivo = Path(path)
        tamaño_bytes = archivo.stat().st_size
        tamaño_mb = round(tamaño_bytes / (1024 * 1024), 2)
        formato_real = detectar_formato_real(path)
        
        # Información adicional
        info_extra = {}
        try:
            with open(path, 'rb') as f:
                primeros_20 = f.read(20)
                info_extra['primeros_bytes'] = primeros_20.hex()[:20]
        except:
            pass
        
        return {
            'nombre': archivo.name,
            'extension': archivo.suffix.lower(),
            'formato_real': formato_real,
            'tamaño_mb': tamaño_mb,
            'ruta': str(archivo.absolute()),
            'extra': info_extra
        }
    except Exception as e:
        return {
            'nombre': 'Desconocido',
            'extension': '.unknown',
            'formato_real': 'error',
            'tamaño_mb': 0,
            'ruta': path,
            'error': str(e)
        }

def diagnosticar_archivo_completo(path):
    """
    Diagnóstico completo de un archivo problemático
    """
    print(f"\n=== DIAGNÓSTICO COMPLETO: {Path(path).name} ===")
    
    try:
        # Información básica
        info = info_archivo(path)
        for key, value in info.items():
            print(f"{key}: {value}")
        
        # Muestra del contenido
        print("\n--- CONTENIDO (primeros 200 caracteres) ---")
        try:
            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                muestra = f.read(200)
                print(repr(muestra))
        except:
            with open(path, 'rb') as f:
                muestra_bytes = f.read(50)
                print(f"Contenido binario: {muestra_bytes.hex()}")
        
        print("=== FIN DIAGNÓSTICO ===\n")
        
    except Exception as e:
        print(f"Error en diagnóstico: {e}")

# Función de prueba rápida
def test_archivo(path):
    """
    Función para probar la lectura de un archivo específico
    """
    print(f"\n🧪 PROBANDO ARCHIVO: {path}")
    try:
        diagnosticar_archivo_completo(path)
        df = leer_archivo_universal(path)
        print(f"✅ ÉXITO! Shape: {df.shape}")
        print(f"Columnas: {list(df.columns)}")
        return df
    except Exception as e:
        print(f"❌ ERROR FINAL: {e}")
        return None

def procesar_netsuite_cl(df_ns):
    """
    Procesa el archivo de NetSuite para Chile
    - Cambia 'PL Medio Pago' de '- None -' a 'Revenue_fx' si 'Memo (Main)' contiene 'Ingresos FX'
    - También incluye 'Costo Administrativo' como en Panamá
    """
    df_processed = df_ns.copy()

    # Asegurar que las columnas existen
    df_processed['Memo (Main)'] = df_processed['Memo (Main)'].astype(str).fillna('')
    df_processed['PL Medio Pago'] = df_processed.get('PL Medio Pago', '- None -').astype(str).fillna('- None -')

    # CAMBIO 1: Ingresos FX → Revenue_fx
    mask_fx = df_processed['Memo (Main)'].str.contains('Ingresos FX', case=False, na=False)
    df_processed.loc[mask_fx, 'PL Medio Pago'] = 'Revenue_fx'
    print(f"🧾 Cambios por Ingresos FX: {mask_fx.sum()}")

    # CAMBIO 2: Costo Administrativo
    mask_admin = df_processed['Memo (Main)'].str.contains('Costo Administrativo', case=False, na=False)
    df_processed.loc[mask_admin, 'PL Medio Pago'] = 'Costo Administrativo'
    print(f"🧾 Cambios por Costo Administrativo: {mask_admin.sum()}")

    # CAMBIO 3: Mandatos de Marcas
    mask_mandatos = df_processed['Memo (Main)'].str.contains('Mandato de Marcas', case=False, na=False)
    df_processed.loc[mask_mandatos, 'PL Medio Pago'] = 'Mandato de Marcas'
    print(f"🧾 Cambios por Mandato de Marcas: {mask_mandatos.sum()}")

    df_processed = mapear_cuentas_contables(df_processed)

    return df_processed


def comparar_bbdd_netsuite(df_bbdd, df_ns):
    # --- Lista oficial de cuentas ---
    cuentas_oficiales = [
        "42001 Agregador - Ingresos (PSP) : Comision Por Transaccion Agregador",
        "42003 Agregador - Ingresos (PSP) : Comision Transferencias",
        "42039 Agregador - Ingresos Gross Settlement",
        "42002 Agregador - Ingresos (PSP) : Comision Por Financiacion Agregador",
        "43009 Maf : Servicio fee 3DS (PSP)",
        "43008 Maf : Cobro Administrativo por Inactividad Cuenta Virtual",
        "44007 Otros Ingresos por Ventas : Otros ingresos por recuperaciones",
        "43002 Maf : Honorario Por Servicio Mensual",
        "44005 Otros Ingresos por Ventas : Ingresos por cargos Intercompañias",
        "41001 Gateway (TSP) : Comision Por Transaccion Gateway",
        "43001 Maf : Validaciones",
        "44002 Otros Ingresos por Ventas : Servicios De Hosting",
        "43010 Maf : Honorarios por recaudos en plataforma MCA"
    ]
    codigos_cuentas = [c.split()[0] for c in cuentas_oficiales]  # Solo el número
    
    # --- 1. Preparar BBDD ---
    df_bbdd_cod = df_bbdd.copy()
    cuentas_cols = [col for col in df_bbdd_cod.columns if any(col.startswith(cod) for cod in codigos_cuentas)]
    
    # Pasar de ancho a largo para identificar cuentas con valor
    df_bbdd_cod = df_bbdd_cod.melt(id_vars=[c for c in df_bbdd_cod.columns if c not in cuentas_cols],
                                   value_vars=cuentas_cols,
                                   var_name='CuentaContable',
                                   value_name='Monto')
    df_bbdd_cod = df_bbdd_cod[df_bbdd_cod['Monto'] != 0]
    df_bbdd_cod['CodigoCuenta'] = df_bbdd_cod['CuentaContable'].str.extract(r'(\d{5})')
    
    # --- 2. Preparar NetSuite ---
    df_ns_cod = df_ns.copy()
    df_ns_cod['CodigoCuenta'] = df_ns_cod['Account'].astype(str).str.extract(r'(\d{5})')
    
    # --- 3. Merge how='outer' ---
    comparacion = pd.merge(df_bbdd_cod, df_ns_cod, on='CodigoCuenta', how='outer', suffixes=('_BBDD', '_NS'))
    
    return comparacion




def mapear_cuentas_contables(df):
    """
    Mapea las cuentas contables tanto para BBDD como para NetSuite
    usando reglas específicas de cada fuente.
    """

    if 'tipos_de_movimiento' in df.columns:
        # === Mapeo para BBDD ===
        # 42003 solo ACH
        mask_42003 = (
            (df['tipos_de_movimiento'].eq('ACH')) &
            (df['total_commision'].notna())
        )
        df.loc[mask_42003, 'Cuenta Contable'] = '42003 Agregador - Ingresos (PSP) : Comision Transferencias'

        # 42040 Revenue_fx
        mask_42040 = (
            (df['tipos_de_movimiento'].eq('Revenue_fx')) &
            (df['total_commision'].notna())
        )
        df.loc[mask_42040, 'Cuenta Contable'] = '42040 Agregador - Ingresos (PSP) : Comision transferencias FX'

        mask_42039 = df['modelo'].eq('Gross Settlement')
        df.loc[mask_42039, 'Cuenta Contable'] = '42039 Agregador - Ingresos Gross Settlement'

        mask_42002 = df['tipos_de_movimiento'].isin([
            'months_without_interest_commision',
            'fee_for_promotion_months_without_interest',
            'payer_interest',
            'merchant_interest'
        ])
        df.loc[mask_42002, 'Cuenta Contable'] = '42002 Agregador - Ingresos (PSP) : Comision Por Financiacion Agregador'

        mask_43009 = df['tipos_de_movimiento'].eq('3DS_Fee')
        df.loc[mask_43009, 'Cuenta Contable'] = '43009 Maf : Servicio fee 3DS (PSP)'

        mask_43008 = df['tipos_de_movimiento'].eq('Costo Administrativo')
        df.loc[mask_43008, 'Cuenta Contable'] = '43008 Maf : Cobro Administrativo por Inactividad Cuenta Virtual'

        mask_44007 = df['tipos_de_movimiento'].isin(['Mandato de Marcas', 'Cobro por Reintentos'])
        df.loc[mask_44007, 'Cuenta Contable'] = '44007 Otros Ingresos por Ventas : Otros ingresos por recuperaciones'

        mask_42001 = (
            (df['modelo'].eq('PSP')) &
            (df['tipos_de_movimiento'].isin([
                'Tpv_Guarantee', 'REFUND', 'PARTIAL_REFUND',
                'Guarantee_Fee', 'DISCRECIONAL', 'CHARGEBACK',
                'CAPTURE', 'AUTHORIZATION_AND_CAPTURE'
            ]))
        )
        df.loc[mask_42001, 'Cuenta Contable'] = '42001 Agregador - Ingresos (PSP) : Comision Por Transaccion Agregador'

    elif 'Account' in df.columns:
        # === Mapeo para NetSuite ===
        df.loc[df['Account'].astype(str).str.contains('42003', na=False), 'Cuenta Contable'] = '42003 Agregador - Ingresos (PSP) : Comision Transferencias'
        df.loc[df['Account'].astype(str).str.contains('42039', na=False), 'Cuenta Contable'] = '42039 Agregador - Ingresos Gross Settlement'
        df.loc[df['Account'].astype(str).str.contains('42002', na=False), 'Cuenta Contable'] = '42002 Agregador - Ingresos (PSP) : Comision Por Financiacion Agregador'
        df.loc[df['Account'].astype(str).str.contains('43009', na=False), 'Cuenta Contable'] = '43009 Maf : Servicio fee 3DS (PSP)'
        df.loc[df['Account'].astype(str).str.contains('43008', na=False), 'Cuenta Contable'] = '43008 Maf : Cobro Administrativo por Inactividad Cuenta Virtual'
        df.loc[df['Account'].astype(str).str.contains('44007', na=False), 'Cuenta Contable'] = '44007 Otros Ingresos por Ventas : Otros ingresos por recuperaciones'
        df.loc[df['Account'].astype(str).str.contains('42001', na=False), 'Cuenta Contable'] = '42001 Agregador - Ingresos (PSP) : Comision Por Transaccion Agregador'

    return df

def crear_reglas_exclusion_cl():
    """
    Crea las reglas de exclusión para Chile basadas en tipos_de_movimiento y tipo_de_transaccion
    """
    reglas_exclusion = {
        ('Tpv_Guarantee', 'Tpv_Guarantee'): True,
        ('Revenue_fx', 'Discretionarys'): False,
        ('Revenue_fx', 'Revenue_fx'): False,
        ('REFUND', 'Gross Settlement'): False,
        ('REFUND', 'Payer Interest MX'): True,
        ('REFUND', 'Transactional'): True,
        ('REFUND', 'Transactional_Interes_cuota_simple'): True,
        ('PARTIAL_REFUND', 'Transactional'): True,
        ('PARTIAL_REFUND', 'Gross Settlement'): False,
        ('PARTIAL_REFUND', 'Transactional - Not In ETL'): True,
        ('Mandato de Marcas', 'Discretionarys'): False,
        ('Guarantee_Tpv', 'Transactional'): False,
        ('Guarantee_Fee', 'Transactional_Guarantee'): True,
        ('Guarantee_Fee', 'Discretionarys_Guarantee'): True,
        ('Guarantee_Fee', 'Transactional'): True,
        ('DISCRECIONAL', 'Discretionarys'): True,
        ('Costo Administrativo', 'Transactional'): False,
        ('Costo Administrativo', 'Discretionarys'): False,
        ('Cobro por Reintentos', 'Discretionarys'): False,
        ('CHARGEBACK', 'Payer Interest MX'): True,
        ('CHARGEBACK', 'Gross Settlement'): False,
        ('CHARGEBACK', 'Transactional'): True,
        ('CAPTURE', 'Gross Settlement'): False,
        ('CAPTURE', 'Transactional'): True,
        ('AUTHORIZATION_AND_CAPTURE', 'Gross Settlement'): False,
        ('AUTHORIZATION_AND_CAPTURE', 'Transactional'): True,
        ('AUTHORIZATION_AND_CAPTURE', 'Transactional_Interes_cuota_simple'): True,
        ('AUTHORIZATION_AND_CAPTURE', 'Payer Interest MX'): True,
        ('ACH', 'Payout'): False,
        ('3DS_Fee', 'Discretionarys_Validation_3DS'): False,
        ('3DS_Fee', 'Discretionarys'): False,
    }
    
    return reglas_exclusion

def clasificar_cuentas_contables_cl(df_bbdd):
    """
    Clasifica las transacciones en cuentas contables según las reglas definidas para Chile.
    Mantiene estructura original pero con reglas integradas y optimizadas.
    VERSIÓN ORIGINAL SIN RELACIONES PERSONALIZADAS
    """
    df_clasificado = df_bbdd.copy()

    print("=== INICIANDO CLASIFICACIÓN DE CUENTAS CONTABLES CHILE ===")

    # Verificar y crear columnas clave
    columnas_numericas = [
        'total_commision', 'pol_comision', 'payer_commission',
        'comision_ach', 'months_without_interest_commision',
        'fee_for_promotion_months_without_interest', 'payer_interest', 'merchant_interest'
    ]
    for col in columnas_numericas:
        if col not in df_clasificado.columns:
            df_clasificado[col] = 0.0
        df_clasificado[col] = pd.to_numeric(df_clasificado[col], errors='coerce').fillna(0)

    # Asegurar columnas de texto
    for col in ['tipos_de_movimiento', 'tipo_de_transaccion', 'modelo', 'payment_method_type']:
        if col not in df_clasificado.columns:
            df_clasificado[col] = ''
        df_clasificado[col] = df_clasificado[col].astype(str).fillna('')

    # Inicializar columnas de cuentas contables
    cuentas = [
        '42001_Comision_Transaccion', '42002_Comision_Financiacion', '42003_Comision_Transferencias',
        '42039_Gross_Settlement', '43008_Costo_Administrativo', '43009_Fee_3DS', '44007_Otros_Ingresos',
        '42040_Comision_transferencias_FX'
    ]
    for cuenta in cuentas:
        df_clasificado[cuenta] = 0.0

    registros_42001_aplicados = 0

    # Reglas (LÓGICA ORIGINAL EXACTA)
    for idx, row in df_clasificado.iterrows():
        tipo_mov = row['tipos_de_movimiento'].strip()
        tipo_tx = row['tipo_de_transaccion'].strip()
        modelo = row['modelo'].strip()
        payment_method = row['payment_method_type'].strip()

        # 42003 - Comision Transferencias (ACH o Revenue_fx)
# 42003 - Comision Transferencias (solo ACH)
        if tipo_mov == 'ACH':
            if payment_method == 'COMACH':
                valor = row['comision_ach']
            else:
                valor = row['total_commision']
            df_clasificado.at[idx, '42003_Comision_Transferencias'] = valor

        # 42040 - Comision transferencias FX (Revenue_fx)
        if tipo_mov == 'Revenue_fx':
            # Para FX, usa total_commision (ajusta si quieres otra fuente)
            valor_fx = row['total_commision']
            df_clasificado.at[idx, '42040_Comision_transferencias_FX'] = valor_fx

        # 42039 - Gross Settlement
        if modelo == 'Gross Settlement':
            df_clasificado.at[idx, '42039_Gross_Settlement'] = (
                row['months_without_interest_commision'] +
                row['fee_for_promotion_months_without_interest'] +
                row['payer_interest'] +
                row['merchant_interest']
            )

        # 42002 - Comision Por Financiacion
        df_clasificado.at[idx, '42002_Comision_Financiacion'] = (
            row['months_without_interest_commision'] +
            row['fee_for_promotion_months_without_interest'] +
            row['payer_interest'] +
            row['merchant_interest']
        )

        # 43009 - Fee 3DS
        if tipo_mov == '3DS_Fee':
            df_clasificado.at[idx, '43009_Fee_3DS'] = row['total_commision']

        # 43008 - Costo Administrativo
        if tipo_mov == 'Costo Administrativo':
            df_clasificado.at[idx, '43008_Costo_Administrativo'] = row['total_commision']

        # 44007 - Otros ingresos por recuperaciones
        if tipo_mov in ['Mandato de Marcas', 'Cobro por Reintentos']:
            df_clasificado.at[idx, '44007_Otros_Ingresos'] = row['total_commision']

        # 42001 - Comision Por Transaccion (PSP + combinaciones válidas)
        if modelo == 'PSP' and (tipo_mov, tipo_tx) in reglas_validas:
            valor = row['payer_commission'] + row['pol_comision']
            if valor != 0:
                df_clasificado.at[idx, '42001_Comision_Transaccion'] = valor
                registros_42001_aplicados += 1

    print(f"✅ Chile: Clasificación completada. Registros 42001 aplicados: {registros_42001_aplicados}")
    return df_clasificado

from .gestion_relaciones import cargar_relaciones, es_cuenta_protegida, _parse_codigo_from_label
PROTECTED_ACCOUNTS_CL = {"42001", "42002"}  # amplía si tienes más

def aplicar_relaciones_reclasificacion(df, pais="CL"):
    """
    Reclasifica filas según relaciones dinámicas:
    - Actualiza 'Cuenta Contable' (label completo) y, si tienes 'cuenta' (código), también.
    - Respeta cuentas protegidas (no mueve lo que ya cayó allí).
    """
    rels = [r for r in cargar_relaciones() if (r.get("pais") or "CL").upper() == (pais or "CL").upper()]
    campos_servicio = ["tipos_de_movimiento","tipo_de_transaccion","medio_de_pago","payment_method_type"]

    if 'Cuenta Contable' not in df.columns:
        df['Cuenta Contable'] = ''

    for r in rels:
        servicio = (r.get("servicio") or "").strip()
        label = (r.get("cuenta_label") or "").strip()
        if not servicio or not label: 
            continue
        if es_cuenta_protegida(label, pais): 
            continue

        codigo = _parse_codigo_from_label(label)
        mask_serv = False
        for c in campos_servicio:
            if c in df.columns:
                mask_serv = mask_serv | (df[c].astype(str).str.strip().str.lower() == servicio.lower())

        # no mover si ya está en protegidas
        mask_prot = False
        if 'Cuenta Contable' in df.columns:
            mask_prot = df['Cuenta Contable'].astype(str).str[:5].isin(PROTECTED_ACCOUNTS_CL)

        mask = mask_serv & ~mask_prot
        df.loc[mask, 'Cuenta Contable'] = label
        if 'cuenta' in df.columns and codigo:
            df.loc[mask, 'cuenta'] = codigo

    return df

def label_to_wide_col(label: str) -> str:
    """
    '42040 Agregador - Ingresos (PSP) : Comision transferencias FX'
    -> '42040_Comision_transferencias_FX'
    """
    m = re.match(r"^\s*(\d{4,5})", str(label))
    codigo = m.group(1) if m else "00000"
    # toma lo que está después de ':' si existe, si no, el resto del nombre
    parte = str(label).split(":", 1)[-1] if ":" in str(label) else str(label)
    slug = "_".join(re.findall(r"[A-Za-z0-9]+", parte)).strip("_")
    return f"{codigo}_{slug}" if slug else codigo


# --- NUEVO motor opcional de reglas v2 (no reemplaza tu lógica; la complementa) ---
def aplicar_reglas_v2(df, reglas, pais="CL"):
    objetivo = "Cuenta Contable"     # si algún reporte tuyo agrupa por otra col, cámbiala aquí
    if objetivo not in df.columns:
        df[objetivo] = ""

    # Reusar las protegidas que ya definiste arriba
    protegidas = PROTECTED_ACCOUNTS_CL

    def prot_mask(d): 
        # no muevas filas que ya están en cuentas protegidas
        return d[objetivo].astype(str).str[:5].isin(protegidas)

    base_mask_no_prot = ~prot_mask(df)

    # filtra por país y prioridad
    reglas = [r for r in reglas if r.get("enabled", True) and (r.get("pais","CL").upper()==(pais or "CL").upper())]
    reglas.sort(key=lambda r: r.get("priority", 100))  # menor = más específica

    for r in reglas:
        m = base_mask_no_prot

        # equals (AND)
        eq = (r.get("match",{}) or {}).get("equals",{}) or {}
        for campo, valores in eq.items():
            if campo in df.columns:
                v = [str(x).strip().lower() for x in valores]
                m = m & (df[campo].astype(str).str.strip().str.lower().isin(v))

        # contains_any (OR por campo, AND entre campos)
        cont = (r.get("match",{}) or {}).get("contains_any",{}) or {}
        for campo, substrs in cont.items():
            if campo in df.columns:
                submask = False
                for s in substrs:
                    submask = submask | df[campo].astype(str).str.contains(str(s), case=False, na=False)
                m = m & submask

        if not m.any():
            continue

        action = r.get("action",{}) or {}
        route = action.get("route")

        if route == "assign":
            label = (action.get("assign_to") or "").strip()
            if label:
                df.loc[m, objetivo] = label
                # si además tienes columna 'cuenta' numérica, llena el código
                codigo = re.match(r"^\s*(\d{4,5})", label)
                if codigo is not None and "cuenta" in df.columns:
                    df.loc[m, "cuenta"] = codigo.group(1)
            # no volver a tocar filas ya asignadas
            base_mask_no_prot = base_mask_no_prot & ~m

        elif route == "split":
            # reparte total_commision entre columnas wide según porcentajes
            for item in action.get("split", []):
                label = item["account"]
                col = label_to_wide_col(label)
                if col not in df.columns:
                    df[col] = 0.0
                df.loc[m, col] = df.loc[m, col] + pd.to_numeric(df.loc[m, "total_commision"], errors="coerce").fillna(0) * (float(item["percent"])/100.0)
            base_mask_no_prot = base_mask_no_prot & ~m

    return df


def validar_reglas_json():
    """
    Función para validar que las reglas JSON están bien estructuradas
    """
    try:
        print("\n=== VALIDACIÓN DE REGLAS JSON CHILE ===")
        
        # Verificar archivo
        if not os.path.exists("reglas_movimientos.json"):
            print("❌ Archivo reglas_movimientos.json no encontrado")
            return False
        
        # Cargar y validar estructura
        with open("reglas_movimientos.json", "r", encoding="utf-8") as f:
            reglas = json.load(f)
        
        if not isinstance(reglas, list):
            print("❌ El JSON debe ser una lista")
            return False
        
        campos_requeridos = ["tipo de transaccion", "tipos de movimiento", "Tener en cuenta"]
        reglas_si = 0
        reglas_no = 0
        
        for i, regla in enumerate(reglas):
            # Verificar campos requeridos
            for campo in campos_requeridos:
                if campo not in regla:
                    print(f"❌ Regla {i+1}: falta campo '{campo}'")
                    return False
            
            # Contar reglas
            if regla["Tener en cuenta"].strip().lower() == "si":
                reglas_si += 1
            else:
                reglas_no += 1
        
        print(f"✅ JSON válido: {len(reglas)} reglas totales")
        print(f"✅ Reglas a aplicar (Si): {reglas_si}")
        print(f"✅ Reglas a excluir (No): {reglas_no}")
        
        # Mostrar muestra de reglas que se aplicarán
        print("\nReglas que se aplicarán para 42001:")
        for i, regla in enumerate([r for r in reglas if r["Tener en cuenta"].strip().lower() == "si"][:10]):
            print(f"  {i+1}. {regla['tipo de transaccion']} + {regla['tipos de movimiento']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error validando reglas: {e}")
        return False

def conciliar_archivos_cl(path_bbdd, path_ns):
    """
    Función principal para conciliar archivos de Chile - CORREGIDA
    """
    print("=== INICIANDO CONCILIACIÓN CHILE ===")
    
    try:
        # Leer archivos
        print("Leyendo archivo BBDD Chile...")
        df_bbdd = leer_archivo_universal(path_bbdd)
        print(f"BBDD Chile cargada: {len(df_bbdd)} registros, {len(df_bbdd.columns)} columnas")
        
        try:
            if os.path.exists("rules_v2.json"):
                with open("rules_v2.json", "r", encoding="utf-8") as f:
                    reglas_v2 = json.load(f)
                df_bbdd = aplicar_reglas_v2(df_bbdd, reglas_v2, pais="CL")
                print("✅ Reglas v2 aplicadas (JSON)")
            else:
                print("ℹ️ Sin rules_v2.json: se omite motor v2")
        except Exception as e:
            print(f"⚠️ Error aplicando reglas v2: {e}")

        # (tu lógica actual de CRUD simple por servicio → cuenta_label)
        try:
            df_bbdd = aplicar_relaciones_reclasificacion(df_bbdd, pais="CL")
        except Exception as e:
            print(f"⚠️ Reclas relaciones CL: {e}")

        print("Clasificando BBDD Chile en cuentas contables...")
        df_bbdd_clasificado = clasificar_cuentas_contables_cl(df_bbdd)
        
        if df_bbdd.empty:
            print("❌ Chile: El archivo BBDD está vacío")
            return {
                'medios_pago': pd.DataFrame(),
                'cuentas_contables': pd.DataFrame(),
                'conciliacion_concepto': pd.DataFrame(),
                'bbdd_original': df_bbdd,
                'bbdd_clasificado': pd.DataFrame(),
                'netsuite_procesado': pd.DataFrame()
            }
        try:
            df_bbdd = aplicar_relaciones_reclasificacion(df_bbdd, pais="CL")
        except Exception as e:
            print(f"⚠️ Reclas relaciones CL: {e}")

        print("Clasificando BBDD Chile en cuentas contables...")
        df_bbdd_clasificado = clasificar_cuentas_contables_cl(df_bbdd)
        
        print("Leyendo archivo NetSuite Chile...")
        df_ns = leer_archivo_universal(path_ns)
        print(f"NetSuite Chile cargado: {len(df_ns)} registros, {len(df_ns.columns)} columnas")
        
        if df_ns.empty:
            print("❌ Chile: El archivo NetSuite está vacío")
            return {
                'medios_pago': pd.DataFrame(),
                'cuentas_contables': pd.DataFrame(),
                'conciliacion_concepto': pd.DataFrame(),
                'bbdd_original': df_bbdd,
                'bbdd_clasificado': pd.DataFrame(),
                'netsuite_procesado': pd.DataFrame()
            }
        
        # Procesar NetSuite
        print("Procesando NetSuite Chile...")
        df_ns_procesado = procesar_netsuite_cl(df_ns)
        
        # Clasificar BBDD en cuentas contables
        print("Clasificando BBDD Chile en cuentas contables...")
        df_bbdd_clasificado = clasificar_cuentas_contables_cl(df_bbdd)
        
        # Realizar conciliaciones
        print("Realizando conciliación de medios de pago Chile...")
        try:
            conciliacion_medios = conciliar_medios_pago_cl(df_bbdd, df_ns_procesado)
            print(f"✅ Conciliación medios de pago: {len(conciliacion_medios)} registros")
        except Exception as e:
            print(f"❌ Error en conciliación de medios de pago Chile: {str(e)}")
            import traceback
            traceback.print_exc()
            conciliacion_medios = pd.DataFrame()
        
        print("Realizando conciliación de cuentas contables Chile...")
        try:
            conciliacion_cuentas = conciliar_cuentas_contables_cl(df_bbdd_clasificado, df_ns_procesado)
            print(f"✅ Conciliación cuentas contables: {len(conciliacion_cuentas)} registros")
        except Exception as e:
            print(f"❌ Error en conciliación de cuentas contables Chile: {str(e)}")
            import traceback
            traceback.print_exc()
            conciliacion_cuentas = pd.DataFrame()
        
        print("Realizando conciliación por concepto Chile...")
        try:
            resultado_concepto = conciliacion_concepto_cl(df_bbdd_clasificado, df_ns_procesado)
            print(f"✅ Conciliación por concepto: {len(resultado_concepto)} registros")
        except Exception as e:
            print(f"❌ Error en conciliación por concepto Chile: {str(e)}")
            import traceback
            traceback.print_exc()
            resultado_concepto = pd.DataFrame()
        
        # Crear resumen
        resumen = {
            'medios_pago': conciliacion_medios,
            'cuentas_contables': conciliacion_cuentas,
            'conciliacion_concepto': resultado_concepto,
            'bbdd_original': df_bbdd,
            'bbdd_clasificado': df_bbdd_clasificado,
            'netsuite_procesado': df_ns_procesado
        }
        
        print("=== CONCILIACIÓN CHILE COMPLETADA ===")
        print(f"Medios de pago: {len(conciliacion_medios)} registros")
        print(f"Cuentas contables: {len(conciliacion_cuentas)} registros")
        print(f"Conciliación por concepto: {len(resultado_concepto)} registros")
        
        return resumen
        
    except Exception as e:
        print(f"❌ Error durante la conciliación Chile: {str(e)}")
        import traceback
        traceback.print_exc()
        # Devolver estructura vacía pero consistente
        return {
            'medios_pago': pd.DataFrame(),
            'cuentas_contables': pd.DataFrame(),
            'conciliacion_concepto': pd.DataFrame(),
            'bbdd_original': pd.DataFrame(),
            'bbdd_clasificado': pd.DataFrame(),
            'netsuite_procesado': pd.DataFrame()
        }



def conciliar_medios_pago_cl(df_bbdd, df_ns):
    """
    Concilia medios de pago entre BBDD y NetSuite para Chile.
    Normaliza IDs/medios de pago, respeta Revenue_fx y ordena resultados.
    Excluye la fila 'Overall Total' que NetSuite agrega como sumatoria.
    """
    import pandas as pd
    import unicodedata

    print("Iniciando conciliación de medios de pago Chile...")

    # ---------------------------
    # Helpers de normalización
    # ---------------------------
    def _strip_accents(s):
        if s is None or (isinstance(s, float) and pd.isna(s)):
            return None
        s = str(s)
        s = ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')
        return s

    def norm_account(x):
        if pd.isna(x):
            return None
        s = str(x).strip()
        if s.lower() in {"nan", "none", ""}:
            return None
        s = s.replace(",", "")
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

    MAP_MEDIOS = {
        "MASTERCARD": "MASTERCARD",
        "MASTER CARD": "MASTERCARD",
        "MC": "MASTERCARD",
        "VISA": "VISA",
        "AMEX": "AMEX",
        "AMERICAN EXPRESS": "AMEX",
        "MANDATO DE MARCAS": "MANDATO DE MARCAS",
        "MANDATO MARCAS": "MANDATO DE MARCAS",
        "MANDATE": "MANDATO DE MARCAS",
        "REVENUE_FX": "REVENUE_FX",
        "REVENUE-FX": "REVENUE_FX",
        "REVENUE FX": "REVENUE_FX",
        "- NONE -": "- NONE -",
        "NONE": "- NONE -",
        "SIN MEDIO": "- NONE -",
    }

    def norm_medio(x):
        if pd.isna(x):
            return ""
        s = _strip_accents(str(x)).strip().upper()
        s = " ".join(s.split())
        return MAP_MEDIOS.get(s, s)

    # ---------------------------
    # Detectar columnas BBDD
    # ---------------------------
    if 'cuenta_id' not in df_bbdd.columns:
        for alt in ['merchant_id', 'id_merchant', 'cuenta', 'account_id']:
            if alt in df_bbdd.columns:
                df_bbdd['cuenta_id'] = df_bbdd[alt]
                break
    if 'cuenta_id' not in df_bbdd.columns:
        raise ValueError("Chile: No se encontró cuenta_id en BBDD ni alternativas.")

    if 'total_commision' not in df_bbdd.columns:
        for alt in ['comision', 'commission', 'valor', 'amount', 'monto']:
            if alt in df_bbdd.columns:
                df_bbdd['total_commision'] = df_bbdd[alt]
                break
    if 'total_commision' not in df_bbdd.columns:
        raise ValueError("Chile: No se encontró total_commision en BBDD ni alternativas.")

    col_medio_bbdd = None
    for c in ['medio_de_pago', 'metodo_de_pago', 'payment_method', 'payment_method_type']:
        if c in df_bbdd.columns:
            col_medio_bbdd = c
            break
    if not col_medio_bbdd:
        raise ValueError("Chile: No se encontró columna de medio de pago en BBDD.")

    # Normalizar BBDD
    df_bbdd = df_bbdd.copy()
    df_bbdd['cuenta_id_norm'] = df_bbdd['cuenta_id'].map(norm_account)
    df_bbdd['medio_norm'] = df_bbdd[col_medio_bbdd].map(norm_medio)
    df_bbdd['total_commision'] = pd.to_numeric(df_bbdd['total_commision'], errors='coerce').fillna(0)

    bbdd_agrupado = (
        df_bbdd
        .groupby(['cuenta_id_norm', 'medio_norm'], dropna=False)
        .agg(Valor_BBDD=('total_commision', 'sum'))
        .reset_index()
        .rename(columns={'cuenta_id_norm': 'cuenta_id', 'medio_norm': 'Medio_Pago_BBDD'})
    )

    # ---------------------------
    # Detectar columnas NetSuite
    # ---------------------------
    df_ns = df_ns.copy()
    map_req = {
        'PL Cuenta Interfaz': ['PL Cuenta Interfaz', 'Cuenta Interfaz', 'Account ID', 'Merchant ID', 'cuenta_id'],
        'PL Medio Pago': ['PL Medio Pago', 'Medio Pago', 'Payment Method', 'Metodo Pago'],
        'Sum of Subtotal': ['Sum of Subtotal', 'Sum of Total', 'Subtotal', 'Total', 'Amount', 'Monto', 'Valor', 'Valor Neto'],
        'Document Number': ['Document Number', 'Número Documento', 'Documento', 'Numero Documento'],
    }
    for target, alts in map_req.items():
        if target not in df_ns.columns:
            for alt in alts:
                if alt in df_ns.columns:
                    df_ns[target] = df_ns[alt]
                    break
        if target not in df_ns.columns:
            if target == 'Document Number':
                df_ns[target] = ''
            else:
                raise ValueError(f"Chile: Falta columna '{target}' en NetSuite.")

    # ❌ Eliminar fila "Overall Total"
    df_ns = df_ns[df_ns['Date'].astype(str).str.strip().str.upper() != "OVERALL TOTAL"]

    # Revenue_fx: usar cuenta_id_fx cuando exista
    if 'cuenta_id_fx' in df_ns.columns:
        mask = (df_ns['PL Medio Pago'].astype(str) == 'Revenue_fx') & (df_ns['cuenta_id_fx'].notna())
        if mask.any():
            df_ns.loc[mask, 'PL Cuenta Interfaz'] = df_ns.loc[mask, 'cuenta_id_fx']

    # Normalizar NS
    df_ns['PL_Cuenta_Interfaz'] = df_ns['PL Cuenta Interfaz'].map(norm_account)
    df_ns['PL_Medio_Pago'] = df_ns['PL Medio Pago'].map(norm_medio)
    df_ns['Valor_NetSuite'] = pd.to_numeric(df_ns['Sum of Subtotal'], errors='coerce').fillna(0)
    df_ns['Document Number'] = df_ns['Document Number'].fillna('').astype(str)

    ns_agrupado = (
        df_ns
        .groupby(['PL_Cuenta_Interfaz', 'PL_Medio_Pago'], dropna=False)
        .agg(Valor_NetSuite=('Valor_NetSuite', 'sum'),
             **{'Document Number': ('Document Number', lambda x: '|'.join([s for s in x if s.strip()]))})
        .reset_index()
    )

    # ---------------------------
    # Merge
    # ---------------------------
    conciliacion = pd.merge(
        bbdd_agrupado, ns_agrupado,
        left_on=['cuenta_id', 'Medio_Pago_BBDD'],
        right_on=['PL_Cuenta_Interfaz', 'PL_Medio_Pago'],
        how='outer', indicator=True
    )

    left_only = conciliacion[conciliacion['_merge'] == 'left_only']
    right_only = conciliacion[conciliacion['_merge'] == 'right_only']
    print(f"↪️ Solo en BBDD: {len(left_only)} | Solo en NetSuite: {len(right_only)}")

    conciliacion['Valor_BBDD'] = pd.to_numeric(conciliacion['Valor_BBDD'], errors='coerce').fillna(0)
    conciliacion['Valor_NetSuite'] = pd.to_numeric(conciliacion['Valor_NetSuite'], errors='coerce').fillna(0)
    conciliacion['Diferencia'] = conciliacion['Valor_NetSuite'] - conciliacion['Valor_BBDD']
    conciliacion['Diferencia'] = conciliacion['Diferencia'].apply(lambda x: 0.0 if -0.6 <= x <= 0.6 else x).round(2)

    conciliacion = conciliacion.sort_values(
        by=['cuenta_id', 'PL_Cuenta_Interfaz', 'Medio_Pago_BBDD', 'PL_Medio_Pago'],
        na_position='last'
    ).drop(columns=['_merge'])

    columnas_finales = [
        'cuenta_id', 'PL_Cuenta_Interfaz', 'Medio_Pago_BBDD', 'PL_Medio_Pago',
        'Document Number', 'Valor_BBDD', 'Valor_NetSuite', 'Diferencia'
    ]
    conciliacion = conciliacion[[c for c in columnas_finales if c in conciliacion.columns]]

    print(f"Chile: Conciliación de medios de pago completada: {len(conciliacion)} registros")
    return conciliacion




def conciliacion_concepto_cl(df_bbdd_clasificado, df_ns):
    """
    Conciliación por concepto para Chile siguiendo estructura del Excel
    Agrupa componentes relacionados: pol_commission + payer_commission, etc.
    """
    import pandas as pd
    import numpy as np
    import re
    
    print("\n=== INICIANDO CONCILIACIÓN POR CONCEPTO CHILE (ESTRUCTURA EXCEL AGRUPADA) ===")
    
    # 1. Validación inicial
    if df_bbdd_clasificado.empty or df_ns.empty:
        print("❌ DataFrames vacíos")
        return pd.DataFrame()
    
    # 2. APLICAR RELACIONES PERSONALIZADAS (igual que en conciliar_cuentas_contables_cl)
    try:
        relaciones_personalizadas = cargar_relaciones_cuentas()
        if relaciones_personalizadas:
            df_bbdd_clasificado = aplicar_relaciones_a_cuenta_contable(df_bbdd_clasificado, relaciones_personalizadas)
            print("✅ Relaciones personalizadas aplicadas")
    except Exception as e:
        print(f"⚠️ Error con relaciones personalizadas: {e}")
    
    # 3. DEFINIR ESTRUCTURA AGRUPADA DE CONCEPTOS
    estructura_cuentas = {
        '42001': {
            'nombre': 'Comision Por Transaccion',
            'patron_ns': '42001.*Comision Por Transaccion',
            'grupos': {
                'pol_payer_commission_filtrado_bbdd': {
                    'componentes': ['pol_comision', 'payer_commission'],
                    'filtro': 'reglas_validas'  # Aplicar filtro de reglas
                }
            }
        },
        '42002': {
            'nombre': 'Comision Por Financiacion',
            'patron_ns': '42002.*Comision Por Financiacion',
            'grupos': {
                'merchant_payer_interest_fees_bbdd': {
                    'componentes': [
                        'merchant_interest', 
                        'payer_interest',
                        'fee_for_promotion_months_without_interest',
                        'months_without_interest_commision'
                    ],
                    'filtro': None
                }
            }
        },
        '42003': {
            'nombre': 'Comision Transferencias',
            'patron_ns': '42003.*Comision Transferencias',
            'grupos': {
                'comision_ach_revenue_fx_bbdd': {
                    'componentes': ['comision_ach', 'total_commision'],
                    'filtro': 'transferencias'  # ACH + Revenue_fx
                }
            }
        },
        '42039': {
            'nombre': 'Gross Settlement',
            'patron_ns': '42039.*Gross Settlement',
            'grupos': {
                'gross_settlement_total_bbdd': {
                    'componentes': [
                        'months_without_interest_commision',
                        'fee_for_promotion_months_without_interest',
                        'payer_interest',
                        'merchant_interest'
                    ],
                    'filtro': 'gross_settlement'
                }
            }
        },
        '43008': {
            'nombre': 'Costo Administrativo',
            'patron_ns': '43008.*Cobro Administrativo',
            'grupos': {
                'costo_administrativo_bbdd': {
                    'componentes': ['total_commision'],
                    'filtro': 'costo_admin'
                }
            }
        },
        '43009': {
            'nombre': 'Fee 3DS',
            'patron_ns': '43009.*fee 3DS',
            'grupos': {
                'fee_3ds_bbdd': {
                    'componentes': ['total_commision'],
                    'filtro': '3ds_fee'
                }
            }
        },
        '44007': {
            'nombre': 'Otros Ingresos',
            'patron_ns': '44007.*Otros ingresos',
            'grupos': {
                'otros_ingresos_bbdd': {
                    'componentes': ['total_commision'],
                    'filtro': 'otros_ingresos'
                }
            }
        }
    }
    
    # 4. PREPARAR DATAFRAME BASE
    df_resultado = df_bbdd_clasificado.groupby('cuenta_id').first().reset_index()[['cuenta_id']]
    
    # 5. PROCESAR CADA CUENTA CONTABLE Y SUS GRUPOS
    for codigo_cuenta, info in estructura_cuentas.items():
        print(f"\n📊 Procesando {codigo_cuenta} - {info['nombre']}")
        
        for nombre_grupo, config_grupo in info['grupos'].items():
            print(f"  → Grupo: {nombre_grupo}")
            
            # --- CALCULAR VALORES BBDD AGRUPADOS ---
            df_temp = df_bbdd_clasificado.copy()
            
            # Aplicar filtros específicos
            if config_grupo['filtro'] == 'reglas_validas':
                # Filtro para 42001: PSP + reglas válidas
                df_temp = df_temp[
                    (df_temp['modelo'] == 'PSP') & 
                    (df_temp.apply(
                        lambda x: (x.get('tipos_de_movimiento', ''), x.get('tipo_de_transaccion', '')) in reglas_validas,
                        axis=1
                    ))
                ]
                
            elif config_grupo['filtro'] == 'transferencias':
                # Filtro para 42003: ACH o Revenue_fx
                df_temp = df_temp[df_temp['tipos_de_movimiento'].isin(['ACH', 'Revenue_fx'])]
                # Para ACH con COMACH usar comision_ach, para otros usar total_commision
                
            elif config_grupo['filtro'] == 'gross_settlement':
                # Filtro para 42039: modelo Gross Settlement
                df_temp = df_temp[df_temp['modelo'] == 'Gross Settlement']
                
            elif config_grupo['filtro'] == 'costo_admin':
                # Filtro para 43008
                df_temp = df_temp[df_temp['tipos_de_movimiento'] == 'Costo Administrativo']
                
            elif config_grupo['filtro'] == '3ds_fee':
                # Filtro para 43009
                df_temp = df_temp[df_temp['tipos_de_movimiento'] == '3DS_Fee']
                
            elif config_grupo['filtro'] == 'otros_ingresos':
                # Filtro para 44007
                df_temp = df_temp[df_temp['tipos_de_movimiento'].isin(['Mandato de Marcas', 'Cobro por Reintentos'])]
            
            # Sumar componentes del grupo
            df_temp[nombre_grupo] = 0.0
            
            # Manejo especial para 42003 (ACH + Revenue_fx)
            if codigo_cuenta == '42003':
                # ACH con COMACH usa comision_ach
                mask_comach = (df_temp['payment_method_type'] == 'COMACH')
                if mask_comach.any() and 'comision_ach' in df_temp.columns:
                    df_temp.loc[mask_comach, nombre_grupo] += df_temp.loc[mask_comach, 'comision_ach']
                
                # Resto usa total_commision
                mask_otros = ~mask_comach
                if mask_otros.any() and 'total_commision' in df_temp.columns:
                    df_temp.loc[mask_otros, nombre_grupo] += df_temp.loc[mask_otros, 'total_commision']
            else:
                # Para otras cuentas, sumar todos los componentes especificados
                for componente in config_grupo['componentes']:
                    if componente in df_temp.columns:
                        df_temp[nombre_grupo] += pd.to_numeric(df_temp[componente], errors='coerce').fillna(0)
            
            # Agrupar por cuenta_id
            df_agrupado = df_temp.groupby('cuenta_id')[nombre_grupo].sum().reset_index()
            
            # Agregar al resultado
            df_resultado = df_resultado.merge(df_agrupado, on='cuenta_id', how='left')
            df_resultado[nombre_grupo] = df_resultado[nombre_grupo].fillna(0)
            
            # --- BUSCAR EN NETSUITE ---
            patron = info['patron_ns']
            mask_ns = df_ns['Account'].str.contains(patron, case=False, na=False, regex=True)
            ns_filtrado = df_ns[mask_ns]
            
            nombre_columna_ns = f"NetSuite_{codigo_cuenta}"
            
            if not ns_filtrado.empty:
                ns_agrupado = ns_filtrado.groupby('PL Cuenta Interfaz')['Sum of Subtotal'].sum().reset_index()
                ns_agrupado.rename(columns={
                    'PL Cuenta Interfaz': 'cuenta_id',
                    'Sum of Subtotal': nombre_columna_ns
                }, inplace=True)
                
                df_resultado = df_resultado.merge(ns_agrupado, on='cuenta_id', how='left')
            else:
                df_resultado[nombre_columna_ns] = 0
            
            df_resultado[nombre_columna_ns] = df_resultado[nombre_columna_ns].fillna(0)
            
            # --- CALCULAR DIFERENCIA ---
            nombre_columna_diff = f"Diferencia_{codigo_cuenta}"
            # Solo calcular diferencia una vez por cuenta (no por grupo)
            if nombre_columna_diff not in df_resultado.columns:
                df_resultado[nombre_columna_diff] = (
                    df_resultado[nombre_columna_ns] - df_resultado[nombre_grupo]
                )
                df_resultado[nombre_columna_diff] = df_resultado[nombre_columna_diff].apply(
                    lambda x: 0.0 if abs(x) <= 0.6 else x
                ).round(2)
    
    # 6. DETECTAR Y AGREGAR CUENTAS PERSONALIZADAS NO MAPEADAS
    print("\n🔍 Detectando cuentas personalizadas no mapeadas...")
    cuentas_bbdd_all = [c for c in df_bbdd_clasificado.columns if re.match(r'^(42|43|44|41)\d{2,3}_', c)]
    cuentas_procesadas = set(['42001', '42002', '42003', '42039', '43008', '43009', '44007'])
    
    for col in cuentas_bbdd_all:
        codigo_match = re.search(r'^(\d{4,5})', col)
        if codigo_match:
            codigo = codigo_match.group(1)
            if codigo not in cuentas_procesadas:
                # Cuenta personalizada detectada
                valor_total = df_bbdd_clasificado[col].sum()
                if valor_total != 0:
                    print(f"  🆕 Cuenta personalizada: {col}")
                    
                    # Agregar valores BBDD
                    df_temp = df_bbdd_clasificado.groupby('cuenta_id')[col].sum().reset_index()
                    nombre_col_bbdd = f"{col}_bbdd"
                    df_temp.rename(columns={col: nombre_col_bbdd}, inplace=True)
                    df_resultado = df_resultado.merge(df_temp, on='cuenta_id', how='left')
                    df_resultado[nombre_col_bbdd] = df_resultado[nombre_col_bbdd].fillna(0)
                    
                    # Buscar en NetSuite
                    mask_ns = df_ns['Account'].str.contains(codigo, case=False, na=False, regex=True)
                    if mask_ns.any():
                        ns_agrupado = df_ns[mask_ns].groupby('PL Cuenta Interfaz')['Sum of Subtotal'].sum().reset_index()
                        nombre_col_ns = f"NetSuite_{codigo}"
                        ns_agrupado.rename(columns={
                            'PL Cuenta Interfaz': 'cuenta_id',
                            'Sum of Subtotal': nombre_col_ns
                        }, inplace=True)
                        df_resultado = df_resultado.merge(ns_agrupado, on='cuenta_id', how='left')
                        df_resultado[nombre_col_ns] = df_resultado[nombre_col_ns].fillna(0)
                        
                        # Diferencia
                        nombre_col_diff = f"Diferencia_{codigo}"
                        df_resultado[nombre_col_diff] = df_resultado[nombre_col_ns] - df_resultado[nombre_col_bbdd]
    
    # 7. CALCULAR TOTALES
    # Total BBDD
    cols_bbdd = [col for col in df_resultado.columns if col.endswith('_bbdd')]
    df_resultado['total_commision'] = df_resultado[cols_bbdd].sum(axis=1)
    
    # Total NetSuite
    cols_ns = [col for col in df_resultado.columns if col.startswith('NetSuite_')]
    df_resultado['total_netsuite'] = df_resultado[cols_ns].sum(axis=1)
    
    # Diferencia total
    df_resultado['diferencia'] = df_resultado['total_netsuite'] - df_resultado['total_commision']
    
    # 8. REORGANIZAR COLUMNAS SIGUIENDO ESTRUCTURA DEL EXCEL
    columnas_ordenadas = ['cuenta_id']
    
    # Orden específico del Excel para cada cuenta
    orden_cuentas = [
        ('42003', 'comision_ach_revenue_fx_bbdd'),
        ('42002', 'merchant_payer_interest_fees_bbdd'),
        ('42039', 'gross_settlement_total_bbdd'),
        ('43008', 'costo_administrativo_bbdd'),
        ('43009', 'fee_3ds_bbdd'),
        ('44007', 'otros_ingresos_bbdd'),
        ('42001', 'pol_payer_commission_filtrado_bbdd'),
    ]
    
    for codigo, grupo in orden_cuentas:
        if grupo in df_resultado.columns:
            columnas_ordenadas.append(grupo)
        if f'NetSuite_{codigo}' in df_resultado.columns:
            columnas_ordenadas.append(f'NetSuite_{codigo}')
        if f'Diferencia_{codigo}' in df_resultado.columns:
            columnas_ordenadas.append(f'Diferencia_{codigo}')
    
    # Agregar cuentas personalizadas
    for col in df_resultado.columns:
        if col not in columnas_ordenadas and (col.endswith('_bbdd') or col.startswith('NetSuite_') or col.startswith('Diferencia_')):
            columnas_ordenadas.append(col)
    
    # Totales al final
    columnas_ordenadas.extend(['total_commision', 'total_netsuite', 'diferencia'])
    
    # Filtrar solo columnas existentes
    columnas_finales = [col for col in columnas_ordenadas if col in df_resultado.columns]
    df_resultado = df_resultado[columnas_finales]
    
    print(f"\n✅ Conciliación por concepto completada: {len(df_resultado)} registros")
    print(f"📋 Estructura: {len([c for c in df_resultado.columns if c.endswith('_bbdd')])} grupos BBDD")
    
    return df_resultado
    

def conciliar_cuentas_contables_cl(df_bbdd_clasificado, df_ns):
    """
    Concilia las cuentas contables clasificadas contra NetSuite para Chile
    VERSIÓN HÍBRIDA - Procesa cuentas estándar + personalizadas + no mapeadas (BBDD y NS)
    """
    import re
    print("Chile: Iniciando conciliación de cuentas contables...")

    # 🆕 PASO 1: APLICAR RELACIONES PERSONALIZADAS (solo para cuentas nuevas)
    try:
        relaciones_personalizadas = cargar_relaciones_cuentas()
        if relaciones_personalizadas:
            df_bbdd_clasificado = aplicar_relaciones_a_cuenta_contable(df_bbdd_clasificado, relaciones_personalizadas)
            print("✅ Chile: Relaciones personalizadas aplicadas (cuentas nuevas)")
        else:
            print("ℹ️ Chile: Continuando solo con lógica estándar de cuentas contables")
    except Exception as e:
        print(f"⚠️ Chile: Error con relaciones personalizadas: {e}")
        print("ℹ️ Chile: Continuando solo con lógica estándar")

    print(f"DEBUG CL: Registros BBDD: {len(df_bbdd_clasificado)}")
    print(f"DEBUG CL: Registros NetSuite: {len(df_ns)}")

    # 1. MAPEO DE COLUMNAS NETSUITE
    columnas_requeridas_ns = {
        'Account': ['Account', 'Account Name', 'Cuenta', 'Account Description'],
        'PL Cuenta Interfaz': ['PL Cuenta Interfaz', 'Cuenta Interfaz', 'Account ID', 'Merchant ID', 'cuenta_id'],
        'Sum of Subtotal': ['Sum of Subtotal', 'Sum of Total', 'Subtotal', 'Total', 'Amount', 'Monto', 'Valor']
    }

    for col_objetivo, alternativas in columnas_requeridas_ns.items():
        if col_objetivo not in df_ns.columns:
            for alt in alternativas:
                if alt in df_ns.columns:
                    df_ns[col_objetivo] = df_ns[alt]
                    print(f"✅ Chile: Mapeado en NetSuite {col_objetivo} <- {alt}")
                    break
            else:
                print(f"❌ Chile: No se pudo mapear {col_objetivo} en NetSuite")
                return pd.DataFrame()

    # 2. MAPEO HÍBRIDO PARA PROCESAMIENTO
    mapeo_procesamiento = {
        '42001_Comision_Transaccion': {
            'nombre_ns': '42001.*Comision Por Transaccion',
            'descripcion': 'Chile: Comision Por Transaccion (ESTÁNDAR)',
            'tipo': 'estandar'
        },
        '42002_Comision_Financiacion': {
            'nombre_ns': '42002.*Comision Por Financiacion',
            'descripcion': 'Chile: Comision Por Financiacion (ESTÁNDAR)',
            'tipo': 'estandar'
        },
        '42003_Comision_Transferencias': {
            'nombre_ns': '42003.*Comision Transferencias',
            'descripcion': 'Chile: Comision Transferencias (ESTÁNDAR)',
            'tipo': 'estandar'
        },
        '42039_Gross_Settlement': {
            'nombre_ns': '42039.*Gross Settlement',
            'descripcion': 'Chile: Gross Settlement (ESTÁNDAR)',
            'tipo': 'estandar'
        },
        '43008_Costo_Administrativo': {
            'nombre_ns': '43008.*Cobro Administrativo',
            'descripcion': 'Chile: Costo Administrativo (ESTÁNDAR)',
            'tipo': 'estandar'
        },
        '43009_Fee_3DS': {
            'nombre_ns': '43009.*fee 3DS',
            'descripcion': 'Chile: Fee 3DS (ESTÁNDAR)',
            'tipo': 'estandar'
        },
        '44007_Otros_Ingresos': {
            'nombre_ns': '44007.*Otros ingresos por recuperaciones',
            'descripcion': 'Chile: Otros ingresos (ESTÁNDAR)',
            'tipo': 'estandar'
        }
    }

    # 3. DETECTAR CUENTAS PERSONALIZADAS Y AGREGARLAS AL MAPEO
    print("\n🔍 Chile: Detectando cuentas personalizadas...")

    for col in df_bbdd_clasificado.columns:
        if re.match(r'^(42|43|44|41)\d{2,3}_', col) and col not in mapeo_procesamiento:
            # Es una cuenta personalizada
            codigo_cuenta = re.search(r'^(\d{4,5})', col).group(1)

            valor_total = df_bbdd_clasificado[col].sum()
            if valor_total != 0:
                mapeo_procesamiento[col] = {
                    'nombre_ns': f'{codigo_cuenta}.*',
                    'descripcion': f'Chile: {col} (PERSONALIZADA)',
                    'tipo': 'personalizada'
                }
                print(f"  🆕 Cuenta personalizada detectada: {col} (código: {codigo_cuenta})")

    print(f"📋 Chile: Se procesarán {len(mapeo_procesamiento)} cuentas contables (estándar + personalizadas)")

    # 4. PROCESAR TODAS LAS CUENTAS (ESTÁNDAR + PERSONALIZADAS)
    resultados = []

    for cuenta_bbdd, info in mapeo_procesamiento.items():
        print(f"\n🔄 Chile: Procesando {cuenta_bbdd} - {info['descripcion']}")

        # Verificar si la cuenta tiene valores
        if cuenta_bbdd not in df_bbdd_clasificado.columns:
            print(f"  ⚠️ Columna {cuenta_bbdd} no existe")
            continue

        valores_cuenta = df_bbdd_clasificado[cuenta_bbdd].sum()
        registros_cuenta = (df_bbdd_clasificado[cuenta_bbdd] != 0).sum()

        if valores_cuenta == 0:
            print(f"  ⚠️ Cuenta {cuenta_bbdd} no tiene valores")
            continue

        print(f"  📊 BBDD: ${valores_cuenta:,.2f} en {registros_cuenta} registros")

        # Agrupar BBDD
        bbdd_agrupado = df_bbdd_clasificado[df_bbdd_clasificado[cuenta_bbdd] != 0].groupby('cuenta_id').agg({
            cuenta_bbdd: 'sum'
        }).reset_index()
        bbdd_agrupado.rename(columns={cuenta_bbdd: 'Valor_BBDD'}, inplace=True)
        bbdd_agrupado['cuenta_contable_bbdd'] = cuenta_bbdd

        # Buscar en NetSuite
        patron_ns = info['nombre_ns']
        mask = df_ns['Account'].str.contains(patron_ns, case=False, na=False, regex=True)
        ns_filtrado = df_ns[mask]

        print(f"  🎯 NetSuite: Patrón '{patron_ns}' encontró {len(ns_filtrado)} registros")

        if not ns_filtrado.empty:
            ns_agrupado = ns_filtrado.groupby(['PL Cuenta Interfaz', 'Account']).agg({
                'Sum of Subtotal': 'sum'
            }).reset_index()
            ns_agrupado.rename(columns={
                'Sum of Subtotal': 'Valor_NetSuite',
                'PL Cuenta Interfaz': 'PL_Cuenta_Interfaz'
            }, inplace=True)
        else:
            ns_agrupado = pd.DataFrame(columns=['PL_Cuenta_Interfaz', 'Account', 'Valor_NetSuite'])

        # Merge y cálculo de diferencias
        conciliacion = pd.merge(
            bbdd_agrupado,
            ns_agrupado,
            left_on='cuenta_id',
            right_on='PL_Cuenta_Interfaz',
            how='outer'
        ).fillna(0)

        conciliacion['Diferencia'] = conciliacion['Valor_NetSuite'] - conciliacion['Valor_BBDD']
        conciliacion['Diferencia'] = conciliacion['Diferencia'].apply(
            lambda x: 0.0 if abs(x) <= 0.6 else x
        ).round(2)

        if len(conciliacion) > 0:
            print(f"  ✅ Resultado: {len(conciliacion)} registros")
            resultados.append(conciliacion)

    # 5. CONSOLIDAR RESULTADOS
    if resultados:
        resultado_final = pd.concat(resultados, ignore_index=True)
    else:
        resultado_final = pd.DataFrame()

    # -- 🔍 INCLUIR CUENTAS NO MAPEADAS (BBDD o NS que no entraron en el bucle) --
    print("\n🔍 Chile: Incluyendo cuentas no mapeadas...")

    cuentas_bbdd_all = [c for c in df_bbdd_clasificado.columns if re.match(r'^\d{4,5}_', c)]
    cuentas_procesadas = set(mapeo_procesamiento.keys())
    resultados_extra = []

    # 1) CUENTAS NUEVAS DESDE BBDD
    cuentas_no_mapeadas_bbdd = [c for c in cuentas_bbdd_all if c not in cuentas_procesadas]
    for cuenta in cuentas_no_mapeadas_bbdd:
        valores_cuenta = df_bbdd_clasificado[cuenta].sum()
        if valores_cuenta == 0 and df_ns.empty:
            continue
        print(f"  ➕ Cuenta no mapeada desde BBDD: {cuenta} (valor BBDD: {valores_cuenta})")

        bbdd_agrupado = df_bbdd_clasificado.groupby("cuenta_id").agg({cuenta: "sum"}).reset_index()
        bbdd_agrupado.rename(columns={cuenta: "Valor_BBDD"}, inplace=True)
        bbdd_agrupado["cuenta_contable_bbdd"] = cuenta

        codigo_cuenta = re.search(r'^(\d{4,5})', cuenta).group(1)
        mask_ns = df_ns["Account"].str.contains(codigo_cuenta, case=False, na=False, regex=True)
        ns_filtrado = df_ns[mask_ns]

        if not ns_filtrado.empty:
            ns_agrupado = ns_filtrado.groupby(["PL Cuenta Interfaz", "Account"]).agg({
                "Sum of Subtotal": "sum"
            }).reset_index()
            ns_agrupado.rename(columns={
                "Sum of Subtotal": "Valor_NetSuite",
                "PL Cuenta Interfaz": "PL_Cuenta_Interfaz"
            }, inplace=True)
        else:
            ns_agrupado = pd.DataFrame(columns=["PL_Cuenta_Interfaz", "Account", "Valor_NetSuite"])

        conciliacion = pd.merge(
            bbdd_agrupado,
            ns_agrupado,
            left_on="cuenta_id",
            right_on="PL_Cuenta_Interfaz",
            how="outer"
        ).fillna(0)

        conciliacion["Diferencia"] = conciliacion["Valor_NetSuite"] - conciliacion["Valor_BBDD"]
        resultados_extra.append(conciliacion)

    # 2) CUENTAS NUEVAS DESDE NETSUITE
    print("\n🔍 Chile: Revisando cuentas nuevas detectadas en NetSuite...")
    cuentas_ns_all = df_ns["Account"].dropna().unique()
    cuentas_no_mapeadas_ns = [
        acc for acc in cuentas_ns_all
        if not any(re.match(rf"^{k.split('_')[0]}", acc) for k in cuentas_procesadas)
    ]

    for cuenta_ns in cuentas_no_mapeadas_ns:
        print(f"  🆕 Cuenta nueva detectada en NetSuite: {cuenta_ns}")

        ns_filtrado = df_ns[df_ns["Account"] == cuenta_ns]
        ns_agrupado = ns_filtrado.groupby(["PL Cuenta Interfaz", "Account"]).agg({
            "Sum of Subtotal": "sum"
        }).reset_index()
        ns_agrupado.rename(columns={
            "Sum of Subtotal": "Valor_NetSuite",
            "PL Cuenta Interfaz": "PL_Cuenta_Interfaz"
        }, inplace=True)

        # Simular que no existe en BBDD
        ns_agrupado["cuenta_id"] = ns_agrupado["PL_Cuenta_Interfaz"]
        ns_agrupado["cuenta_contable_bbdd"] = cuenta_ns
        ns_agrupado["Valor_BBDD"] = 0
        ns_agrupado["Diferencia"] = ns_agrupado["Valor_NetSuite"]
        ns_agrupado["Diferencia"] = ns_agrupado["Diferencia"].apply(lambda x: 0.0 if -0.6 <= x <= 0.6 else x).round(2)
            

        resultados_extra.append(ns_agrupado)

    # Concatenar extras si existen
    if resultados_extra:
        resultado_final = pd.concat([resultado_final] + resultados_extra, ignore_index=True)

    # Si no hay nada, retorna vacío
    if not resultado_final.empty:
        columnas_finales = [
            'cuenta_id', 'cuenta_contable_bbdd', 'PL_Cuenta_Interfaz', 'Account',
            'Valor_BBDD', 'Valor_NetSuite', 'Diferencia'
        ]
        resultado_final = resultado_final[[c for c in columnas_finales if c in resultado_final.columns]]
        print(f"\n✅ Chile: Conciliación completada. Total registros: {len(resultado_final)}")
        return resultado_final

    print("❌ Chile: No se generaron resultados para la conciliación")
    return pd.DataFrame()

def exportar_resultados_cl(resumen, ruta_salida):
    """
    Exporta los resultados de Chile a Excel
    """
    try:
        with pd.ExcelWriter(ruta_salida, engine='openpyxl') as writer:
            hojas_escritas = 0

            # MEDIOS DE PAGO
            if 'medios_pago' in resumen and not resumen['medios_pago'].empty:
                resumen['medios_pago'].to_excel(writer, sheet_name='Medios_Pago_CL', index=False)
                hojas_escritas += 1

            # CUENTAS CONTABLES
            if 'cuentas_contables' in resumen and not resumen['cuentas_contables'].empty:
                resumen['cuentas_contables'].to_excel(writer, sheet_name='Cuentas_Contables_CL', index=False)
                hojas_escritas += 1
                
            # CONCILIACIÓN CONCEPTO - VERSIÓN MEJORADA
            if 'conciliacion_concepto' in resumen:
                df_concepto = resumen['conciliacion_concepto']
                print(f"DEBUG Chile: conciliacion_concepto tipo: {type(df_concepto)}")
                
                # Verificación más robusta
                try:
                    if isinstance(df_concepto, pd.DataFrame) and len(df_concepto) > 0:
                        print(f"DEBUG Chile: Exportando conciliacion_concepto con {len(df_concepto)} registros")
                        df_concepto.to_excel(writer, sheet_name='Conciliacion_Concepto_CL', index=False)
                        hojas_escritas += 1
                        print("✅ Chile: Exportada hoja Conciliacion_Concepto_CL")
                    else:
                        print(f"DEBUG Chile: conciliacion_concepto vacío o inválido - len: {len(df_concepto) if isinstance(df_concepto, pd.DataFrame) else 'N/A'}")
                        # Crear hoja con mensaje de vacío
                        pd.DataFrame({'Mensaje': ['No hay datos de conciliación por concepto para Chile']}).to_excel(
                            writer, sheet_name='Conciliacion_Concepto_CL', index=False)
                        hojas_escritas += 1
                except Exception as e:
                    print(f"❌ Chile: Error con conciliacion_concepto: {e}")
                    # Crear hoja con error
                    pd.DataFrame({
                        'Error': ['Error al exportar conciliación por concepto Chile'],
                        'Detalle': [str(e)]
                    }).to_excel(writer, sheet_name='Conciliacion_Concepto_CL_Error', index=False)
                    hojas_escritas += 1

            # BBDD CLASIFICADO
            if 'bbdd_clasificado' in resumen and not resumen['bbdd_clasificado'].empty:
                resumen['bbdd_clasificado'].head(10000).to_excel(writer, sheet_name='BBDD_Clasificado_CL', index=False)
                hojas_escritas += 1

            # NETSUITE PROCESADO
            if 'netsuite_procesado' in resumen and not resumen['netsuite_procesado'].empty:
                resumen['netsuite_procesado'].head(10000).to_excel(writer, sheet_name='NetSuite_Procesado_CL', index=False)
                hojas_escritas += 1

            # HOJA DE RESUMEN
            try:
                crear_hoja_resumen_cl(writer, resumen)
                hojas_escritas += 1
            except Exception as e:
                print(f"⚠️ Chile: Error creando hoja de resumen: {str(e)}")

            # Si no se creó ninguna hoja, agrega una por defecto
            if hojas_escritas == 0:
                pd.DataFrame({'Mensaje': ['No hay datos disponibles para exportar Chile.']}).to_excel(writer, sheet_name='Resumen_CL', index=False)

        print(f"✅ Chile: Archivo exportado correctamente: {ruta_salida}")
    except Exception as e:
        print(f"❌ Chile: Error al exportar: {e}")
        import traceback
        traceback.print_exc()

def crear_hoja_resumen_cl(writer, resumen):
    """
    Crea una hoja de resumen con estadísticas principales para Chile
    """
    try:
        # Crear DataFrame de resumen
        resumen_data = []
        
        # Estadísticas generales
        resumen_data.append(['=== ESTADÍSTICAS GENERALES CHILE ===', ''])
        resumen_data.append(['Fecha de procesamiento', pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')])
        resumen_data.append(['País', 'Chile (CL)'])
        resumen_data.append(['', ''])
        
        # BBDD Original
        if 'bbdd_original' in resumen:
            bbdd = resumen['bbdd_original']
            if isinstance(bbdd, pd.DataFrame) and len(bbdd) > 0:
                resumen_data.append(['=== BBDD ORIGINAL CHILE ===', ''])
                resumen_data.append(['Total registros', len(bbdd)])
                resumen_data.append(['Total columnas', len(bbdd.columns)])
                if 'tpv' in bbdd.columns:
                    total_tpv = bbdd['tpv'].sum()
                    resumen_data.append(['Total TPV', f"${total_tpv:,.2f}"])
                if 'total_commision' in bbdd.columns:
                    total_comision = bbdd['total_commision'].sum()
                    resumen_data.append(['Total Comisiones', f"${total_comision:,.2f}"])
                resumen_data.append(['', ''])
        
        # NetSuite
        if 'netsuite_procesado' in resumen:
            ns = resumen['netsuite_procesado']
            if isinstance(ns, pd.DataFrame) and len(ns) > 0:
                resumen_data.append(['=== NETSUITE PROCESADO CHILE ===', ''])
                resumen_data.append(['Total registros', len(ns)])
                resumen_data.append(['Total columnas', len(ns.columns)])
                if 'Sum of Subtotal' in ns.columns:
                    total_ns = ns['Sum of Subtotal'].sum()
                    resumen_data.append(['Total NetSuite', f"${total_ns:,.2f}"])
                resumen_data.append(['', ''])
        
        # Conciliación Medios de Pago
        if 'medios_pago' in resumen:
            medios = resumen['medios_pago']
            if isinstance(medios, pd.DataFrame) and len(medios) > 0:
                resumen_data.append(['=== CONCILIACIÓN MEDIOS DE PAGO CHILE ===', ''])
                resumen_data.append(['Total registros conciliados', len(medios)])
                
                if 'Diferencia' in medios.columns:
                    con_diferencias = len(medios[medios['Diferencia'] != 0])
                    sin_diferencias = len(medios[medios['Diferencia'] == 0])
                    resumen_data.append(['Registros con diferencias', con_diferencias])
                    resumen_data.append(['Registros sin diferencias', sin_diferencias])
                    
                    total_diferencias = medios['Diferencia'].sum()
                    resumen_data.append(['Total diferencias', f"${total_diferencias:,.2f}"])
                resumen_data.append(['', ''])
        
        # Conciliación Cuentas Contables por cuenta
        if 'cuentas_contables' in resumen:
            cuentas = resumen['cuentas_contables']
            if isinstance(cuentas, pd.DataFrame) and len(cuentas) > 0:
                resumen_data.append(['=== CONCILIACIÓN CUENTAS CONTABLES CHILE ===', ''])
                
                for cuenta, grupo in cuentas.groupby('Cuenta Contable'):
                    resumen_data.append([cuenta, ""])
                    resumen_data.append(['Total registros conciliados', len(grupo)])
                    
                    if 'Diferencia' in grupo.columns:
                        con_dif = len(grupo[grupo['Diferencia'] != 0])
                        sin_dif = len(grupo[grupo['Diferencia'] == 0])
                        total_dif = grupo['Diferencia'].sum()

                        resumen_data.append(['Registros con diferencias', con_dif])
                        resumen_data.append(['Registros sin diferencias', sin_dif])
                        resumen_data.append(['Total diferencias', f"${total_dif:,.2f}"])
                    
                    resumen_data.append(['', ''])

        # Conciliación por Concepto
        if 'conciliacion_concepto' in resumen:
            concepto = resumen['conciliacion_concepto']
            if isinstance(concepto, pd.DataFrame) and len(concepto) > 0:
                resumen_data.append(['=== CONCILIACIÓN POR CONCEPTO CHILE ===', ''])
                resumen_data.append(['Total registros conciliados', len(concepto)])
                
                # Buscar columnas de diferencia
                columnas_diff = [col for col in concepto.columns if 'Diferencia' in col or 'diff_' in col]
                if columnas_diff:
                    for col_diff in columnas_diff:
                        con_diferencias = len(concepto[concepto[col_diff] != 0])
                        sin_diferencias = len(concepto[concepto[col_diff] == 0])
                        total_diferencias = concepto[col_diff].sum()
                        resumen_data.append([f'{col_diff} - Con diferencias', con_diferencias])
                        resumen_data.append([f'{col_diff} - Sin diferencias', sin_diferencias])
                        resumen_data.append([f'{col_diff} - Total', f"${total_diferencias:,.2f}"])
                resumen_data.append(['', ''])
        
        # Clasificación por Cuentas Contables
        if 'bbdd_clasificado' in resumen:
            bbdd_class = resumen['bbdd_clasificado']
            if isinstance(bbdd_class, pd.DataFrame) and len(bbdd_class) > 0:
                resumen_data.append(['=== CLASIFICACIÓN CUENTAS CONTABLES CHILE ===', ''])
                
                cuentas_contables = [
                    '42001_Comision_Transaccion',
                    '42002_Comision_Financiacion', 
                    '42003_Comision_Transferencias',
                    '42040_Comision_transferencias_FX',
                    '42039_Gross_Settlement',
                    '43008_Costo_Administrativo',
                    '43009_Fee_3DS',
                    '44007_Otros_Ingresos'
                ]
                
                for cuenta in cuentas_contables:
                    if cuenta in bbdd_class.columns:
                        total_cuenta = bbdd_class[cuenta].sum()
                        registros_cuenta = (bbdd_class[cuenta] != 0).sum()
                        resumen_data.append([f'{cuenta} (CL)', f"${total_cuenta:,.2f} ({registros_cuenta} reg)"])
        
        # Convertir a DataFrame y exportar
        df_resumen = pd.DataFrame(resumen_data, columns=['Concepto', 'Valor'])
        df_resumen.to_excel(writer, sheet_name='Resumen_CL', index=False)
        print("✅ Chile: Exportada hoja Resumen_CL")
        
    except Exception as e:
        print(f"⚠️ Chile: Error creando hoja de resumen: {str(e)}")
        import traceback
        traceback.print_exc()

# Función de utilidad para testing Chile
def test_conciliacion_cl():
    """
    Función de prueba para verificar que el módulo de Chile funciona correctamente
    VERSIÓN CON VALIDACIÓN DE REGLAS
    """
    print("=== TEST DE MÓDULO CONCILIADOR CHILE ===")
    
    # Test de reglas JSON - MÁS DETALLADO
    print("\n1. Validando carga de reglas JSON...")
    try:
        reglas_cargadas = cargar_reglas_movimientos()
        if reglas_cargadas and len(reglas_cargadas) > 0:
            print(f"✅ Chile: Reglas JSON cargadas correctamente: {len(reglas_cargadas)} combinaciones")
            
            # Verificar algunas reglas específicas que sabemos que deben estar
            reglas_esperadas = [
                ('AUTHORIZATION_AND_CAPTURE', 'Transactional'),
                ('CAPTURE', 'Transactional'),
                ('CHARGEBACK', 'Transactional')
            ]
            
            for regla in reglas_esperadas:
                if regla in reglas_cargadas:
                    print(f"  ✅ {regla[0]} + {regla[1]}")
                else:
                    print(f"  ❌ {regla[0]} + {regla[1]} - NO ENCONTRADA")
        else:
            print("❌ Chile: No se cargaron reglas o están vacías")
            
    except Exception as e:
        print(f"❌ Chile: Error validando reglas: {e}")
    
    # Test de reglas de exclusión
    reglas_exclusion = crear_reglas_exclusion_cl()
    print(f"✅ Chile: Reglas de exclusión cargadas: {len(reglas_exclusion)} reglas")
    
    # Test de funciones de lectura
    print("✅ Chile: Funciones de lectura de archivos disponibles")
    
    # Test de funciones de clasificación
    print("✅ Chile: Funciones de clasificación disponibles")
    
    print("=== FIN TEST MÓDULO CHILE ===")


def cargar_relaciones_cuentas():
    """
    Carga las relaciones personalizadas de forma segura, solo para cuentas contables
    """
    try:
        from .gestion_relaciones import cargar_relaciones
        relaciones = cargar_relaciones()
        print(f"✅ Chile: Cargadas {len(relaciones)} relaciones personalizadas para cuentas contables")
        return relaciones
    except ImportError:
        print("ℹ️ Chile: Módulo de relaciones no disponible, usando lógica estándar")
        return []
    except Exception as e:
        print(f"⚠️ Chile: Error cargando relaciones: {e}")
        return []
    
def aplicar_relaciones_a_cuenta_contable(df_bbdd_clasificado, relaciones_personalizadas):
    """
    Aplica las relaciones personalizadas SOLO a la clasificación de cuentas contables
    VERSIÓN MEJORADA - Mantiene toda la lógica original + validación inteligente
    """
    if not relaciones_personalizadas:
        print("Chile: No hay relaciones personalizadas que aplicar a cuentas contables")
        return df_bbdd_clasificado
    
    print(f"Chile: Aplicando {len(relaciones_personalizadas)} relaciones personalizadas a cuentas contables...")
    
    df_modificado = df_bbdd_clasificado.copy()
    
    # VALIDACIÓN PREVIA - Verificar qué servicios existen realmente (NUEVA FUNCIONALIDAD)
    servicios_existentes = set()
    campos_busqueda = ["tipos_de_movimiento", "tipo_de_transaccion", "medio_de_pago", "payment_method_type"]
    
    print("Chile: Verificando qué servicios existen en los datos...")
    for campo in campos_busqueda:
        if campo in df_modificado.columns:
            valores_unicos = df_modificado[campo].astype(str).str.strip().unique()
            servicios_existentes.update([v for v in valores_unicos if v and v.lower() != 'nan'])
    
    print(f"Chile: Se encontraron {len(servicios_existentes)} servicios únicos en los datos")
    
    # MAPEO HÍBRIDO = ESTÁNDAR + DINÁMICO (IGUAL QUE ANTES)
    
    # 1. MAPEO ESTÁNDAR (para mantener lógica existente)
    mapeo_cuentas = {
        '42001': '42001_Comision_Transaccion',
        '42002': '42002_Comision_Financiacion', 
        '42003': '42003_Comision_Transferencias',
        '42039': '42039_Gross_Settlement',
        '43008': '43008_Costo_Administrativo',
        '42040':'42040_Comision_transferencias_FX',
        '43009': '43009_Fee_3DS',
        '44007': '44007_Otros_Ingresos'
    }
    
    print("Chile: Mapeo estándar cargado con cuentas base")
    
    # FILTRAR RELACIONES - Solo procesar servicios que REALMENTE existen (NUEVA FUNCIONALIDAD)
    relaciones_validas = []
    relaciones_descartadas = []
    
    for relacion in relaciones_personalizadas:
        servicio = str(relacion.get("servicio", "")).strip()
        cuenta_json = str(relacion.get("cuenta", "")).strip()
        
        if not servicio or not cuenta_json:
            continue
        
        # Verificar si el servicio existe en los datos
        servicio_encontrado = False
        for servicio_existente in servicios_existentes:
            if servicio.lower() == servicio_existente.lower():
                servicio_encontrado = True
                break
        
        if servicio_encontrado:
            relaciones_validas.append(relacion)
            print(f"  Servicio válido encontrado: '{servicio}'")
        else:
            relaciones_descartadas.append(servicio)
            print(f"  Servicio NO encontrado en datos: '{servicio}' - DESCARTADO")
    
    print(f"Chile: {len(relaciones_validas)} relaciones válidas, {len(relaciones_descartadas)} descartadas")
    
    if relaciones_descartadas:
        print("Chile: Servicios descartados (no existen en los datos):")
        for servicio in relaciones_descartadas:
            print(f"  - {servicio}")
    
    if not relaciones_validas:
        print("Chile: No hay relaciones válidas para aplicar")
        return df_modificado
    
    # 2. MAPEO DINÁMICO (desde JSON) - SE AGREGA AL ESTÁNDAR (IGUAL QUE ANTES)
    print("Chile: Generando mapeo dinámico adicional desde JSON...")
    
    for relacion in relaciones_validas:  # Solo para relaciones válidas
        cuenta_json = str(relacion.get("cuenta", "")).strip()
        servicio = str(relacion.get("servicio", "")).strip()
        
        if cuenta_json and servicio:
            # Extraer código de cuenta
            import re
            match = re.search(r'^(\d{4,5})', cuenta_json)
            if match:
                codigo_cuenta = match.group(1)
                
                # Solo agregar si NO está en el mapeo estándar
                if codigo_cuenta not in mapeo_cuentas:
                    nombre_columna = f"{codigo_cuenta}_{servicio.replace(' ', '_')}"
                    mapeo_cuentas[codigo_cuenta] = nombre_columna
                    print(f"  Mapeo dinámico agregado: {codigo_cuenta} → {nombre_columna}")
                else:
                    print(f"  Código {codigo_cuenta} ya existe en mapeo estándar, se mantiene: {mapeo_cuentas[codigo_cuenta]}")
    
    print(f"Chile: Mapeo híbrido completo con {len(mapeo_cuentas)} cuentas")
    
    relaciones_aplicadas = 0
    
    # 3. APLICAR RELACIONES SOLO A LAS VÁLIDAS Y NUEVAS (MEJORADO)
    for relacion in relaciones_validas:  # Solo relaciones válidas
        try:
            servicio = str(relacion.get("servicio", "")).strip()
            cuenta_json = str(relacion.get("cuenta", "")).strip()
            
            if not servicio or not cuenta_json:
                continue
            
            print(f"Chile: Procesando relación '{servicio}' → '{cuenta_json}'")
            
            # Extraer código de cuenta
            codigo_cuenta = None
            import re
            match = re.search(r'^(\d{4,5})', cuenta_json)
            if match:
                codigo_cuenta = match.group(1)
            
            if not codigo_cuenta:
                print(f"  No se pudo extraer código de cuenta de: {cuenta_json}")
                continue
            
            # Verificar si es cuenta estándar o nueva
            cuentas_estandar = ['42001', '42002', '42003', '42039', '43008', '43009', '44007','42040']
            
            if codigo_cuenta in cuentas_estandar:
                print(f"  Cuenta {codigo_cuenta} es estándar, se procesa con lógica original")
                continue  # Las cuentas estándar se procesan con la lógica original
            
            # Solo procesar cuentas NUEVAS (no estándar)
            columna_destino = mapeo_cuentas.get(codigo_cuenta)
            
            if not columna_destino:
                print(f"  No se encontró mapeo para cuenta: {codigo_cuenta}")
                continue
            
            print(f"  Columna destino (nueva): {columna_destino}")
            
            # Asegurar que la columna existe
            if columna_destino not in df_modificado.columns:
                df_modificado[columna_destino] = 0.0
                print(f"  Columna {columna_destino} creada")
            
            # Buscar coincidencias en los campos de movimiento (IGUAL QUE ANTES)
            encontrado = False
            registros_totales = 0
            valor_total = 0.0
            
            for campo in campos_busqueda:
                if campo in df_modificado.columns:
                    mask = df_modificado[campo].astype(str).str.strip().str.lower().eq(servicio.lower())
                    
                    if mask.any():
                        if "total_commision" in df_modificado.columns:
                            valor_antes = df_modificado.loc[mask, columna_destino].sum()
                            valor_agregar = df_modificado.loc[mask, "total_commision"].sum()
                            
                            # Solo aplicar si hay valores reales (NUEVA VALIDACIÓN)
                            if valor_agregar != 0:
                                df_modificado.loc[mask, columna_destino] += df_modificado.loc[mask, "total_commision"]
                                
                                valor_despues = df_modificado.loc[mask, columna_destino].sum()
                                registros_afectados = mask.sum()
                                
                                print(f"  '{servicio}' → {columna_destino}: {registros_afectados} registros")
                                print(f"     Valor agregado: ${valor_agregar:,.2f} (antes: ${valor_antes:,.2f}, después: ${valor_despues:,.2f})")
                                print(f"     Campo encontrado: {campo}")
                                
                                registros_totales += registros_afectados
                                valor_total += valor_agregar
                                encontrado = True
                            else:
                                print(f"  Servicio '{servicio}' encontrado en campo '{campo}' pero sin valores en total_commision")
            
            if encontrado and valor_total > 0:
                relaciones_aplicadas += 1
                print(f"  Relación aplicada exitosamente: ${valor_total:,.2f} en {registros_totales} registros")
            elif not encontrado:
                print(f"  Chile: No se encontraron registros con '{servicio}' en ningún campo")
            else:
                print(f"  Chile: Servicio '{servicio}' encontrado pero sin valores para procesar")
                
        except Exception as e:
            print(f"Chile: Error aplicando relación '{servicio}': {e}")
            continue
    
    print(f"Chile: Aplicadas {relaciones_aplicadas} relaciones personalizadas exitosas (solo cuentas nuevas)")

    # DEBUG: Mostrar resumen de TODAS las columnas con valores (IGUAL QUE ANTES)
    print("\nChile: Resumen de todas las cuentas contables con valores:")
    cuentas_con_valores = []
    
    for columna in df_modificado.columns:
        if any(columna.startswith(codigo) for codigo in ['42', '43', '44', '41']) and '_' in columna:
            valor_total = df_modificado[columna].sum()
            registros_con_valor = (df_modificado[columna] != 0).sum()
            if valor_total != 0:
                cuentas_con_valores.append({
                    'columna': columna,
                    'valor': valor_total,
                    'registros': registros_con_valor,
                    'tipo': 'Estándar' if any(columna.startswith(std) for std in ['42001_', '42002_', '42003_','42040_', '42039_', '43008_', '43009_', '44007_']) else 'Personalizada'
                })
    
    for cuenta in cuentas_con_valores:
        print(f"  {cuenta['columna']} ({cuenta['tipo']}): ${cuenta['valor']:,.2f} ({cuenta['registros']} registros)")
    
    if not cuentas_con_valores:
        print("  No se encontraron cuentas contables con valores")
    
    return df_modificado

# EJECUTAR DIAGNÓSTICO INMEDIATAMENTE
if __name__ == "__main__":
    diagnosticar_carga_reglas()
    test_conciliacion_cl()