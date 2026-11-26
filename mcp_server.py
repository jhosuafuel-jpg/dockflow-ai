"""Servidor MCP stdio real. No requiere el servidor web activo."""
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE','dockflow.settings')
import django
django.setup()
from mcp.server.fastmcp import FastMCP
from terminal.services import configure_model,run_model,compare_model,serialize
from terminal.models import Scenario
from asgiref.sync import sync_to_async
mcp=FastMCP('DockFlow AI')
@mcp.tool()
async def listar_modelos()->list[dict]:
    """Lista los modelos guardados en SQLite y sus identificadores reales."""
    return await sync_to_async(lambda: [serialize(s)for s in Scenario.objects.order_by('id')])()
@mcp.tool()
async def configurar_modelo(model_id:int,muelles:int|None=None,camiones:int|None=None,intervalo_min:float|None=None,servicio_min:float|None=None,jornada_min:float|None=None)->dict:
    """Modifica y guarda un modelo. Entre 1 y 4 muelles, 3 a 6 elementos."""
    values={'docks':muelles,'trucks':camiones,'interval':intervalo_min,'service':servicio_min,'horizon':jornada_min}
    return await sync_to_async(configure_model)(model_id,{k:v for k,v in values.items()if v is not None})
@mcp.tool()
async def ejecutar_simulacion(model_id:int)->dict:
    """Ejecuta eventos discretos y guarda indicadores y detalle de camiones."""
    return await sync_to_async(run_model)(model_id)
@mcp.tool()
async def comparar_escenarios(model_id:int)->dict:
    """Calcula situación inicial y dos alternativas; recomienda con resultados."""
    return await sync_to_async(compare_model)(model_id)
if __name__=='__main__':mcp.run(transport='stdio')
