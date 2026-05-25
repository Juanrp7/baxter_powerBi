import os
import sys
from typing import Any
from decimal import Decimal

import psutil
import clr
from fastmcp import FastMCP

mcp = FastMCP("powerbi-desktop")


def _bootstrap_adomd() -> None:
    pbi_bin = r"C:\Program Files\Microsoft Power BI Desktop\bin"
    if os.path.isdir(pbi_bin):
        if pbi_bin not in sys.path:
            sys.path.append(pbi_bin)
        os.environ["PATH"] = pbi_bin + ";" + os.environ.get("PATH", "")
    clr.AddReference("Microsoft.PowerBI.AdomdClient")


_bootstrap_adomd()


def _discover_powerbi_port() -> str:
    for proc in psutil.process_iter(["name", "cmdline", "pid"]):
        try:
            name = (proc.info.get("name") or "").lower()
            if name != "msmdsrv.exe":
                continue

            # Prefer the actual LISTEN socket owned by msmdsrv. This is the
            # most reliable signal across Power BI Desktop versions.
            try:
                for conn in proc.net_connections(kind="inet"):
                    if conn.status != psutil.CONN_LISTEN:
                        continue
                    if not conn.laddr:
                        continue
                    port = getattr(conn.laddr, "port", None)
                    if port:
                        return str(port)
            except (psutil.AccessDenied, psutil.ZombieProcess):
                pass

            # Fallback for older launches where the port appears in cmdline.
            cmdline = proc.info.get("cmdline") or []
            for token in cmdline:
                if token.startswith("-s") and ":" in token:
                    return token.split(":")[-1].strip('"')
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    raise RuntimeError(
        "No se detecto instancia local de Analysis Services de Power BI Desktop. "
        "Abre Baxter.pbix en Power BI Desktop e intenta de nuevo."
    )


def _conn_str() -> str:
    port = os.getenv("PBI_PORT") or _discover_powerbi_port()
    return f"Provider=MSOLAP;Data Source=localhost:{port};"


def _query_dax(dax: str) -> list[dict[str, Any]]:
    from Microsoft.AnalysisServices.AdomdClient import AdomdConnection

    def _normalize(value: Any) -> Any:
        if value is None or isinstance(value, (str, int, float, bool)):
            return value
        if isinstance(value, Decimal):
            return float(value)
        # Convert CLR values (Guid, DateTime, enums, etc.) to stable JSON-friendly text.
        return str(value)

    conn = AdomdConnection(_conn_str())
    conn.Open()
    try:
        cmd = conn.CreateCommand()
        cmd.CommandText = dax
        reader = cmd.ExecuteReader()
        try:
            cols = [reader.GetName(i) for i in range(reader.FieldCount)]
            rows = []
            while reader.Read():
                rows.append({cols[i]: _normalize(reader.GetValue(i)) for i in range(len(cols))})
            return rows
        finally:
            reader.Close()
    finally:
        conn.Close()


@mcp.tool
def list_models() -> list[dict[str, Any]]:
    """Lista catalogos/modelos disponibles en la instancia de Power BI Desktop."""
    return _query_dax("SELECT * FROM $SYSTEM.DBSCHEMA_CATALOGS")


@mcp.tool
def list_tables() -> list[dict[str, Any]]:
    """Lista tablas del modelo tabular activo."""
    return _query_dax("SELECT * FROM $SYSTEM.TMSCHEMA_TABLES")


@mcp.tool
def run_dax(dax: str) -> list[dict[str, Any]]:
    """Ejecuta una consulta DAX contra el modelo abierto en Power BI Desktop."""
    return _query_dax(dax)


if __name__ == "__main__":
    mcp.run()
