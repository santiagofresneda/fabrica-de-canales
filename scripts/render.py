import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.getcwd())
import subprocess
from escenas import render_frame, TOTAL
from motor import FPS, W, H
part, nparts = int(sys.argv[1]), int(sys.argv[2])
N = int(TOTAL * FPS)
a, b = N * part // nparts, N * (part + 1) // nparts
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                      "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                      "-crf", "20", "-pix_fmt", "yuv420p", f"parte{part}.mp4"], stdin=subprocess.PIPE)
for i in range(a, b):
    p.stdin.write(render_frame(i / FPS).tobytes())
p.stdin.close(); p.wait(); print("listo", part, b - a)
