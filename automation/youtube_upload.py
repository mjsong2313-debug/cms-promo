#!/usr/bin/env python3
"""유튜브 쇼츠 API 업로드(화면 조작 0). 환경변수: YT_CLIENT_ID YT_CLIENT_SECRET YT_REFRESH_TOKEN
사용: youtube_upload.py <meta.jsonl> <영상폴더> [--limit 6]
 meta.jsonl 한 줄: {"file":"short22.mp4","t":"제목","d":"설명"}. 올린 파일은 <meta>.done 에 기록. 기본 비공개 아님=public, 아동용 아님.
 설치: pip install google-api-python-client google-auth"""
import sys,os,json
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
meta,vd=sys.argv[1],sys.argv[2]; lim=int(sys.argv[sys.argv.index('--limit')+1]) if '--limit' in sys.argv else 6
e=os.environ; cr=Credentials(None,refresh_token=e['YT_REFRESH_TOKEN'],token_uri='https://oauth2.googleapis.com/token',client_id=e['YT_CLIENT_ID'],client_secret=e['YT_CLIENT_SECRET'],scopes=['https://www.googleapis.com/auth/youtube.upload'])
yt=build('youtube','v3',credentials=cr); done=set(open(meta+'.done').read().split()) if os.path.exists(meta+'.done') else set(); n=0
for l in open(meta,encoding='utf8'):
    m=json.loads(l)
    if m['file'] in done: continue
    if n>=lim: break
    body={'snippet':{'title':m['t'][:100],'description':m['d'],'categoryId':'19'},'status':{'privacyStatus':'public','selfDeclaredMadeForKids':False,'containsSyntheticMedia':True}}
    r=yt.videos().insert(part='snippet,status',body=body,media_body=MediaFileUpload(f"{vd}/{m['file']}",mimetype='video/mp4',resumable=True)).execute()
    open(meta+'.done','a').write(m['file']+'\n'); print('업로드',m['file'],r['id']); n+=1
