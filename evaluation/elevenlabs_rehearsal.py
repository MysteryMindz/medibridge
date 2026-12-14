"""Generate ONE pending English or Tamil clip, with explicit opt-in and no automatic retry."""
import argparse
import asyncio
import json
import os
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from app.providers.audio import AudioRequest, ElevenLabsSpeech
from app.providers.gemini import ProviderUnavailable

async def generate(request_path, output, *, authorized=False, max_characters=500, provider=None):
    if not authorized:
        raise ValueError('Explicit provider authorization required')
    request=AudioRequest(**json.loads(Path(request_path).read_text(encoding='utf-8')))
    request.validate()
    if not 1<=max_characters<=3000 or len(request.script)>max_characters:
        raise ValueError('Script exceeds authorized character bound')
    # Reserve a new directory before any billable operation. Never overwrite or auto-retry.
    output=Path(output)
    output.mkdir(exist_ok=False)
    (output/'request.json').write_text(json.dumps(request.__dict__,ensure_ascii=False,indent=2),encoding='utf-8')
    try:
        speech=provider or ElevenLabsSpeech(os.environ.get('ELEVENLABS_API_KEY',''))
        data,manifest=await asyncio.wait_for(speech.synthesize(request),timeout=25)
        (output/'candidate.wav').write_bytes(data)
        (output/'pending.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    except (ValueError,ProviderUnavailable,TimeoutError):
        (output/'failed.txt').write_text('No approval. Request may have consumed credits; do not retry automatically.',encoding='utf-8')
        raise
    return {'review_status':manifest['review_status'],'duration_seconds':manifest['duration_seconds'],'characters':len(request.script)}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('request',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--authorize-provider-request',action='store_true')
    parser.add_argument('--max-characters',type=int,default=500)
    args=parser.parse_args()
    try:
        print(json.dumps(asyncio.run(generate(args.request,args.output,authorized=args.authorize_provider_request,max_characters=args.max_characters))))
    except (ValueError,OSError,ProviderUnavailable,TimeoutError):
        print('Generation stopped. Check local configuration, scope and new output path. No clip was approved.')
        return 1
    return 0
if __name__=='__main__':
    raise SystemExit(main())
