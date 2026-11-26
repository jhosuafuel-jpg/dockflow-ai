"""Prueba un cliente real MCP contra el proceso stdio; usa una DB temporal."""
import asyncio,os,sys,tempfile,subprocess,json
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
ROOT=Path(__file__).resolve().parent
async def main():
    with tempfile.TemporaryDirectory() as temp:
        env={**os.environ,'DOCKFLOW_DB':str(Path(temp)/'test.sqlite3')}
        for args in [['migrate','--noinput'],['seed_demo']]:subprocess.run([sys.executable,str(ROOT/'manage.py'),*args],env=env,check=True,capture_output=True)
        async with stdio_client(StdioServerParameters(command=sys.executable,args=[str(ROOT/'mcp_server.py')],env=env)) as (read,write):
            async with ClientSession(read,write) as session:
                await session.initialize();listed=await session.list_tools();names=[t.name for t in listed.tools];assert 'configurar_modelo'in names and 'ejecutar_simulacion'in names
                def data(r):
                    assert not r.isError,r
                    return r.structuredContent or json.loads(r.content[0].text)
                # Array-returning tool may wrap its structured content under result.
                listing=await session.call_tool('listar_modelos',{});assert not listing.isError,listing
                cfg=data(await session.call_tool('configurar_modelo',{'model_id':1,'muelles':1,'camiones':3,'intervalo_min':10,'servicio_min':25,'jornada_min':100}));assert cfg['parameters']['trucks']==3
                run=data(await session.call_tool('ejecutar_simulacion',{'model_id':1}));assert run['result']['avg_wait']==15;assert run['result']['completed']==3
                compared=data(await session.call_tool('comparar_escenarios',{'model_id':1}));assert len(compared['scenarios'])==3
                print(json.dumps({'status':'PASS','transport':'stdio','tools':names,'manual_wait':run['result']['avg_wait'],'completed':run['result']['completed'],'scenarios':3},ensure_ascii=False,indent=2))
if __name__=='__main__':asyncio.run(main())
