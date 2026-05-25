# MCP a Power BI Desktop (Baxter.pbix)

Este servidor MCP se conecta al modelo tabular local que Power BI Desktop levanta en `localhost:<puerto>`.

## 1) Prerrequisitos

- Power BI Desktop abierto con `Baxter.pbix`.
- Python 3.10+.
- ADOMD.NET / proveedor MSOLAP instalado (normalmente viene con Power BI Desktop/SSMS).

## 2) Instalar dependencias

```powershell
cd C:\Users\Windows 10\Downloads\proyecto\mcp\powerbi_desktop
pip install -r requirements.txt
```

## 3) Ejecutar servidor MCP

```powershell
python server.py
```

## 4) Configurar cliente MCP (ejemplo)

```json
{
  "mcpServers": {
    "powerbi-desktop": {
      "command": "python",
      "args": [
        "C:/Users/Windows 10/Downloads/proyecto/mcp/powerbi_desktop/server.py"
      ]
    }
  }
}
```

## 5) Herramientas expuestas

- `list_models`: modelos/catálogos disponibles.
- `list_tables`: tablas del modelo abierto.
- `run_dax(dax)`: ejecuta DAX libre.

## Nota

Si tienes varias instancias de Power BI abiertas y quieres fijar puerto, define:

```powershell
$env:PBI_PORT="<puerto>"
python server.py
```
