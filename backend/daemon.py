"""
后台启动版 — 在宿主机运行 python daemon.py
"""
import sys, os, subprocess, time, socket

print("[1/5] Python daemon start", flush=True)
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), ".")))

from config.settings import HOST, PORT
print(f"[2/5] Config: host={HOST}, port={PORT}", flush=True)

# Launch uvicorn in a child process so we can check port
proc = subprocess.Popen(
    [sys.executable, '-c',
     f"import sys; sys.path.insert(0, '.'); from main import app; import uvicorn; uvicorn.run(app, host='{HOST}', port={PORT})"],
    stdout=open(os.path.join(os.path.dirname(__file__), 'uvicorn.log'), 'w'),
    stderr=subprocess.STDOUT,
    creationflags=subprocess.CREATE_NO_WINDOW,
)
print(f"[3/5] uvicorn launched as PID {proc.pid}", flush=True)

# Wait for port
for i in range(20):
    try:
        s = socket.socket()
        s.connect(('127.0.0.1', PORT))
        s.close()
        print(f"[4/5] Port {PORT} OPEN after {i+1}s", flush=True)
        break
    except:
        time.sleep(1)
else:
    print(f"[FAIL] Port {PORT} never opened after 20s", flush=True)
    print("[LOG]", open(os.path.join(os.path.dirname(__file__), 'uvicorn.log')).read(), flush=True)

print("[5/5] Keep running (Ctrl+C to stop)", flush=True)
try:
    proc.wait()
except KeyboardInterrupt:
    proc.kill()
    print("\nStopped", flush=True)