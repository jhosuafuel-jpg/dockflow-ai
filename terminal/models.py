from django.db import models
class Scenario(models.Model):
    name=models.CharField(max_length=100)
    parameters=models.JSONField(default=dict)
    elements=models.JSONField(default=list)
    updated=models.DateTimeField(auto_now=True)
class SimulationRun(models.Model):
    scenario=models.ForeignKey(Scenario,on_delete=models.CASCADE)
    parameters=models.JSONField()
    result=models.JSONField()
    created=models.DateTimeField(auto_now_add=True)
