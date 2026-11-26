from django.core.management.base import BaseCommand
from terminal.models import Scenario
from terminal.engine import DEFAULT,validate,elements_for
class Command(BaseCommand):
    help='Crea tres modelos de demostración sin sobrescribir los existentes.'
    def handle(self,*args,**kwargs):
        for name,patch in [('Situación inicial',{}),('Alternativa 1 · Dos muelles',{'docks':2}),('Alternativa 2 · Descarga ágil',{'service':20})]:
            p=validate({**DEFAULT,**patch});_,created=Scenario.objects.get_or_create(name=name,defaults={'parameters':p,'elements':elements_for(p)})
            self.stdout.write(name+(' creado' if created else ' ya existe'))
