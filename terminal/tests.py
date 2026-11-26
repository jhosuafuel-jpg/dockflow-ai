import json, math
from django.test import TestCase,Client,SimpleTestCase
from unittest.mock import patch
from .engine import DEFAULT,simulate,compare,elements_for,validate
from .assistant import plan,predict_intent
from .models import Scenario,SimulationRun
from .services import save_model,execute_command

class EngineTests(SimpleTestCase):
    def test_manual_case(self):
        r=simulate({**DEFAULT,'trucks':3,'horizon':100})
        self.assertEqual([x['arrival'] for x in r['rows']],[0,10,20]);self.assertEqual([x['start']for x in r['rows']],[0,25,50]);self.assertEqual([x['wait']for x in r['rows']],[0,15,30]);self.assertEqual(r['avg_wait'],15);self.assertEqual(r['utilization'],75);self.assertEqual(r['completed'],3);self.assertEqual(r['max_queue'],2)
    def test_capacity_removes_wait(self):self.assertEqual(simulate({**DEFAULT,'trucks':3,'docks':3})['avg_wait'],0)
    def test_closing_excludes_arrivals_at_boundary(self):
        r=simulate({**DEFAULT,'horizon':20});self.assertEqual(r['arrived'],2);self.assertEqual(r['completed'],0);self.assertEqual(r['max_queue'],1);self.assertEqual(r['utilization'],100)
    def test_max_queue_does_not_count_after_closing(self):
        r=simulate({**DEFAULT,'trucks':3,'horizon':21});self.assertEqual(r['max_queue'],2)
    def test_cost_manual(self):
        r=simulate({**DEFAULT,'trucks':3,'horizon':100});self.assertAlmostEqual(r['cost'],35)
    def test_reproducible_random(self):
        p={**DEFAULT,'mode':'random'};self.assertEqual(simulate(p),simulate(p));a=simulate(p);b=simulate({**p,'docks':2});self.assertEqual([(r['arrival'],r['service'])for r in a['rows']],[(r['arrival'],r['service'])for r in b['rows']])
    def test_nonoverlapping_docks_and_fifo(self):
        r=simulate({**DEFAULT,'mode':'random','docks':2,'trucks':100});rows=r['rows'];self.assertEqual(sorted(x['start']for x in rows),[x['start']for x in rows]);
        for d in (1,2):
            group=[x for x in rows if x['dock']==d]
            for a,b in zip(group,group[1:]):self.assertLessEqual(a['end'],b['start'])
    def test_invalid_values(self):
        for patcher in [{'docks':5},{'trucks':1.5},{'interval':0},{'horizon':float('nan')},{'mode':'oops'},{'docks':True}]:
            with self.assertRaises(ValueError):validate({**DEFAULT,**patcher})
    def test_three_alternatives(self):
        c=compare(DEFAULT);self.assertEqual(len(c['scenarios']),3);self.assertEqual([r['parameters']['docks']for r in c['scenarios']],[1,2,1]);self.assertEqual(c['scenarios'][2]['parameters']['service'],20);self.assertIn('recomienda',c['recommendation'])
    def test_upper_capacity_distinct(self):
        c=compare({**DEFAULT,'docks':4});self.assertEqual(c['scenarios'][1]['parameters']['docks'],3)
    def test_nlp_orders(self):
        with patch.dict('os.environ',{'DOCKFLOW_AI_URL':''}):
            a=plan('Configura dos muelles');self.assertEqual(a['updates']['docks'],2);self.assertEqual(a['action'],'configure');b=plan('Simula ocho horas');self.assertEqual(b['updates']['horizon'],480);self.assertEqual(b['action'],'simulate');self.assertEqual(plan('consulta resultados')['action'],'query');self.assertEqual(plan('compara alternativas')['action'],'compare');self.assertEqual(plan('hola')['action'],'unknown')
    def test_compound_order(self):
        a=plan('Crea tres muelles, agrega cuarenta camiones y simula ocho horas');self.assertEqual(a['updates']['docks'],3);self.assertEqual(a['updates']['trucks'],40);self.assertEqual(a['action'],'simulate')
    def test_api_plan(self):
        from io import BytesIO
        payload={'choices':[{'message':{'content':json.dumps({'action':'simulate','updates':{'horizon':480}})}}]}
        with patch.dict('os.environ',{'DOCKFLOW_AI_URL':'https://example.org/chat/completions','DOCKFLOW_AI_MODEL':'test'}),patch('urllib.request.urlopen',return_value=BytesIO(json.dumps(payload).encode())):
            self.assertEqual(plan('simula ocho horas')['provider'],'Modelo de IA mediante API')

