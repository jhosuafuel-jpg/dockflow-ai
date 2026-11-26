"""Lanzador local: abre el navegador cuando Django responde."""
import os,sys,subprocess,threading,time,urllib.request,webbrowser
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
def open_browser():
    for _ in range(60):
        try:
            with urllib.request.urlopen('http://127.0.0.1:8000/',timeout=1) as response:
                if response.status==200:webbrowser.open('http://127.0.0.1:8000/');return
        except Exception:time.sleep(.5)
threading.Thread(target=open_browser,daemon=True).start()
print('DockFlow AI: http://127.0.0.1:8000/ — para detener, Ctrl+C')
try:subprocess.run([sys.executable,'manage.py','runserver','127.0.0.1:8000','--noreload'],check=True)
except KeyboardInterrupt:pass
