"""Configuración interactiva local. La clave se introduce sin mostrarse."""
from pathlib import Path
import getpass,json,os,re,urllib.request,urllib.error
ROOT=Path(__file__).resolve().parent

def main():
    print('DockFlow + ElevenLabs: respuestas habladas en español.')
    print('La entrada del micrófono sigue utilizando el reconocimiento del navegador.')
    print('Crea una clave API en tu cuenta ElevenLabs. No la compartas por chat.')
    path=ROOT/'config_voz.local.json';old={}
    if path.exists():
        try:old=json.loads(path.read_text(encoding='utf-8'))
        except (ValueError,OSError):pass
    key=getpass.getpass('Clave API de ElevenLabs (se oculta; Enter conserva la anterior): ').strip() or old.get('api_key','')
    if not key:raise ValueError('Se necesita una clave API para usar ElevenLabs.')
    voices=[]
    try:
        req=urllib.request.Request('https://api.elevenlabs.io/v2/voices?page_size=100',headers={'xi-api-key':key})
        with urllib.request.urlopen(req,timeout=20) as response:voices=json.load(response).get('voices',[])
        print('\nVoces disponibles (elige una que te guste en español):')
        for i,v in enumerate(voices,1):print(str(i)+'. '+str(v.get('name','Sin nombre'))+' · '+v['voice_id'])
    except (urllib.error.URLError,ValueError,KeyError):
        print('No se pudo consultar la lista. Puedes pegar el Voice ID desde ElevenLabs.')
    selection=input('\nNúmero de la voz o Voice ID (Enter conserva el anterior): ').strip()
    if selection.isdigit() and 1<=int(selection)<=len(voices):voice=voices[int(selection)-1]['voice_id']
    else:voice=selection or old.get('voice_id','')
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,128}',voice):raise ValueError('Selecciona una voz o introduce un Voice ID válido.')
    config={'api_key':key,'voice_id':voice,'model_id':'eleven_multilingual_v2'}
    # Escritura atómica y permisos del archivo local, sin imprimir la clave.
    temp=path.with_suffix('.tmp');temp.write_text(json.dumps(config,indent=2),encoding='utf-8');os.chmod(temp,0o600);temp.replace(path)
    print('\nConfiguración guardada solo en este computador.')
    print('No compartas config_voz.local.json: contiene tu clave.')
    print('En la aplicación selecciona ElevenLabs, pulsa Probar voz y activa Responder en voz alta.')
    print('Cada texto generado utiliza los créditos de tu cuenta. Reproducir el mismo audio no solicita otra generación.')
if __name__=='__main__':
    try:main()
    except (ValueError,KeyboardInterrupt,EOFError) as e:
        print('\nConfiguración incompleta: '+str(e));raise SystemExit(1)
