import asyncio
import importlib.util
import json
from pathlib import Path
import pytest
from test_c_providers import request,wav_data
from app.providers.audio import candidate_manifest
spec=importlib.util.spec_from_file_location('speech_rehearsal',Path('evaluation/elevenlabs_rehearsal.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def test_generation_gate_and_exclusive_pending_output(tmp_path):
    source=tmp_path/'request.json';source.write_text(json.dumps(request().__dict__),encoding='utf-8')
    calls=[]
    class Fake:
        async def synthesize(self,r):
            calls.append(r)
            data=wav_data()
            return data,candidate_manifest(r,data,source='elevenlabs_candidate')
    async def run():
        for kwargs in ({},{'authorized':True,'max_characters':1}):
            with pytest.raises(ValueError): await m.generate(source,tmp_path/'clip',provider=Fake(),**kwargs)
        assert calls==[]
        result=await m.generate(source,tmp_path/'clip',authorized=True,provider=Fake())
        assert result['review_status']=='pending'
        with pytest.raises(FileExistsError): await m.generate(source,tmp_path/'clip',authorized=True,provider=Fake())
        assert len(calls)==1
        manifest=json.loads((tmp_path/'clip/pending.json').read_text(encoding='utf-8'))
        assert manifest['reviewer'] is None
    asyncio.run(run())
