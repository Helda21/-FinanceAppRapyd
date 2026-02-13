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
from pathlib import Path

# =========================
# CONFIGURACIÓN
# =========================
INPUT_EXCEL = "input.xlsx"        # <-- tu archivo Excel
OUTPUT_CSV = "output_brinta.csv"  # <-- CSV final

DEFAULTS = {
    "Invoice Date": "2025-01-01",
    "Country": "AR",
    "Currency": "ARS",
    "Item Name": "Servicio",
    "Item Category": "SERV",
    "Document Type": "invoice",
    "Tax registration type": "CUIT",
    "tipo_empresa": "business",
    "Address": "N/A",
    "Postal Code": "0000",
    "State": "CABA",
    "VAT rate": 0.21,
    "VAT Amount": 0.0,
    "Item Amount": 0.0,
}

NUMERIC_COLS = [
    "Item Amount", "VAT Amount", "VAT rate",
    "IIBB CABA amount", "IIBB CABA rate",
    "IIBB Tucuman amount", "IIBB Tucuman rate",
    "IIBB Misiones amount", "IIBB Misiones rate",
    "Invoice Final Amount", "Exchange Rate"
]

IIBB_RATE_COLS = [
    "IIBB CABA rate",
    "IIBB Tucuman rate",
    "IIBB Misiones rate"
]

# =========================
# PROCESO
# =========================
def clean_excel_to_csv(input_excel: str, output_csv: str):
    df = pd.read_excel(input_excel)

    # 1. Limpiar headers
    df.columns = [str(c).strip() for c in df.columns]

    # 2. Normalizar fechas
    for col in df.columns:
        if "date" in col.lower():
            df[col] = pd.to_datetime(df[col], errors="coerce") \
                        .dt.strftime("%Y-%m-%d")

    # 3. Completar campos obligatorios mínimos
    for col, default in DEFAULTS.items():
        if col in df.columns:
            df[col] = df[col].replace("", pd.NA).fillna(default)

    # 4. Forzar columnas numéricas
    for col in NUMERIC_COLS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    # 5. Arreglar tasas IIBB (>1 => porcentaje)
    for col in IIBB_RATE_COLS:
        if col in df.columns:
            df.loc[df[col] > 1, col] = df.loc[df[col] > 1, col] / 100

    # 6. Exportar CSV con comas
    Path(output_csv).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(
        output_csv,
        index=False,
        sep=",",
        encoding="utf-8"
    )

    print("✅ CSV generado correctamente:", output_csv)


# =========================
# EJECUCIÓN
# =========================
if __name__ == "__main__":
    clean_excel_to_csv(INPUT_EXCEL, OUTPUT_CSV)