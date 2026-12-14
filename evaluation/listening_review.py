"""Build a private, self-contained listening worksheet for the fictional cue pack."""
import argparse
import base64
import hashlib
import html
import json
from pathlib import Path


def build(root):
    pack = Path(__file__).resolve().parents[1] / "assets/audio/recording-pack/cues.json"
    cues = json.loads(pack.read_text(encoding="utf-8"))["cues"]
    plan = json.loads((root / "fictional-approved-plan.json").read_text(encoding="utf-8"))
    version = plan["version_id"]
    item = plan["items"][0]
    if (item["item_id"], item["symbol"], item["quantity"], item["times"]) != ("item-circle", "circle", 1, ["08:00"]):
        raise ValueError("Fictional scope mismatch")
    parts = ['''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>MediBridge · Listening review</title>
<style>body{max-width:720px;margin:auto;padding:24px;font:17px/1.55 system-ui;color:#133d39;background:#f4f9f8}
article{background:white;border:1px solid #c6dcdb;border-radius:16px;padding:20px;margin:16px 0}
audio,textarea{width:100%}textarea{box-sizing:border-box}small{overflow-wrap:anywhere}button{padding:12px}</style>
<h1>Listening review</h1><b>All clips pending · Fictional exercise only</b>
<p>Circle package · one dot · morning clock at eight. Check language, meaning, pace and controls. Retry clips using plus and minus apply only to the counting exercise. Export notes before closing. This page cannot approve clips.</p>''',
             f'<small>Version {html.escape(version)} · {html.escape(item["start_date"])} through {html.escape(item["end_date"])}</small>']
    for language, label in [('en','English'),('ta','Tamil')]:
        parts.append(f'<h2>{label}</h2>')
        for cue in cues:
            name = language + '-' + cue['key']
            folder = root / name
            manifest = json.loads((folder/'pending.json').read_text(encoding='utf-8'))
            audio = (folder/'candidate.wav').read_bytes()
            digest = hashlib.sha256(audio).hexdigest()
            expected = dict(audio_sha256=digest, language=language, dimension=cue['dimension'],
                            version_id=version, item_id=item['item_id'], review_status='pending',
                            script=cue['english' if language=='en' else 'script'])
            if any(manifest.get(k) != v for k,v in expected.items()):
                raise ValueError('Check clip and scope: ' + name)
            parts.append(f'''<article><h3>{html.escape(name)}</h3>
<p lang="{language}">{html.escape(expected['script'])}</p>
<audio controls preload="none" src="data:audio/wav;base64,{base64.b64encode(audio).decode()}"></audio>
<small>{digest}</small><label>Corrections or observations<textarea rows="2"></textarea></label></article>''')
    parts.append('''<button>Export listening notes</button><script>
document.querySelector('button').onclick=()=>{
const clips=Array.from(document.querySelectorAll('article'),a=>({
clip:a.querySelector('h3').textContent,sha256:a.querySelector('small').textContent,
notes:a.querySelector('textarea').value}));
const link=document.createElement('a');
link.href=URL.createObjectURL(new Blob([JSON.stringify({scope:document.querySelector('small').textContent,clips},null,2)],{type:'application/json'}));
link.download='listening-notes.json';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),1000);
}</script>''')
    return ''.join(parts)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    root = parser.parse_args().directory
    page = build(root)
    with (root/'bilingual-review.html').open('x',encoding='utf-8') as output:
        output.write(page)
    print('Verified hashes and scope for',page.count('<audio '),'pending clips.')
