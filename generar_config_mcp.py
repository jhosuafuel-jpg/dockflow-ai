import json,sys
from pathlib import Path
root=Path(__file__).resolve().parent
config={'mcpServers':{'dockflow':{'command':sys.executable,'args':[str(root/'mcp_server.py')]}}}
(root/'mcp_config.json').write_text(json.dumps(config,indent=2),encoding='utf-8')
# TOML admite strings literales; Windows no necesita escapar sus barras.
toml="[mcp_servers.dockflow]\ncommand = '"+sys.executable+"'\nargs = ['"+str(root/'mcp_server.py')+"']\n"
(root/'mcp_codex.toml').write_text(toml,encoding='utf-8')
print('Se crearon mcp_config.json y mcp_codex.toml con las rutas de este equipo.')
