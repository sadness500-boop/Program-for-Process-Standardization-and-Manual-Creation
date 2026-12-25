# Program for Process Standardization and Manual Creation — 한 파일 HTML 빌드 (라이브러리·자산 내장)
# 사용: python3 build.py [출력경로]   · Designed & Developed by Rat Rae Choi
import os, base64, json, sys, os
_ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]   # --force 같은 옵션은 출력 경로가 아님
R = os.path.dirname(os.path.abspath(__file__)) + '/'
VER = json.load(open(R + 'version.json'))['version']
def b64(p): return base64.b64encode(open(R + p, 'rb').read()).decode()
A = json.load(open(R + 'vendor/asset.json'))
assets = {k: A[k] for k in ('logo', 'cube', 'sanitec', 'headerTbc', 'sigBase', 'dancing', 'fig', 'figDim', 'poster')}
import glob
for f in sorted(glob.glob(R + 'media/cases/*.jpg')):
    assets['poster']['cases/' + os.path.basename(f)[:-4]] = 'data:image/jpeg;base64,' + b64(f.replace(R, ''))
for f in sorted(glob.glob(R + 'tools/ghs/ghs*.png')):
    assets[os.path.basename(f)[:-4]] = 'data:image/png;base64,' + b64(f.replace(R, ''))
assets['icon'] = 'data:image/png;base64,' + b64('icons/header-160.png')
assets['osi'] = 'data:image/png;base64,' + b64('icons/cover-420.png')
def scr(s): return s.replace('</script', '<\\/script')
def rd(p): return open(R + p, encoding='utf-8').read()
html = rd('src/index.html')
libs = ['vendor/jszip.js', 'vendor/docx.js', 'vendor/pptx.js', 'vendor/jspdf.js', 'vendor/h2c.js', 'vendor/exceljs.js']
html = html.replace('<!--LIBS-->', ''.join('<script>' + scr(rd(l)) + '</script>\n' for l in libs))
html = html.replace('<!--QR-->', '<script>' + scr(rd('vendor/qr.js')) + '</script>')
html = html.replace('/*ASSETS*/', 'const ASSET=' + json.dumps(assets) + ';')
for k, f in [('HF', 'src/hf.js'), ('SITES', 'src/sites.js'), ('DATA', 'src/data.js'), ('KB', 'src/kb.js'), ('UI', 'src/ui.js'), ('APP', 'src/app.js'), ('MANKB', 'src/man_kb.js'), ('MAN', 'src/man.js'),
             ('SUPABASE', 'vendor/supabase.js'), ('AUTH', 'vendor/auth.js'), ('APPACCESS', 'vendor/app_access.js')]:
    html = html.replace('/*' + k + '*/', scr(rd(f)))
for k, fs in [('SOP', ['src/sop_cln.js', 'src/sop_sec.js', 'src/sop_etc.js', 'src/sop_out.js', 'src/webshow.js', 'src/pkg_data.js', 'src/pkg.js', 'src/est_link.js', 'src/rfp.js', 'src/link_ui.js', 'src/link_out.js', 'src/emg_kb.js', 'src/emg_out.js'])]:
    assert html.count('/*' + k + '*/') == 1, k
    html = html.replace('/*' + k + '*/', scr('\n'.join(rd(f) for f in fs)))
html = html.replace('<script>/*WORKER*/</script>\n', '').replace('<!--AUTHCSS-->', rd('vendor/auth.css'))
html = html.replace("version: 'v1.0.0'", f"version: 'v{VER}'")
out = _ARGS[0] if len(_ARGS) > 0 else R + 'index.html'
# 안전장치(v1.5.1): index.html 에만 고친 내용이 있으면(예: 그룹 사업장 목록) 덮어써서 지우지 않도록 멈춤 — 먼저 src 로 옮긴 뒤 --force
if out == R + 'index.html' and os.path.exists(out) and '--force' not in sys.argv:
    cur = set(l.strip() for l in open(out, encoding='utf-8').read().split('\n') if len(l.strip()) > 20)
    new = set(l.strip() for l in html.split('\n'))
    lost = [l for l in cur if l not in new and 'version' not in l and 'app-version' not in l]
    if lost:
        print('⛔ index.html 에만 있는 줄', len(lost), '개 — 빌드하면 사라집니다. src 에 옮긴 뒤 다시 하거나 --force:'); [print('   ', l[:120]) for l in lost[:12]]; sys.exit(1)
open(out, 'w', encoding='utf-8').write(html)
print(out, len(html) // 1024, 'KB')
