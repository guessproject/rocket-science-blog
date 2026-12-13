"""Slim the Keplerian elements studio page: move narration audio out of the HTML as MP3 files,
keep one copy (the three variants share identical clips), follow the site's theme."""
import base64, json, os, subprocess, sys
src, outdir = sys.argv[1], sys.argv[2]
os.makedirs(os.path.join(outdir, 'audio'), exist_ok=True)
lines = open(src, encoding='utf-8').read().split('\n')
idx = next(i for i, l in enumerate(lines) if l.startswith('const STUDIO_CONFIG = '))
cfg = json.loads(lines[idx][len('const STUDIO_CONFIG = '):].rstrip().rstrip(';'))
variants = cfg['voice']['variants']
first = next(iter(variants))
assert all(json.dumps(v) == json.dumps(variants[first]) for v in variants.values()), 'variants differ'
clips = []
for n, clip in enumerate(variants[first], 1):
    wav = os.path.join(outdir, 'audio', f'step-{n}.wav'); mp3 = wav[:-4] + '.mp3'
    open(wav, 'wb').write(base64.b64decode(clip['audio']))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-ac', '1', '-b:a', '64k', mp3], check=True)
    os.remove(wav)
    clips.append({'duration': clip['duration'], 'type': 'audio/mpeg', 'audio': f'audio/step-{n}.mp3', 'text': clip['text']})
cfg['voice']['variants'] = {first: clips}
lines[idx] = 'const STUDIO_CONFIG = ' + json.dumps(cfg, ensure_ascii=False, separators=(',', ':')) + ';'
html = '\n'.join(lines)
old = 'const src = String(clip.audio).startsWith("data:")'
assert html.count(old) == 1
html = html.replace(old, 'const src = (String(clip.audio).startsWith("data:") || /\\.(mp3|ogg|m4a|wav)$/.test(String(clip.audio)))')
old = 'theme: CONFIG.themeDefault === "dark" ? "dark" : "light",'
assert html.count(old) == 1
html = html.replace(old, 'theme: (() => { try { const t = localStorage.getItem("theme"); if (t === "dark" || t === "light") return t; } catch {} return CONFIG.themeDefault === "dark" ? "dark" : "light"; })(),')
open(os.path.join(outdir, 'index.html'), 'w', encoding='utf-8').write(html)
print('ok', len(html))
