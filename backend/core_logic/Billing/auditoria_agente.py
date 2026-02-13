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

import time, json, hashlib
import pandas as pd
from typing import Dict, List, Any, Optional
from blockchain_auditoria import BlockchainAudit

def hash_inputs(obj: Any) -> str:
    return hashlib.sha256(json.dumps(obj, default=str, sort_keys=True).encode()).hexdigest()

def _find_col(df: pd.DataFrame, names: List[str]) -> Optional[str]:
    low = [c.lower() for c in df.columns]
    for name in names:
        if name.lower() in low:
            return df.columns[low.index(name.lower())]
    return None

class ConciliacionAgent:
    def __init__(self, ledger: BlockchainAudit, diff_threshold: float = 1.0):
        self.ledger = ledger
        self.diff_threshold = diff_threshold

    def _log(self, tipo: str, detalle: Dict[str, Any], contexto: Optional[Dict[str, Any]] = None):
        record = {
            "ts": time.time(),
            "tipo": tipo,
            "detalle": detalle,
            "contexto": contexto or {}
        }
        self.ledger.add_record(record)
        return record

    def audit_resumen(self, resumen: Dict[str, pd.DataFrame]) -> List[Dict[str, Any]]:
        hallazgos = []

        # 1) Diferencias por concepto
        if "conciliacion_concepto" in resumen:
            dfc = resumen["conciliacion_concepto"].copy()
            diff_cols = [c for c in dfc.columns if "diferenc" in c.lower()]
            concept_col = _find_col(dfc, ["concepto", "Concepto", "detalle", "Detalle"])
            for col in diff_cols:
                try:
                    vals = pd.to_numeric(dfc[col], errors="coerce")
                except Exception:
                    continue
                df_bad = dfc[vals.abs() > self.diff_threshold]
                for _, row in df_bad.iterrows():
                    h = {
                        "regla": "diff_por_concepto",
                        "concepto": row.get(concept_col, "N/A") if concept_col else "N/A",
                        "columna": col,
                        "valor": float(row[col]) if pd.notna(row[col]) else None,
                    }
                    hallazgos.append(self._log("conciliacion_concepto", h))

        # 2) Cuentas contables esperadas 42xxx/43xxx/44xxx
        if "cuentas_contables" in resumen:
            dcc = resumen["cuentas_contables"].copy()
            cuenta_col = _find_col(dcc, ["cuenta", "Cuenta", "account", "Account"])
            if cuenta_col:
                dcc["cuenta_str"] = dcc[cuenta_col].astype(str)
                df_unexp = dcc[~dcc["cuenta_str"].str.match(r"^(42|43|44)\d+")]
                for _, row in df_unexp.iterrows():
                    h = {
                        "regla": "cuenta_no_esperada",
                        "cuenta": row[cuenta_col],
                        "fila_hash": hash_inputs(row.to_dict())
                    }
                    hallazgos.append(self._log("cuentas_contables", h))

        # 3) Outliers en medios de pago (gross/transfer)
        if "medios_pago" in resumen:
            dmp = resumen["medios_pago"].copy()
            for col in dmp.columns:
                if any(k in col.lower() for k in ["gross", "transfer"]):
                    series = pd.to_numeric(dmp[col], errors="coerce")
                    q99 = series.quantile(0.99)
                    df_out = dmp[series > q99]
                    medio_col = _find_col(dmp, ["medio", "Medio", "payment_method"])
                    for _, row in df_out.iterrows():
                        h = {
                            "regla": "outlier_medio_pago",
                            "columna": col,
                            "valor": float(row[col]) if pd.notna(row[col]) else None,
                            "medio": row.get(medio_col, "N/A") if medio_col else "N/A"
                        }
                        hallazgos.append(self._log("medios_pago", h))

        return hallazgos

    def audit_tpv(self, df_tpv: pd.DataFrame) -> List[Dict[str, Any]]:
        hallazgos = []
        revenue_col = _find_col(df_tpv, ["revenue_reported", "revenue", "ingreso", "Ingreso"])
        net_col = _find_col(df_tpv, ["net", "neto", "Neto"])
        if revenue_col and net_col:
            df = df_tpv.copy()
            rev = pd.to_numeric(df[revenue_col], errors="coerce")
            net = pd.to_numeric(df[net_col], errors="coerce")
            delta = rev - net
            bad = df[delta.abs() > self.diff_threshold]
            for _, row in bad.iterrows():
                h = {
                    "regla": "delta_tpv_revenue",
                    "delta": float((row[revenue_col] - row[net_col])) if (pd.notna(row[revenue_col]) and pd.notna(row[net_col])) else None,
                    "fila_hash": hash_inputs(row.to_dict())
                }
                hallazgos.append(self._log("tpv", h))
        return hallazgos