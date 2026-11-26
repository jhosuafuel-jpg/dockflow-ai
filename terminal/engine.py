"""Simulación de eventos discretos FIFO. Sin dependencia de la interfaz ni de la IA."""
import math, random
DEFAULT={'trucks':30,'docks':1,'interval':10.,'service':25.,'horizon':480.,'dock_cost':12.,'wait_cost':20.,'seed':42,'mode':'fixed'}
BOUNDS={'trucks':(1,500,int),'docks':(1,4,int),'interval':(.1,240,float),'service':(.1,480,float),'horizon':(1,2880,float),'dock_cost':(0,10000,float),'wait_cost':(0,10000,float),'seed':(1,999999,int)}
def validate(raw):
    if not isinstance(raw,dict): raise ValueError('Los parámetros deben ser un objeto.')
    if set(raw)-set(DEFAULT): raise ValueError('Hay parámetros desconocidos.')
    p={**DEFAULT,**raw}
    for k,(lo,hi,typ) in BOUNDS.items():
        v=p[k]
        if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not lo<=v<=hi or (typ is int and v!=int(v)): raise ValueError(f'{k}: valor requerido entre {lo} y {hi}.')
        p[k]=typ(v)
    if p['mode'] not in ('fixed','random'): raise ValueError('Modo inválido.')
    return p

def elements_for(p):
    return [{'id':'entry','kind':'entry','name':'Acceso','x':8,'y':44}]+[{'id':f'dock-{i+1}','kind':'dock','name':f'Muelle {i+1}','x':45,'y':12+i*21} for i in range(p['docks'])]+[{'id':'exit','kind':'exit','name':'Salida','x':83,'y':44}]

def validate_elements(elements,p):
    if not isinstance(elements,list) or len(elements)!=p['docks']+2: raise ValueError('El modelo requiere un acceso, de 1 a 4 muelles y una salida: 3 a 6 elementos.')
    counts={'entry':0,'dock':0,'exit':0}; ids=set()
    for e in elements:
        if not isinstance(e,dict) or e.get('kind') not in counts: raise ValueError('Tipo de elemento inválido.')
        counts[e['kind']]+=1
        if not isinstance(e.get('id'),str) or not e['id'] or e['id'] in ids: raise ValueError('Identificadores inválidos.')
        ids.add(e['id'])
        if not isinstance(e.get('name'),str) or not 1<=len(e['name'])<=50: raise ValueError('Nombre del elemento inválido.')
        for axis in ['x','y']:
            if isinstance(e.get(axis),bool) or not isinstance(e.get(axis),(int,float)) or not math.isfinite(e[axis]) or not 0<=e[axis]<=95: raise ValueError('Posición fuera del área.')
    if counts!={'entry':1,'dock':p['docks'],'exit':1}: raise ValueError('La estructura del modelo no coincide con los muelles.')
    return elements

def simulate(raw):
    p=validate(raw); rng=random.Random(p['seed']); arrivals=[]; services=[]; arrival=0.
    # Pre-generar las mismas llegadas y servicios para todas las alternativas.
    for i in range(p['trucks']):
        if i: arrival+=rng.expovariate(1/p['interval']) if p['mode']=='random' else p['interval']
        if arrival>=p['horizon']: break
        arrivals.append(arrival); services.append(rng.uniform(.7,1.3)*p['service'] if p['mode']=='random' else p['service'])
    free=[0.]*p['docks']; rows=[]
    for i,(a,duration) in enumerate(zip(arrivals,services)):
        dock=min(range(p['docks']),key=lambda j:free[j]); start=max(a,free[dock]); end=start+duration; free[dock]=end
        rows.append({'id':i+1,'arrival':a,'dock':dock+1,'start':start,'end':end,'service':duration,'wait':start-a})
    n=len(rows); completed=sum(r['end']<=p['horizon'] for r in rows)
    busy=sum(max(0,min(r['end'],p['horizon'])-r['start']) for r in rows)
    waiting=sum(max(0,min(r['start'],p['horizon'])-r['arrival']) for r in rows)
    events=[]
    for r in rows:
        if r['start']>r['arrival']:
            events.append((r['arrival'],1))
            if r['start']<=p['horizon']: events.append((r['start'],-1))
    q=maximum=0
    for _,v in sorted(events,key=lambda x:(x[0],x[1])): q+=v;maximum=max(maximum,q)
    costs=p['docks']*p['dock_cost']*p['horizon']/60+waiting*p['wait_cost']/60
    points=[]
    for i in range(49):
        t=p['horizon']*i/48
        points.append({'time':t,'queue':sum(r['arrival']<=t<r['start'] for r in rows)})
    return {'parameters':p,'rows':rows,'arrived':n,'completed':completed,'pending':n-completed,'avg_wait':sum(r['wait'] for r in rows)/n if n else 0.,'max_queue':maximum,'utilization':busy/(p['docks']*p['horizon'])*100,'cost':costs,'finish':max((r['end'] for r in rows),default=0),'queue_series':points}

def compare(raw):
    p=validate(raw); variants=[('Situación inicial',p),('Alternativa 1: capacidad',dict(p,docks=min(4,p['docks']+1))),('Alternativa 2: servicio ágil',dict(p,service=p['service']*.8))]
    # Si ya existen 4 muelles, la alternativa de capacidad libera uno para evaluar ahorro.
    if p['docks']==4: variants[1]=('Alternativa 1: tres muelles',dict(p,docks=3))
    results=[{'label':label,**simulate(v)} for label,v in variants]
    best=min(results,key=lambda r:(r['pending'],r['cost'],r['avg_wait']))
    baseline=results[0]
    reduction=(baseline['avg_wait']-best['avg_wait'])/baseline['avg_wait']*100 if baseline['avg_wait'] else 0
    recommendation=f"Se recomienda {best['label'].lower()}: {best['completed']} de {best['arrived']} camiones completados, espera media de {best['avg_wait']:.2f} min y costo de jornada de USD {best['cost']:.2f}. La espera disminuye {reduction:.1f}% frente a la situación inicial. Se prioriza completar camiones y después el menor costo."
    return {'scenarios':results,'recommendation':recommendation,'prediction':f"Con estas condiciones se estima completar {best['completed']} camiones durante {p['horizon']/60:.1f} horas.",'limitation':'La reducción de servicio del 20% es un supuesto de mejora; su inversión no está incluida. Validar viabilidad y costos antes de decidir.'}
