from django.core.management.base import BaseCommand
from django.db import connection
class Command(BaseCommand):
    help='Prepara el esquema aislado de DockFlow en PostgreSQL.'
    def handle(self,*args,**kwargs):
        if connection.vendor=='postgresql':
            with connection.cursor()as cursor:cursor.execute('CREATE SCHEMA IF NOT EXISTS dockflow')
            self.stdout.write('Esquema dockflow listo. No se modificaron los esquemas de otras aplicaciones.')
        else:self.stdout.write('SQLite local listo.')
