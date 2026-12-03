# Compresses main_engine.py into a self-contained main.py bootstrap.
import base64, lzma, os

REPO = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(REPO, 'main_engine.py'), 'rb').read()
blob = base64.b64encode(lzma.compress(src, preset=9)).decode()
assert len(blob) < 3600, 'payload too big: %d' % len(blob)
body = (
    "import lzma,base64\n"
    "exec(lzma.decompress(base64.b64decode('%s')))\n" % blob
)
assert len(body) < 4096, 'main.py too big: %d' % len(body)
with open(os.path.join(REPO, 'main.py'), 'w') as f:
    f.write(body)
print('main.py bytes:', len(body))
