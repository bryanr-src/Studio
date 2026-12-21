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

# ---- Your other projects, as pages inside the app: page/projects/NAME.html -> docs/p/NAME.html ----
# Each gets a "← Studio" button to come back, and three.js packed in where it uses it, so it works offline too.
# Each project keeps its own saved data on the phone (they all use different storage names).
HOME = """<a id="studio-home" href="../" aria-label="Back to your studio">← Studio</a>
<style>#studio-home{position:fixed;left:max(12px,env(safe-area-inset-left));bottom:calc(14px + env(safe-area-inset-bottom));z-index:2147483647;
display:flex;align-items:center;height:40px;padding:0 14px;border-radius:999px;background:rgba(18,20,26,.82);color:#fff;
font:700 14px/1 -apple-system,system-ui,sans-serif;text-decoration:none;box-shadow:0 4px 14px rgba(0,0,0,.3);
-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);border:1px solid rgba(255,255,255,.18)}</style>
"""
VIEWPORT = '<meta name="viewport" content="width=device-width,initial-scale=1">'
three_tag = '<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>'
(root / "docs" / "p").mkdir(exist_ok=True)
for src_file in sorted((root / "page" / "projects").glob("*.html")):
    page = src_file.read_text(encoding="utf-8")
    if three_tag in page:
        page = inline_script(page, "https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js", "three.min.js")
    if 'name="viewport"' not in page:
        page = page.replace("<head>", "<head>\n" + VIEWPORT, 1)
    if page.count("</body>") != 1:
        sys.exit(f"{src_file.name}: expected one </body>")
    page = page.replace("</body>", HOME + "</body>")
    dst = root / "docs" / "p" / src_file.name
    dst.write_text(page, encoding="utf-8")
    print(f"wrote {dst.relative_to(root)}: {len(page.encode()) // 1024} KB")
