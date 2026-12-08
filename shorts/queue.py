# TikTok 게시 순서: 글자카드(T) ↔ 애니메이션 편집(A) 번갈아. 같은 종류 연속 금지.
import json,sys,os
P='/home/claude/tt/posted.json'
d=json.load(open(P)) if os.path.exists(P) else []
if len(sys.argv)>2 and sys.argv[1]=='add':
    t=sys.argv[2][0]
    assert not d or d[-1]['t']!=t,'같은 종류 연속 금지'
    d.append({'t':t,'name':sys.argv[3]}); json.dump(d,open(P,'w'),ensure_ascii=False)
print('다음 종류:', 'A(애니메이션 편집)' if not d or d[-1]['t']=='T' else 'T(글자카드)')