class AppTests(TestCase):
    def setUp(self):self.s=Scenario.objects.create(name='Caso',parameters=DEFAULT,elements=elements_for(DEFAULT))
    def post(self,url,data):return self.client.post(url,json.dumps(data),content_type='application/json')
    def test_crud_and_run(self):
        r=self.post('/api/models/',{'name':'Nuevo','parameters':{**DEFAULT,'docks':2},'elements':elements_for({**DEFAULT,'docks':2})});self.assertEqual(r.status_code,201);pk=r.json()['id'];r=self.post(f'/api/models/{pk}/simulate/',{});self.assertEqual(r.status_code,200);self.assertEqual(SimulationRun.objects.count(),1)
    def test_configure_simulate_query_and_compare(self):
        for text in ['configura dos muelles','simula ocho horas','consulta resultados','compara alternativas']:
            r=self.post(f'/api/models/{self.s.id}/command/',{'text':text});self.assertEqual(r.status_code,200,r.content)
        self.s.refresh_from_db();self.assertEqual(self.s.parameters['docks'],2);self.assertEqual(len(self.s.elements),4);self.assertEqual(SimulationRun.objects.count(),4)
    def test_invalid_command_rolls_back(self):
        r=self.post(f'/api/models/{self.s.id}/command/',{'text':'configura 9 muelles y simula'});self.assertEqual(r.status_code,400);self.s.refresh_from_db();self.assertEqual(self.s.parameters['docks'],1);self.assertEqual(SimulationRun.objects.count(),0)
    def test_model_validation(self):
        r=self.post('/api/models/',{'name':'Mal','parameters':DEFAULT,'elements':[]});self.assertEqual(r.status_code,400)
    def test_csrf(self):
        c=Client(enforce_csrf_checks=True);self.assertEqual(c.post('/api/models/',data='{}',content_type='application/json').status_code,403)
    def test_stale_query(self):
        execute_command(self.s.id,'simula');execute_command(self.s.id,'configura dos muelles');r=execute_command(self.s.id,'consulta resultados');self.assertNotIn('result',r);self.assertIn('No hay',r['message'])
    def test_template(self):
        r=self.client.get('/');self.assertEqual(r.status_code,200);self.assertContains(r,'Hablar y ejecutar');self.assertIn('csrftoken',r.cookies)
    def test_history(self):
        execute_command(self.s.id,'simula');r=self.client.get('/api/history/');self.assertEqual(len(r.json()['runs']),1)

