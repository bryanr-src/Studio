"""Make docs/index.html (the page the iPhone app opens) from page/studio.html (the page from Claude).

It packs the 3D code (three.js r128 and its GLTF loader) and the Plus Jakarta Sans font
inside the page, so the app can show everything offline once it has opened the page one time.
Run: python3 tools/build_app_page.py
"""
import base64, pathlib, re, sys

root = pathlib.Path(__file__).resolve().parent.parent
src = (root / "page" / "studio.html").read_text(encoding="utf-8")
lib = root / "tools" / "lib"

def inline_script(html, url, file):
    tag = f'<script src="{url}"></script>'
    if tag not in html:
        sys.exit(f"could not find the script tag for {url} in page/studio.html")
    code = (lib / file).read_text(encoding="utf-8").replace("</script", "<\\/script")
    return html.replace(tag, f"<script>/* {file}, packed in for offline use */\n{code}\n</script>")

html = inline_script(src, "https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js", "three.min.js")
html = inline_script(html, "https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/loaders/GLTFLoader.js", "GLTFLoader.js")

faces = []
for w in (400, 500, 600, 700, 800):
    data = base64.b64encode((root / "tools" / "fonts" / f"plus-jakarta-sans-latin-{w}-normal.woff2").read_bytes()).decode()
    faces.append(f"@font-face{{font-family:'Plus Jakarta Sans';font-style:normal;font-weight:{w};font-display:swap;src:url(data:font/woff2;base64,{data}) format('woff2')}}")
html, n = re.subn(r'<link[^>]*fonts\.googleapis\.com/css2[^>]*>', "<style>" + "".join(faces) + "</style>", html)
if n != 1:
    sys.exit("could not find the Google Fonts link in page/studio.html")
html = re.sub(r'<link rel="preconnect"[^>]*>', "", html)

out = root / "docs" / "index.html"
out.write_text(html, encoding="utf-8")
print(f"wrote {out.relative_to(root)}: {len(html.encode()) // 1024} KB")
