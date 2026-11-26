import json
from functools import wraps
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET
from .models import Scenario, SimulationRun
from .services import serialize,save_model,configure_model,run_model,compare_model,execute_command

def endpoint(fn):
    @wraps(fn)
    def inner(request,*args,**kwargs):
        try:return fn(request,*args,**kwargs)
        except Scenario.DoesNotExist:return JsonResponse({'error':'Modelo no encontrado.'},status=404)
        except (ValueError,TypeError,KeyError,json.JSONDecodeError) as e:return JsonResponse({'error':str(e)},status=400)
    return inner

def body(request):
    if request.content_type!='application/json':raise ValueError('Se requiere JSON.')
    d=json.loads(request.body)
    if not isinstance(d,dict):raise ValueError('Se requiere un objeto JSON.')
    return d
@ensure_csrf_cookie
def index(request):return render(request,'index.html')
@endpoint
def models(request):
    if request.method=='GET':return JsonResponse({'models':[serialize(s) for s in Scenario.objects.order_by('id')]})
    if request.method=='POST':return JsonResponse(save_model(body(request)),status=201)
    return JsonResponse({'error':'Método no permitido.'},status=405)
@endpoint
def model(request,pk):
    if request.method=='GET':return JsonResponse(serialize(Scenario.objects.get(pk=pk)))
    if request.method=='PUT':return JsonResponse(save_model(body(request),pk))
    return JsonResponse({'error':'Método no permitido.'},status=405)
@endpoint
def action(request,pk,verb):
    if request.method!='POST':return JsonResponse({'error':'Usa POST.'},status=405)
    d=body(request)
    if verb=='simulate':return JsonResponse(run_model(pk))
    if verb=='compare':return JsonResponse(compare_model(pk))
    if verb=='command':return JsonResponse(execute_command(pk,d.get('text','')))
    if verb=='configure':return JsonResponse(configure_model(pk,d.get('updates',{})))
    return JsonResponse({'error':'Acción no encontrada.'},status=404)
@require_GET
def history(request):
    rows=SimulationRun.objects.select_related('scenario').order_by('-created')[:30]
    return JsonResponse({'runs':[{'id':r.id,'model':r.scenario.name,'created':r.created.isoformat(),'completed':r.result['completed'],'avg_wait':r.result['avg_wait'],'parameters':r.parameters}for r in rows]})

@endpoint
def speech_status(request):
    from .speech import public_status
    if request.method!='GET':return JsonResponse({'error':'Usa GET.'},status=405)
    from django.conf import settings
    status=public_status();status['access_required']=settings.HOSTED
    return JsonResponse(status)
@endpoint
def speech_audio(request):
    from .speech import convert,SpeechError
    from django.http import HttpResponse
    if request.method!='POST':return JsonResponse({'error':'Usa POST.'},status=405)
    from django.conf import settings
    import os,secrets
    if settings.HOSTED:
        expected=os.environ.get('DOCKFLOW_SERVICE_TOKEN','')
        received=request.headers.get('X-DockFlow-Service-Token','')
        if not expected or not secrets.compare_digest(expected,received):return JsonResponse({'error':'Introduce el código de voz configurado en Render.'},status=403)
    try:
        audio=convert(body(request).get('text',''))
        response=HttpResponse(audio,content_type='audio/mpeg')
        response['Cache-Control']='no-store'
        response['Content-Disposition']='inline; filename="dockflow-respuesta.mp3"'
        return response
    except SpeechError as e:return JsonResponse({'error':str(e)},status=502)

@require_GET
def health(request):
    from django.db import connection
    try:
        with connection.cursor() as cursor:cursor.execute('SELECT 1')
        return JsonResponse({'status':'ok'})
    except Exception:return JsonResponse({'status':'database_unavailable'},status=503)
