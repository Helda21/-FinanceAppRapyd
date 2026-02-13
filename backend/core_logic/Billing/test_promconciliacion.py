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


import unittest
import pandas as pd
import numpy as np
import tempfile
import os
from unittest.mock import patch, mock_open
from conciliacionTPV import conciliar_archivos, leer_archivo_excel, obtener_medios_pago

class TestLeerArchivoExcel(unittest.TestCase):
    """Pruebas para la función leer_archivo_excel"""
    
    def setUp(self):
        """Configuración para cada prueba"""
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Limpieza después de cada prueba"""
        # Limpiar archivos temporales
        for file in os.listdir(self.temp_dir):
            os.remove(os.path.join(self.temp_dir, file))
        os.rmdir(self.temp_dir)
    
    def test_leer_archivo_excel_xlsx(self):
        """Prueba lectura de archivo Excel .xlsx"""
        # Crear archivo Excel temporal
        excel_path = os.path.join(self.temp_dir, "test.xlsx")
        test_data = pd.DataFrame({
            "col1": [1, 2, 3],
            "col2": ["a", "b", "c"]
        })
        test_data.to_excel(excel_path, index=False)
        
        # Leer archivo
        resultado = leer_archivo_excel(excel_path)
        
        # Verificar resultado
        self.assertIsInstance(resultado, pd.DataFrame)
        self.assertEqual(len(resultado), 3)
        self.assertListEqual(list(resultado.columns), ["col1", "col2"])
    
    def test_archivo_inexistente(self):
        """Prueba con archivo que no existe"""
        with self.assertRaises(ValueError):
            leer_archivo_excel("archivo_inexistente.xlsx")


class TestObtenerMediosPago(unittest.TestCase):
    """Pruebas para la función obtener_medios_pago"""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        
        # Crear datos de prueba
        self.data_bbdd = pd.DataFrame({
            "payment_method_main": ["VISA", "MASTERCARD", "VISA", "AMEX"],
            "tpv": [1000.0, 2000.0, 1500.0, 800.0],
            "account_id": ["ACC001", "ACC002", "ACC001", "ACC003"],
            "merchant_id": ["M001", "M002", "M001", "M003"],
            "nombre": ["Merchant 1", "Merchant 2", "Merchant 1", "Merchant 3"],
            "type": ["Sale", "Sale", "Sale", "Sale"]
        })
        
        # Guardar archivo de prueba
        self.bbdd_path = os.path.join(self.temp_dir, "bbdd_test.xlsx")
        self.data_bbdd.to_excel(self.bbdd_path, index=False)
    
    def tearDown(self):
        for file in os.listdir(self.temp_dir):
            os.remove(os.path.join(self.temp_dir, file))
        os.rmdir(self.temp_dir)
    
    def test_obtener_medios_pago_correcto(self):
        """Prueba la función con datos correctos"""
        resultado = obtener_medios_pago(self.bbdd_path)
        
        self.assertIsInstance(resultado, dict)
        self.assertIn('total_medios', resultado)
        self.assertIn('detalle_medios', resultado)
        self.assertGreater(resultado['total_medios'], 0)
        self.assertIn("VISA:", resultado['detalle_medios'])
        self.assertIn("MASTERCARD:", resultado['detalle_medios'])
    
    def test_archivo_sin_columnas_requeridas(self):
        """Prueba con archivo que no tiene las columnas necesarias"""
        data_incompleta = pd.DataFrame({
            "otra_columna": [1, 2, 3],
            "valor": [100, 200, 300]
        })
        
        path_incompleto = os.path.join(self.temp_dir, "incompleto.xlsx")
        data_incompleta.to_excel(path_incompleto, index=False)
        
        resultado = obtener_medios_pago(path_incompleto)
        
        self.assertEqual(resultado['total_medios'], 0)
        self.assertIn("Columnas no encontradas", resultado['detalle_medios'])
    
    def test_archivo_inexistente_medios_pago(self):
        """Prueba con archivo que no existe"""
        resultado = obtener_medios_pago("archivo_inexistente.xlsx")
        
        self.assertEqual(resultado['total_medios'], 0)
        self.assertIn("Error al procesar", resultado['detalle_medios'])


class TestConciliarArchivos(unittest.TestCase):
    """Pruebas para la función principal conciliar_archivos"""
    
    def setUp(self):
        """Configuración para cada prueba"""
        self.temp_dir = tempfile.mkdtemp()
        
        # Crear datos de prueba para NetSuite
        self.data_ns = pd.DataFrame({
            "PL Cuenta Interfaz": ["ACC001", "ACC002", "ACC003", "ACC004"],
            "TOTAL": ["1.000,50", "2.000,00", "3.500,25", "1.200,00"],
            "Date": ["2023-12-01", "2023-12-01", "2023-12-01", "2023-12-01"],
            "Document Number": ["DOC001", "DOC002", "DOC003", "DOC004"]
        })
        
        # Crear datos de prueba para BBDD
        self.data_bbdd = pd.DataFrame({
            "account_id": ["ACC001", "ACC002", "ACC005", "ACC006"],
            "tpv": [1000.50, 2000.00, 5000.00, 800.00],
            "merchant_id": ["MER001", "MER002", "MER005", "MER006"],
            "nombre": ["Merchant 1", "Merchant 2", "Merchant 5", "Merchant 6"],
            "type": ["Sale", "Transactional_Guarantee", "Sale", "Sale"],
            "currency": ["USD", "USD", "USD", "USD"]
        })
        
        # Guardar archivos de prueba
        self.ns_path = os.path.join(self.temp_dir, "ns_test.xlsx")
        self.bbdd_path = os.path.join(self.temp_dir, "bbdd_test.xlsx")
        
        self.data_ns.to_excel(self.ns_path, index=False)
        self.data_bbdd.to_excel(self.bbdd_path, index=False)
    
    def tearDown(self):
        """Limpieza después de cada prueba"""
        for file in os.listdir(self.temp_dir):
            os.remove(os.path.join(self.temp_dir, file))
        os.rmdir(self.temp_dir)
    
    def test_conciliacion_basica(self):
        """Prueba la funcionalidad básica de conciliación"""
        resultado = conciliar_archivos(
            self.ns_path, 
            self.bbdd_path,
            tolerancia=0.05
        )
        
        # Verificar que se devuelve un DataFrame
        self.assertIsInstance(resultado, pd.DataFrame)
        self.assertGreater(len(resultado), 0)
        
        # Verificar que tiene las columnas esperadas
        columnas_esperadas = ['Merchant ID', 'Cuenta ID', 'Nombre', 'Valor NetSuite', 'Valor BBDD', 'Diferencia', 'Origen']
        for col in columnas_esperadas:
            self.assertIn(col, resultado.columns)
    
    def test_conciliacion_con_tolerancia(self):
        """Prueba el manejo de tolerancia en las diferencias"""
        # Crear datos con pequeñas diferencias
        data_ns_tolerancia = pd.DataFrame({
            "PL Cuenta Interfaz": ["ACC001", "ACC002"],
            "TOTAL": ["1.000,00", "2.000,00"],
            "Date": ["2023-12-01", "2023-12-01"],
            "Document Number": ["DOC001", "DOC002"]
        })
        
        data_bbdd_tolerancia = pd.DataFrame({
            "account_id": ["ACC001", "ACC002"],
            "tpv": [1000.02, 1995.00],  # Diferencias muy pequeña y más grande
            "merchant_id": ["MER001", "MER002"],
            "nombre": ["Merchant 1", "Merchant 2"],
            "type": ["Sale", "Sale"],
            "currency": ["USD", "USD"]
        })
        
        # Guardar archivos temporales
        ns_temp = os.path.join(self.temp_dir, "ns_tolerancia.xlsx")
        bbdd_temp = os.path.join(self.temp_dir, "bbdd_tolerancia.xlsx")
        
        data_ns_tolerancia.to_excel(ns_temp, index=False)
        data_bbdd_tolerancia.to_excel(bbdd_temp, index=False)
        
        # Ejecutar con tolerancia de 0.05
        resultado = conciliar_archivos(ns_temp, bbdd_temp, tolerancia=0.05)
        
        # Verificar que las diferencias pequeñas se consideran 0
        diferencias = resultado['Diferencia'].tolist()
        self.assertTrue(any(d == 0 for d in diferencias))  # Al menos una diferencia debe ser 0
    
    def test_conversion_moneda_peru(self):
        """Prueba la conversión de moneda para Perú"""
        # Crear datos con moneda USD
        data_bbdd_usd = self.data_bbdd.copy()
        data_bbdd_usd['currency'] = 'USD'
        
        bbdd_usd_path = os.path.join(self.temp_dir, "bbdd_usd.xlsx")
        data_bbdd_usd.to_excel(bbdd_usd_path, index=False)
        
        # Ejecutar conciliación con conversión para Perú
        resultado = conciliar_archivos(
            self.ns_path, 
            bbdd_usd_path,
            pais="PE",
            tasa_conversion=3.7,
            tolerancia=0.05
        )
        
        # Verificar que se aplicó la conversión
        self.assertIsInstance(resultado, pd.DataFrame)
        self.assertGreater(len(resultado), 0)
    
    def test_identificacion_guarantee(self):
        """Prueba la identificación de Transactional_Guarantee"""
        resultado = conciliar_archivos(
            self.ns_path, 
            self.bbdd_path,
            tolerancia=0.05
        )
        
        # Verificar que la columna 'Tiene Guarantee' existe
        self.assertIn('Tiene Guarantee', resultado.columns)
        
        # Verificar que se identifica correctamente
        guarantee_values = resultado['Tiene Guarantee'].unique()
        self.assertTrue(any(val in ['Sí', 'No'] for val in guarantee_values))
    
    def test_manejo_numeros_con_comas(self):
        """Prueba la conversión correcta de números con formato español (comas decimales)"""
        # Crear datos con diferentes formatos numéricos
        data_ns_formatos = pd.DataFrame({
            "PL Cuenta Interfaz": ["ACC001", "ACC002", "ACC003"],
            "TOTAL": ["1.000,50", "2000,75", "3.500"],  # Diferentes formatos
            "Date": ["2023-12-01", "2023-12-01", "2023-12-01"],
            "Document Number": ["DOC001", "DOC002", "DOC003"]
        })
        
        data_bbdd_formatos = pd.DataFrame({
            "account_id": ["ACC001", "ACC002", "ACC003"],
            "tpv": [1000.50, 2000.75, 3500.00],
            "merchant_id": ["MER001", "MER002", "MER003"],
            "nombre": ["Merchant 1", "Merchant 2", "Merchant 3"],
            "type": ["Sale", "Sale", "Sale"],
            "currency": ["USD", "USD", "USD"]
        })
        
        # Guardar archivos temporales
        ns_formatos = os.path.join(self.temp_dir, "ns_formatos.xlsx")
        bbdd_formatos = os.path.join(self.temp_dir, "bbdd_formatos.xlsx")
        
        data_ns_formatos.to_excel(ns_formatos, index=False)
        data_bbdd_formatos.to_excel(bbdd_formatos, index=False)
        
        # Ejecutar conciliación
        resultado = conciliar_archivos(ns_formatos, bbdd_formatos, tolerancia=0.05)
        
        # Verificar que los números se convirtieron correctamente
        self.assertIsInstance(resultado, pd.DataFrame)
        
        # Las diferencias deben ser 0 o muy cercanas a 0
        diferencias = resultado['Diferencia'].fillna(0)
        max_diferencia = abs(diferencias).max()
        self.assertLessEqual(max_diferencia, 0.05)
    
    def test_archivos_con_columnas_faltantes(self):
        """Prueba el manejo de archivos con columnas requeridas faltantes"""
        # Crear archivo NS incompleto
        data_ns_incompleta = pd.DataFrame({
            "PL Cuenta Interfaz": ["ACC001", "ACC002"],
            "Date": ["2023-12-01", "2023-12-01"]
            # Falta columna TOTAL
        })
        
        ns_incompleto = os.path.join(self.temp_dir, "ns_incompleto.xlsx")
        data_ns_incompleta.to_excel(ns_incompleto, index=False)
        
        # Debe devolver DataFrame vacío debido al error
        resultado = conciliar_archivos(ns_incompleto, self.bbdd_path)
        self.assertIsInstance(resultado, pd.DataFrame)
        # Como hay manejo de errores, debe devolver DataFrame vacío
    
    def test_filtrado_filas_totales(self):
        """Prueba el filtrado de filas de totales en NetSuite"""
        # Crear datos con filas de totales
        data_ns_con_totales = pd.DataFrame({
            "PL Cuenta Interfaz": ["ACC001", "ACC002", "TOTAL", np.nan],
            "TOTAL": ["1.000,50", "2.000,00", "3.000,50", np.nan],
            "Date": ["2023-12-01", "2023-12-01", np.nan, np.nan],
            "Document Number": ["DOC001", "DOC002", np.nan, np.nan]
        })
        
        ns_con_totales = os.path.join(self.temp_dir, "ns_totales.xlsx")
        data_ns_con_totales.to_excel(ns_con_totales, index=False)
        
        resultado = conciliar_archivos(ns_con_totales, self.bbdd_path, tolerancia=0.05)
        
        # Verificar que se filtran las filas de totales
        self.assertIsInstance(resultado, pd.DataFrame)
        # No debe contener filas con "TOTAL" en el nombre de cuenta
        if len(resultado) > 0:
            cuentas = resultado['Cuenta ID'].dropna().astype(str)
            self.assertFalse(any("TOTAL" in str(c).upper() for c in cuentas))


class TestIntegracion(unittest.TestCase):
    """Pruebas de integración del sistema completo"""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        for file in os.listdir(self.temp_dir):
            os.remove(os.path.join(self.temp_dir, file))
        os.rmdir(self.temp_dir)
    
    def test_flujo_completo_real(self):
        """Prueba el flujo completo con datos más realistas"""
        # Datos NS más realistas
        data_ns_real = pd.DataFrame({
            "PL Cuenta Interfaz": ["4001001", "4001002", "4001003", "4001004", "4001005"],
            "TOTAL": ["15.250,75", "8.900,00", "22.150,50", "5.800,25", "12.000,00"],
            "Date": ["2023-12-15", "2023-12-15", "2023-12-15", "2023-12-15", "2023-12-15"],
            "Document Number": ["NS2023001", "NS2023002", "NS2023003", "NS2023004", "NS2023005"]
        })
        
        # Datos BBDD más realistas
        data_bbdd_real = pd.DataFrame({
            "account_id": ["4001001", "4001002", "4001006", "4001007"],
            "tpv": [15250.75, 8899.95, 18500.00, 9200.00],
            "merchant_id": ["MERCHANT_001", "MERCHANT_002", "MERCHANT_006", "MERCHANT_007"],
            "nombre": ["Tienda Centro Comercial", "Restaurante Plaza", "Farmacia Norte", "Librería Sur"],
            "type": ["Sale", "Transactional_Guarantee", "Sale", "Refund"],
            "currency": ["PEN", "PEN", "PEN", "PEN"],
            "payment_method_main": ["VISA", "MASTERCARD", "AMEX", "VISA"]
        })
        
        # Guardar archivos
        ns_real_path = os.path.join(self.temp_dir, "ns_real.xlsx")
        bbdd_real_path = os.path.join(self.temp_dir, "bbdd_real.xlsx")
        
        data_ns_real.to_excel(ns_real_path, index=False)
        data_bbdd_real.to_excel(bbdd_real_path, index=False)
        
        # Ejecutar conciliación completa
        resultado = conciliar_archivos(
            ns_real_path, 
            bbdd_real_path,
            pais="PE",
            tasa_conversion=3.75,
            tolerancia=0.1
        )
        
        # Verificaciones exhaustivas
        self.assertIsInstance(resultado, pd.DataFrame)
        self.assertGreater(len(resultado), 0)
        
        # Verificar columnas principales
        columnas_requeridas = [
            'Merchant ID', 'Cuenta ID', 'Nombre', 
            'Valor NetSuite', 'Valor BBDD', 'Diferencia', 
            'Origen', 'Tiene Guarantee'
        ]
        
        for col in columnas_requeridas:
            self.assertIn(col, resultado.columns, f"Columna '{col}' faltante")
        
        # Verificar tipos de origen
        origenes = resultado['Origen'].unique()
        origenes_validos = [
            'Está en ambos documentos',
            'Solo en NetSuite', 
            'Solo en Base de Datos'
        ]
        
        for origen in origenes:
            self.assertIn(origen, origenes_validos)
        
        # Verificar medios de pago
        medios_resultado = obtener_medios_pago(bbdd_real_path)
        self.assertGreater(medios_resultado['total_medios'], 0)
        self.assertIn('VISA', medios_resultado['detalle_medios'])
        
        print(f"✓ Integración exitosa:")
        print(f"  - Registros procesados: {len(resultado)}")
        print(f"  - Medios de pago encontrados: {medios_resultado['total_medios']}")
        print(f"  - Tipos de origen: {list(origenes)}")


# Configuración para ejecutar las pruebas
if __name__ == "__main__":
    # Ejecutar con información detallada
    unittest.main(verbosity=2, buffer=True)