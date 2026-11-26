"""Clasificador bayesiano local de intenciones + extracción validada de entidades.
No genera indicadores: todas las respuestas numéricas provienen de engine.py.
"""
import re, unicodedata, math, collections, json, os, urllib.request
EXAMPLES={
 'simulate':['simula la operacion','ejecuta la simulacion','inicia el calculo','simular ocho horas','calcula las esperas','corre el modelo'],
 'query':['consulta resultados','dime el tiempo de espera','cuantos camiones se atendieron','muestra indicadores','cual es la ocupacion','revisa el resultado'],
 'compare':['compara escenarios','compara dos alternativas','recomienda el mejor escenario','que alternativa conviene','evalua las opciones','comparar capacidad'],
 'configure':['configura tres muelles','modifica veinte camiones','cambia el tiempo de descarga','crea dos muelles','usa cuarenta camiones','establece la jornada']}

def normalize(text):
    return ''.join(c for c in unicodedata.normalize('NFD',text.lower()) if unicodedata.category(c)!='Mn')
def tokens(text): return re.findall(r'[a-z]+',normalize(text))
def predict_intent(text):
    counts={k:collections.Counter(tokens(' '.join(v))) for k,v in EXAMPLES.items()}
    vocab=set(w for c in counts.values() for w in c); ts=[t for t in tokens(text) if t in vocab]
    if not ts:return 'unknown',0.
    scores={k:sum(math.log((c[t]+1)/(sum(c.values())+len(vocab))) for t in ts) for k,c in counts.items()}
    top=max(scores.values()); probs={k:math.exp(v-top) for k,v in scores.items()}; total=sum(probs.values()); k=max(probs,key=probs.get)
    return k,probs[k]/total

NUMBERS={'un':1,'uno':1,'una':1,'dos':2,'tres':3,'cuatro':4,'cinco':5,'seis':6,'siete':7,'ocho':8,'nueve':9,'diez':10,'once':11,'doce':12,'quince':15,'veinte':20,'veinticinco':25,'treinta':30,'cuarenta':40,'cincuenta':50,'sesenta':60}

def local_plan(text):
    s=normalize(text); s=re.sub(r'(\d),(\d)',r'\1.\2',s); s=re.sub(r'\b('+ '|'.join(NUMBERS)+r')\b',lambda m:str(NUMBERS[m[0]]),s)
    value=r'(\d+(?:\.\d+)?)'
    patterns={'docks':value+r'\s*muelles?','trucks':value+r'\s*camiones?','interval':r'(?:cada|intervalo(?: de llegada)?(?: de)?)\s*'+value,'service':r'(?:descarga|carga|servicio)(?: de| en| a| dura|:)?\s*'+value,'horizon':r'(?:jornada|duracion|simula(?:r)?|simulacion de)(?: de| durante| por|:)?\s*'+value+r'\s*(horas?|minutos?)?'}
    updates={}
    for field,pattern in patterns.items():
        m=re.search(pattern,s)
        if m: updates[field]=float(m[1])*(60 if field=='horizon' and m[2] and m[2].startswith('hora') else 1)
    if re.search(r'\b(variable|variables|aleatorio|aleatoria)\b',s):updates['mode']='random'
    if re.search(r'\b(constante|constantes)\b',s):updates['mode']='fixed'
    if re.search(r'\b(compara|comparar|recomienda|alternativas)\b',s):action='compare'
    elif re.search(r'\b(simula|simular|ejecuta|inicia|calcula|corre)\b',s):action='simulate'
    elif re.search(r'\b(consulta|resultados|indicadores|ocupacion|atendieron)\b',s):action='query'
    elif updates:action='configure'
    else:
        action,confidence=predict_intent(text)
        if confidence<.48:action='unknown'
    learned,confidence=predict_intent(text)
    return {'action':action,'updates':updates,'intent_classifier':learned,'confidence':round(confidence,3),'provider':'IA local: clasificador bayesiano y entidades validadas'}

def plan(text):
    if not isinstance(text,str) or not 1<=len(text.strip())<=1500:raise ValueError('Escribe una instrucción de 1 a 1500 caracteres.')
    # API opcional compatible con chat/completions. Solo interpreta acciones;
    # las cifras y recomendaciones siguen calculándose localmente.
    url=os.environ.get('DOCKFLOW_AI_URL'); model=os.environ.get('DOCKFLOW_AI_MODEL'); key=os.environ.get('DOCKFLOW_AI_KEY','')
    if url and model:
        try:
            if not (url.startswith('https://') or url.startswith('http://localhost:') or url.startswith('http://127.0.0.1:')):raise ValueError('Usa HTTPS o una API local.')
            prompt='Interpreta órdenes de simulación. Devuelve SOLO JSON {"action":"configure|simulate|query|compare|unknown","updates":{}}. Campos admitidos: docks (1-4), trucks, interval y service en minutos, horizon en minutos, mode fixed o random. No inventes valores ni resultados. Convierte horas a minutos. No incluyas parámetros no solicitados.'
            body=json.dumps({'model':model,'messages':[{'role':'system','content':prompt},{'role':'user','content':text}],'temperature':0}).encode()
            req=urllib.request.Request(url,data=body,headers={'Content-Type':'application/json',**({'Authorization':'Bearer '+key} if key else {})})
            with urllib.request.urlopen(req,timeout=20) as r: data=json.load(r)
            obj=json.loads(data['choices'][0]['message']['content']); action=obj.get('action'); updates=obj.get('updates',{})
            if action not in ['configure','simulate','query','compare','unknown'] or not isinstance(updates,dict):raise ValueError('Respuesta inválida')
            if set(updates)-{'docks','trucks','interval','service','horizon','mode'}:raise ValueError('Campos inválidos')
            return {'action':action,'updates':updates,'provider':'Modelo de IA mediante API','confidence':None}
        except Exception:
            obj=local_plan(text);obj['notice']='La API no respondió con un plan válido; se utilizó IA local.';return obj
    return local_plan(text)