class SpeechTests(SimpleTestCase):
    def settings_for_voice(self):
        return patch('terminal.speech.config',return_value={'key':'test-secret-never-real','voice_id':'voice_test','model_id':'eleven_multilingual_v2'})
    def test_no_key_disclosed(self):
        from .speech import public_status
        with self.settings_for_voice():
            s=public_status();self.assertTrue(s['configured']);self.assertNotIn('test-secret',json.dumps(s));self.assertNotIn('key',s)
    def test_missing_config(self):
        from .speech import convert,SpeechError
        with patch('terminal.speech.config',return_value={'key':'','voice_id':'','model_id':'test'}),patch('urllib.request.urlopen')as mock:
            with self.assertRaises(SpeechError):convert('Hola')
            mock.assert_not_called()
    def test_audio_payload_and_spanish_decimal(self):
        from .speech import convert
        from io import BytesIO
        audio=BytesIO(b'ID3-controlled-test');audio.headers={'Content-Type':'audio/mpeg'}
        with self.settings_for_voice(),patch('urllib.request.urlopen',return_value=audio)as mock:
            self.assertEqual(convert('Espera 15.00 minutos.'),b'ID3-controlled-test');req=mock.call_args.args[0];p=json.loads(req.data);self.assertEqual(p['text'],'Espera 15,00 minutos.');self.assertEqual(p['model_id'],'eleven_multilingual_v2');self.assertTrue(req.full_url.startswith('https://api.elevenlabs.io/'));self.assertNotIn('test-secret',req.full_url)
    def test_bad_text(self):
        from .speech import convert
        for text in ['',None,'x'*2501]:
            with self.assertRaises(ValueError):convert(text)
    def test_http_error_is_safe(self):
        import urllib.error
        from .speech import convert,SpeechError
        err=urllib.error.HTTPError('https://api.elevenlabs.io',401,'private info',{},None)
        with self.settings_for_voice(),patch('urllib.request.urlopen',side_effect=err):
            with self.assertRaisesRegex(SpeechError,'Clave de ElevenLabs no válida'):convert('Hola')
    def test_network_error(self):
        import urllib.error
        from .speech import convert,SpeechError
        with self.settings_for_voice(),patch('urllib.request.urlopen',side_effect=urllib.error.URLError('test')):
            with self.assertRaisesRegex(SpeechError,'conectar'):convert('Hola')
    def test_endpoint_csrf(self):
        c=Client(enforce_csrf_checks=True);self.assertEqual(c.post('/api/speech/audio/',data='{"text":"Hola"}',content_type='application/json').status_code,403)
    def test_endpoint_returns_audio(self):
        with patch('terminal.speech.convert',return_value=b'ID3-test'):
            r=Client().post('/api/speech/audio/',json.dumps({'text':'Hola'}),content_type='application/json');self.assertEqual(r.status_code,200);self.assertEqual(r['Content-Type'],'audio/mpeg');self.assertEqual(r.content,b'ID3-test')
    def test_rejects_get_audio(self):self.assertEqual(Client().get('/api/speech/audio/').status_code,405)

class HostedSettingsTests(SimpleTestCase):
    def test_supabase_configuration_without_connecting(self):
        import subprocess,sys,os
        env={**os.environ,'DOCKFLOW_PRODUCTION':'1','DJANGO_SECRET_KEY':'test-settings-only-not-real-key','DATABASE_URL':'postgresql://user:placeholder@db.example.test:5432/postgres','RENDER_EXTERNAL_HOSTNAME':'dockflow-example.onrender.com'}
        code="from dockflow import settings as s; assert not s.DEBUG; assert s.DATABASES['default']['ENGINE']=='django.db.backends.postgresql'; assert s.DATABASES['default']['OPTIONS']['sslmode']=='require'; assert 'dockflow' in s.DATABASES['default']['OPTIONS']['options']; assert 'dockflow-example.onrender.com' in s.ALLOWED_HOSTS; assert s.CSRF_COOKIE_SECURE"
        r=subprocess.run([sys.executable,'-c',code],env=env,capture_output=True);self.assertEqual(r.returncode,0,r.stderr)
    def test_no_sqlite_fallback_on_render(self):
        import subprocess,sys,os
        env={**os.environ,'DOCKFLOW_PRODUCTION':'1','DJANGO_SECRET_KEY':'test-settings-only-not-real-key'};env.pop('DATABASE_URL',None)
        r=subprocess.run([sys.executable,'-c','import dockflow.settings'],env=env,capture_output=True);self.assertNotEqual(r.returncode,0);self.assertIn(b'Configura DATABASE_URL',r.stderr)
    def test_public_speech_requires_code(self):
        from django.test import override_settings
        with override_settings(HOSTED=True),patch.dict('os.environ',{'DOCKFLOW_SERVICE_TOKEN':'test-access-code'}),patch('terminal.speech.convert')as mocked:
            r=Client().post('/api/speech/audio/',json.dumps({'text':'Hola'}),content_type='application/json');self.assertEqual(r.status_code,403);mocked.assert_not_called()
    def test_public_speech_with_code(self):
        from django.test import override_settings
        with override_settings(HOSTED=True),patch.dict('os.environ',{'DOCKFLOW_SERVICE_TOKEN':'test-access-code'}),patch('terminal.speech.convert',return_value=b'ID3-test'):
            r=Client().post('/api/speech/audio/',json.dumps({'text':'Hola'}),content_type='application/json',HTTP_X_DOCKFLOW_SERVICE_TOKEN='test-access-code');self.assertEqual(r.status_code,200)
    def test_public_status_reports_access_requirement(self):
        from django.test import override_settings
        with override_settings(HOSTED=True):self.assertTrue(Client().get('/api/speech/status/').json()['access_required'])
