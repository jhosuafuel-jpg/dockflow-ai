"""Síntesis ElevenLabs desde Django: la clave nunca llega al navegador."""
import json,os,re,socket,urllib.request,urllib.error
from pathlib import Path
from django.conf import settings
class SpeechError(Exception):pass

def config():
    local={};path=Path(settings.BASE_DIR)/'config_voz.local.json'
    if path.exists():
        try:local=json.loads(path.read_text(encoding='utf-8'))
        except (ValueError,OSError):pass
    if not isinstance(local,dict):local={}
    return {'key':os.environ.get('ELEVENLABS_API_KEY') or local.get('api_key',''),
            'voice_id':os.environ.get('ELEVENLABS_VOICE_ID') or local.get('voice_id',''),
            'model_id':os.environ.get('ELEVENLABS_MODEL_ID') or local.get('model_id','eleven_multilingual_v2')}

def public_status():
    c=config()
    return {'configured':bool(c['key'] and c['voice_id']),'voice_id':c['voice_id'],'model_id':c['model_id'],'provider':'ElevenLabs','instructions':'Ejecuta CONFIGURAR_VOZ_ELEVENLABS_WINDOWS.bat para conectar tu cuenta.'}

def convert(text):
    if not isinstance(text,str) or not 1<=len(text.strip())<=2500:raise ValueError('La respuesta de voz debe tener de 1 a 2500 caracteres.')
    c=config()
    if not c['key'] or not c['voice_id']:raise SpeechError('Falta configurar ElevenLabs. Ejecuta CONFIGURAR_VOZ_ELEVENLABS_WINDOWS.bat o selecciona Voz del navegador.')
    if any(ch.isspace() for ch in c['key']):raise SpeechError('La clave de ElevenLabs contiene espacios o saltos de línea.')
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,128}',c['voice_id']):raise SpeechError('El identificador de voz no es válido.')
    text=re.sub(r'(\d)\.(\d)',r'\1,\2',text)
    payload=json.dumps({'text':text,'model_id':c['model_id'],'voice_settings':{'stability':.5,'similarity_boost':.75}}).encode()
    req=urllib.request.Request('https://api.elevenlabs.io/v1/text-to-speech/'+c['voice_id']+'?output_format=mp3_44100_128',data=payload,headers={'xi-api-key':c['key'],'Content-Type':'application/json','Accept':'audio/mpeg'})
    try:
        with urllib.request.urlopen(req,timeout=30) as response:
            audio=response.read(8*1024*1024+1)
            if not audio or len(audio)>8*1024*1024:raise SpeechError('El proveedor devolvió un audio vacío o demasiado grande.')
            if not response.headers.get('Content-Type','').lower().startswith(('audio/','application/octet-stream')):raise SpeechError('El proveedor no devolvió un archivo de audio.')
            return audio
    except urllib.error.HTTPError as e:
        errors={401:'Clave de ElevenLabs no válida.',403:'Tu clave o plan no permite usar esta voz o este modelo.',404:'No se encontró la voz o el modelo.',429:'ElevenLabs limitó la solicitud o no hay créditos disponibles.'}
        raise SpeechError(errors.get(e.code,'ElevenLabs no pudo generar la voz. Revisa tu cuenta y vuelve a intentarlo.')) from None
    except (urllib.error.URLError,TimeoutError,socket.timeout):raise SpeechError('No fue posible conectar con ElevenLabs. Revisa Internet o usa Voz del navegador.') from None
