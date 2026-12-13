#!/usr/bin/env python3
"""한 번에 전체 대본 생성(음색 일관) + 첫 문장 끝 시각 출력. 사용: tts2.py 대본.txt 출력.mp3 [speed]"""
import os,re,sys,base64,json
for l in open('/home/claude/work/elevenlabs_onboard/.env'):
    m=re.match(r'ELEVENLABS_API_KEY=(.*)',l.strip())
    if m: os.environ['ELEVENLABS_API_KEY']=m.group(1)
from elevenlabs.client import ElevenLabs
from elevenlabs import VoiceSettings
VOICE='vzb1D7zjti0h5u8StSra'
txt=open(sys.argv[1]).read().strip(); sp=float(sys.argv[3]) if len(sys.argv)>3 else 1.12
c=ElevenLabs()
r=c.text_to_speech.convert_with_timestamps(voice_id=VOICE,text=txt,model_id='eleven_multilingual_v2',output_format='mp3_44100_128',
  voice_settings=VoiceSettings(stability=0.6,similarity_boost=0.8,style=0.0,use_speaker_boost=True,speed=sp))
open(sys.argv[2],'wb').write(base64.b64decode(r.audio_base_64))
a=r.alignment; ch=a.characters; st=a.character_start_times_seconds; en=a.character_end_times_seconds
first=txt.index('.')
print(json.dumps({'first_sentence_end':en[first],'next_start':st[first+2] if first+2<len(st) else None,'total_end':en[-1],'chars':len(txt)}))
