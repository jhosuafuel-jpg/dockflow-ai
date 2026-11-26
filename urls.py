from django.urls import path
from terminal import views
urlpatterns=[path('health/',views.health),path('api/speech/status/',views.speech_status),path('api/speech/audio/',views.speech_audio),path('',views.index),path('api/models/',views.models),path('api/models/<int:pk>/',views.model),path('api/models/<int:pk>/<str:verb>/',views.action),path('api/history/',views.history)]
