import sys, os, subprocess, time, socket
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), ".")))

LOG = os.path.join(os.path.dirname(__file__), 'diag2.log')
with open(LOG, 'w', encoding='utf-8') as f:
    f.write("step1: starting\n")

# Start uvicorn as a subprocess
backend_dir = os.path.dirname(__file__)
proc = subprocess.Popen(
    [sys.executable, os.path.join(backend_dir, 'main.py')],
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
    encoding='utf-8',
    creationflags=subprocess.CREATE_NO_WINDOW,
)
with open(LOG, 'a', encoding='utf-8') as f:
    f.write(f"step2: subprocess pid={proc.pid}\n")

port_ok = False
for i in range(30):
    try:
        s = socket.socket()
        s.settimeout(1)
        s.connect(('127.0.0.1', 8000))
        s.close()
        port_ok = True
        break
    except:
        time.sleep(1)

with open(LOG, 'a', encoding='utf-8') as f:
    f.write(f"step3: port open={port_ok}, proc_alive={proc.poll() is None}\n")

if proc.poll() is not None:
    out, _ = proc.communicate()
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(f"step4: proc exited code={proc.returncode}\n")
        f.write(f"stdout: {out[-2000:]}\n")

# Keep parent alive
with open(LOG, 'a', encoding='utf-8') as f:
    f.write("step5: keeping alive\n")

try:
    while True:
        time.sleep(1)
        if proc.poll() is not None:
            with open(LOG, 'a', encoding='utf-8') as f:
                f.write(f"proc died: {proc.returncode}\n")
            break
except KeyboardInterrupt:
    proc.kill()