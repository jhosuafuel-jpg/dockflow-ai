from django.db import transaction
from .models import Scenario, SimulationRun
from .engine import validate,validate_elements,elements_for,simulate,compare
from .assistant import plan

def serialize(s):return {'id':s.id,'name':s.name,'parameters':s.parameters,'elements':s.elements,'updated':s.updated.isoformat()}
def save_model(data,pk=None):
    p=validate(data.get('parameters',{})); elements=validate_elements(data.get('elements',elements_for(p)),p);name=data.get('name','Mi terminal')
    if not isinstance(name,str) or not 1<=len(name.strip())<=100:raise ValueError('Nombre requerido, máximo 100 caracteres.')
    if pk:
        s=Scenario.objects.get(pk=pk);s.name=name.strip();s.parameters=p;s.elements=elements;s.save()
    else:s=Scenario.objects.create(name=name.strip(),parameters=p,elements=elements)
    return serialize(s)
def configure_model(model_id,updates):
    s=Scenario.objects.get(pk=model_id);p=validate({**s.parameters,**updates});s.parameters=p
    if sum(e['kind']=='dock' for e in s.elements)!=p['docks']:s.elements=elements_for(p)
    s.save();return serialize(s)
def run_model(model_id):
    s=Scenario.objects.get(pk=model_id);r=simulate(s.parameters);run=SimulationRun.objects.create(scenario=s,parameters=s.parameters,result=r);return {'run_id':run.id,'result':r}
def compare_model(model_id):
    s=Scenario.objects.get(pk=model_id);r=compare(s.parameters)
    with transaction.atomic():
        for item in r['scenarios']:SimulationRun.objects.create(scenario=s,parameters=item['parameters'],result=item)
    return r
@transaction.atomic
def execute_command(model_id,text):
    interpretation=plan(text); action=interpretation['action'];out={'interpretation':interpretation}
    if action=='unknown':out['message']='No se reconoció una acción. Prueba «configura dos muelles», «simula ocho horas», «consulta resultados» o «compara alternativas».';return out
    if interpretation['updates']:out['model']=configure_model(model_id,interpretation['updates'])
    else:out['model']=serialize(Scenario.objects.get(pk=model_id))
    if action=='simulate':
        out.update(run_model(model_id));r=out['result'];out['message']=f"Simulación ejecutada: {r['completed']} de {r['arrived']} camiones completados; espera media {r['avg_wait']:.2f} min."
    elif action=='compare':out['comparison']=compare_model(model_id);out['message']=out['comparison']['recommendation']
    elif action=='query':
        s=Scenario.objects.get(pk=model_id);last=SimulationRun.objects.filter(scenario=s,parameters=s.parameters).order_by('-created').first()
        if last:
            r=last.result;out['result']=r;out['message']=f"Última simulación de este modelo: espera {r['avg_wait']:.2f} min, ocupación {r['utilization']:.2f}%, {r['completed']} camiones completados."
        else:out['message']='No hay resultados para los parámetros actuales. Di «simula la operación».'
    else:out['message']='Modelo configurado y guardado en SQLite. Puedes decir «simula ocho horas».'
    return out
