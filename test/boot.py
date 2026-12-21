import json, socket, subprocess, sys, time, os
iso, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
subprocess.run("qemu-img create -f qcow2 /tmp/d.qcow2 30G", shell=True, check=True)
q = subprocess.Popen(["qemu-system-x86_64", "-enable-kvm", "-cpu", "host", "-smp", "4", "-m", "4096", "-cdrom", iso, "-boot", "d",
    "-drive", "file=/tmp/d.qcow2,if=virtio", "-vga", "virtio", "-usb", "-device", "usb-tablet", "-display", "none", "-qmp", "unix:/tmp/qmp,server,nowait"])
time.sleep(3)
s = socket.socket(socket.AF_UNIX); s.connect("/tmp/qmp"); f = s.makefile("rw")
def cmd(c, **a):
    f.write(json.dumps({"execute": c, "arguments": a}) + "\n"); f.flush()
    while True:
        r = json.loads(f.readline())
        if "return" in r or "error" in r: return r
f.readline(); cmd("qmp_capabilities")
def key(k): cmd("human-monitor-command", **{"command-line": "sendkey " + k})
size = [1280, 800]
def shot(name):
    cmd("screendump", filename="/tmp/s.ppm"); time.sleep(1)
    from PIL import Image
    im = Image.open("/tmp/s.ppm"); size[:] = im.size; im.save(f"{out}/{name}.png")
def move(x, y):
    cmd("input-send-event", events=[{"type": "abs", "data": {"axis": a, "value": v * 32767 // m}} for a, v, m in (("x", x, size[0]), ("y", y, size[1]))])
def click(x, y):
    move(x, y); time.sleep(.5)
    for d in (True, False):
        cmd("input-send-event", events=[{"type": "btn", "data": {"down": d, "button": "left"}}]); time.sleep(.1)
time.sleep(45); shot("01-45s"); time.sleep(30); shot("02-movie"); time.sleep(130); shot("03-after-movie")
# close setup, then look at the desktop
key("alt-f4"); time.sleep(8); key("ret"); time.sleep(6); shot("04-desktop")
w, h = size
# the dock is centred at the bottom; click its first button and catch the ripple
move(w // 2 - 288, h - 60); time.sleep(2); click(w // 2 - 288, h - 60); time.sleep(.3); shot("05-ripple"); time.sleep(10); shot("06-files")
key("alt-f4"); time.sleep(4); click(w // 2 - 192, h - 60); time.sleep(25); shot("07-web"); key("alt-f4"); time.sleep(4)
click(w // 2 + 288, h - 60); time.sleep(10); shot("08-dark")
key("alt-f2"); time.sleep(4)
for c in "systemsettings": key(c); time.sleep(.1)
time.sleep(3); key("ret"); time.sleep(20); shot("09-settings")
q.kill()
