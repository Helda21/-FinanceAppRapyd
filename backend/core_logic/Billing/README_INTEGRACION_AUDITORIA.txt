
# Integración rápida de Auditoría (sin tocar tu lógica)

1) Copia estos archivos a la misma carpeta donde ejecutas tu app:
   - `blockchain_auditoria.py`
   - `auditoria_agente.py`
   - `auditoria_hooks.py`  ← (nuevo)

2) En `rev.py` (o donde construyes los resultados), añade los imports al inicio:
   ```python
   import sys
   sys.path.append("/mnt/data")  # o la ruta donde pusiste los módulos
   from auditoria_hooks import audit_resumen_hook, audit_tpv_hook, attach_audit_button
   ```

3) Después de construir **`resumen`** (Ingreso), llama:
   ```python
   hallazgos = audit_resumen_hook(resumen, diff_threshold=1.0)
   print(f"[Agente] Ingresos hallazgos: {len(hallazgos)}")
   ```

4) Después de construir **`resultado_df`** (TPV), llama:
   ```python
   hallazgos_tpv = audit_tpv_hook(resultado_df, diff_threshold=1.0)
   print(f"[Agente] TPV hallazgos: {len(hallazgos_tpv)}")
   ```

5) (Opcional) En tus ventanas Tkinter (Resultados Ingresos/TPV), agrega el botón de auditoría:
   ```python
   # dentro del __init__(self, ...):
   attach_audit_button(self, "🔒 Ver auditoría")
   ```

6) Configura una clave HMAC propia (recomendado en producción):
   - En tu entorno: `export LEDGER_SECRET="tu-clave-secreta"` (Linux/Mac) o
     `setx LEDGER_SECRET "tu-clave-secreta"` (Windows PowerShell).

**¿Qué se guarda?** `audit_log.jsonl` (JSON Lines) con cada hallazgo como un bloque enlazado con hash y firma.
**¿Cómo audito?** El botón “Ver auditoría” valida la cadena; también puedes llamar programáticamente `get_audit_ledger().is_valid()`.
