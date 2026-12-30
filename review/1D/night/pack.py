from pathlib import Path
import json,base64,hashlib,io,sys,subprocess
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
d=Path(__file__).parent
def data(buf):return 'data:image/webp;base64,'+base64.b64encode(buf).decode()
def image(file):
    with Image.open(file) as pic:
        pic.thumbnail((1280,850))
        b=io.BytesIO()
        pic.save(b,'WEBP',quality=84,method=3)
        return data(b.getvalue())
if 'encode' in sys.argv:
    with ThreadPoolExecutor(3) as pool:
        frames=list(pool.map(image,[d/'frames'/f'{i}.jpg' for i in range(517)]))
    assert len(set(frames))>500
    (d/'frames.json').write_text(json.dumps(frames))
    subprocess.run(['ffmpeg','-y','-v','error','-framerate','24','-i',str(d/'frames/%d.jpg'),'-c:v','libx264','-threads','4','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(d/'Path.mp4')],check=True)
else:
    page=(d/'template.html').read_text(encoding='utf-8-sig')
    assets={}
    assets["before"]=image(d.parent/"spatial/frames/86.jpg")
    page=page.replace('__POSES__',(d/'poses.json').read_text()).replace('__STILLS__',json.dumps(assets)).replace('__FRAMES__',(d/'frames.json').read_text())
    (d/'Studio.html').write_text(page,encoding='utf8')
    print(len(page))
