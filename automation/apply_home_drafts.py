#!/usr/bin/env python3
"""듀엣 2245 홈 문안 시안 반영(여러 번 실행해도 같음). 사용: python3 automation/apply_home_drafts.py
메일·전화·금액이 정해지면 아래 CONTACT 문장을 바꿔 다시 실행한다."""
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
PAPERS = {'songan-demo': ('송안일보', '서울·경기·인천', 'index.html'), 'hangyeol-demo': ('명주일보', '전국', './')}
CONTACT = '제보·문의 메일 주소와 전화번호는 정식 운영 시작과 함께 이 자리에 안내합니다.'
SLOTS = [('상단 배너','970×90','320×100','모든 페이지 메뉴 바로 아래'),('메인 중간 배너','728×90','있음','메인 화면 두 번째 섹션 아래'),
         ('사이드 상단','300×250','—','오른쪽 칸 맨 위'),('사이드 하단','300×250','—','오른쪽 칸 맨 아래'),('사이드 세로 배너','300×600','숨김','오른쪽 칸, 스크롤 따라옴'),
         ('기사 본문 중간','336×280','—','기사 두 번째 문단 뒤'),('기사 하단 배너','728×90','있음','기사 끝, 관련 기사 위'),('목록 중간 배너','728×90','있음','섹션 목록 여섯 번째 기사 뒤')]

def body(s, inner, title=None):
    s, n = re.subn(r'(<article class="article page"><h1>)[^<]*(</h1><div class="body">).*?(</div></article>)',
                   lambda m: m[1] + (title or re.search(r'<h1>([^<]*)', m[0])[1]) + m[2] + inner + m[3], s, count=1, flags=re.S)
    assert n == 1
    return s

for d, (name, area, home) in PAPERS.items():
    r = ROOT / d
    f = r / 'contact.html'; s = f.read_text(encoding='utf-8')
    f.write_text(body(s, f'<p>{name}은 독자 제보를 귀하게 다룹니다. 직접 보고 겪은 일, 고쳐야 할 제도, 이웃의 이야기를 보내 주세요.</p><p class="notice">{CONTACT}</p>'
        '<h2>보내실 때 적어 주세요</h2><ul><li>언제, 어디서, 무슨 일이 있었는지</li><li>확인할 수 있는 자료(사진·문서·녹음)</li><li>회신받을 연락처</li></ul>'
        '<p>모든 제보가 기사가 되지는 않으며, 기자가 사실을 확인한 뒤 보도 여부를 정합니다. 기사 오류 신고와 정정·반론 요청은 <a href="corrections.html">정정·반론 보도</a> 창구로 보내 주세요.</p>'), encoding='utf-8')
    f = r / 'corrections.html'; s = f.read_text(encoding='utf-8')
    s = s.replace('<ul><li>이메일: 편집국 이메일</li><li>전화: 02-0000</li></ul>', '<p>이메일·전화는 정식 운영 시작과 함께 안내합니다.</p>')
    if '3일 안에' not in s:
        s = s.replace('<h2>처리 방식</h2><p>', '<p>법에 따른 정정·반론보도 청구는 보도가 있음을 안 날부터 3개월, 보도가 나온 날부터 6개월 안에 할 수 있습니다. 이 기간이 지나도 오류 신고는 언제든 받습니다.</p><h2>처리 방식</h2><p>요청을 받은 날부터 3일 안에 받아들일지 여부를 알려 드리고, 받아들이면 원칙적으로 7일 안에 정정·반론 보도를 싣습니다. ')
    s = s.replace('고친 내용과 시각을 기사 아래에 표시합니다.', '고친 기사 아래에 [정정]·[수정]·[추후보도] 구분과 날짜, 고친 내용을 함께 적습니다.')
    f.write_text(s, encoding='utf-8')
    f = r / 'ads-inquiry.html'
    s = (f if f.exists() else r / 'contact.html').read_text(encoding='utf-8')
    s = s.replace('contact.html"/>', 'ads-inquiry.html"/>') if not f.exists() else s
    if not f.exists():
        s = re.sub(r'(<link rel="canonical" href="[^"]*?)contact(\.html)?(?=\")', r'\1ads-inquiry\2', s)
        s = re.sub(r'(property="og:url" content="[^"]*?)contact(\.html)?(?=\")', r'\1ads-inquiry\2', s)
        s = s.replace('<title>기사제보·문의', '<title>광고·제휴문의').replace('› 기사제보·문의</nav>', '› 광고·제휴문의</nav>')
    rows = ''.join('<tr>' + ''.join(f'<td{"" if i in (0,3) else " style=white-space:nowrap"}>{c}</td>' for i,c in enumerate(x)) + '</tr>' for x in SLOTS)
    s = body(s, f'<p>{name}은 {area} 독자에게 소식을 전하는 인터넷신문입니다. 광고는 기사와 구분되게 ‘광고’ 표시를 달아 싣고, 기사 내용에 영향을 주지 않습니다.</p>'
        f'<h2>광고 자리</h2><div style="overflow-x:auto"><table style="font-size:13px"><thead><tr><th>자리</th><th>크기(PC)</th><th>휴대폰</th><th>위치</th></tr></thead><tbody>{rows}</tbody></table></div>'
        '<p>단가와 문의 연락처는 정식 운영 시작과 함께 안내합니다. 문의하실 때는 광고 기간, 원하는 자리, 연결할 홈페이지 주소를 알려 주세요.</p>'
        '<h2>받지 않는 광고</h2><p>사실과 다른 내용, 불법 상품·서비스, 기사처럼 보이게 만든 광고는 싣지 않습니다.</p>', '광고·제휴문의')
    f.write_text(s, encoding='utf-8')
    # 하단 '광고·제휴문의' 링크를 광고 페이지로
    for p in r.rglob('*.html'):
        t = p.read_text(encoding='utf-8'); n = re.sub(r'href="([^"]*?)contact\.html">광고·제휴문의', r'href="\1ads-inquiry.html">광고·제휴문의', t)
        if n != t: p.write_text(n, encoding='utf-8')
    sm = r / 'sitemap.xml'; t = sm.read_text(encoding='utf-8')
    if 'ads-inquiry.html' not in t:
        m = re.search(r'<loc>([^<]*)contact\.html</loc>', t)
        if m: sm.write_text(t.replace('</urlset>', f'<url><loc>{m[1]}ads-inquiry.html</loc></url>\n</urlset>'), encoding='utf-8')

# 송안 홈: 번호 목록 제목
f = ROOT / 'songan-demo/index.html'; s = f.read_text(encoding='utf-8')
if 'class="herocol"' not in s:
    s, n = re.subn(r'(<ol class="herolist">.*?</ol>)', r'<div class="herocol"><h2 class="herohead">주요 뉴스</h2>\1</div>', s, count=1, flags=re.S); assert n == 1
    f.write_text(s, encoding='utf-8')
css = ROOT / 'songan-demo/static/skin-songan.css'; s = css.read_text(encoding='utf-8')
if '/* drafts2245 */' not in s:
    css.write_text(s + '''
/* drafts2245 */
.herocol{display:flex;flex-direction:column;min-width:0}.herohead{margin:0 0 8px;font-size:17px}.herocol .herolist{flex:1}
.herolist .n{width:auto;height:auto;border-radius:0;background:none!important;color:var(--fg)!important;font-size:16px;font-weight:900;min-width:14px}
.gnb{position:relative}.gnb.swipe::after{content:"옆으로 밀기 ›";position:absolute;right:0;top:0;bottom:0;display:flex;align-items:center;padding:0 8px 0 34px;font-size:11px;color:var(--mute);background:linear-gradient(90deg,transparent,var(--bg,#fff) 40%);pointer-events:none}
.rgpick{display:flex;gap:8px;margin:12px 0;flex-wrap:wrap}.rgpick button{font:inherit;padding:8px 14px;border:1px solid var(--line);border-radius:999px;background:var(--card);color:var(--fg);cursor:pointer}.rgpick button[aria-pressed=true]{font-weight:800;border-color:var(--accent);color:var(--accent)}
.rindex.pick{display:block}.rindex.pick .rareas{display:flex;flex-wrap:wrap;gap:8px}.rindex.pick .rareas a{border:1px solid var(--line);border-radius:6px;padding:9px 12px;margin:0}.rindex.pick .rareas a.zero{opacity:.45}
''', encoding='utf-8')
js = ROOT / 'songan-demo/static/app.js'; s = js.read_text(encoding='utf-8')
if '/* drafts2245:' not in s:
    js.write_text(s + '''
/* drafts2245: 메뉴 밀기 안내, 지역 목록으로 고르기 */
(function(){var g=document.querySelector('.gnb'),w=g&&g.querySelector('.wrap');if(!w)return;
if(w.scrollWidth>w.clientWidth+4){g.classList.add('swipe');w.setAttribute('aria-label','분야 메뉴, 옆으로 밀어 더 보기');w.addEventListener('scroll',function f(){if(w.scrollLeft>8){g.classList.remove('swipe');w.removeEventListener('scroll',f)}},{passive:true})}})();
(function(){var idx=document.querySelector('.rindex'),map=idx&&idx.parentNode.querySelector('.sa-map');if(!map)return;
var boxes=[].slice.call(idx.querySelectorAll('.rbox'));
boxes.forEach(function(b){var p=b.querySelector('.rareas');if(!p)return;[].slice.call(p.children).sort(function(x,y){return x.textContent.localeCompare(y.textContent,'ko')}).forEach(function(a){if(!a.querySelector('b'))a.classList.add('zero');p.appendChild(a)})});
function btn(t,fn){var b=document.createElement('button');b.type='button';b.textContent=t;b.onclick=fn;return b}
var mode=document.createElement('div'),tabs=document.createElement('div');mode.className=tabs.className='rgpick';
function press(row,i){[].forEach.call(row.children,function(c,j){c.setAttribute('aria-pressed',i===j)})}
var city=0;function show(list){press(mode,list?1:0);map.hidden=list;tabs.hidden=!list;idx.classList.toggle('pick',list);boxes.forEach(function(b,i){b.hidden=list&&i!==city})}
mode.appendChild(btn('지도로 보기',function(){show(false)}));mode.appendChild(btn('목록으로 고르기',function(){show(true)}));
boxes.forEach(function(b,i){tabs.appendChild(btn(b.querySelector('h2').textContent,function(){city=i;press(tabs,i);show(true)}))});
map.parentNode.insertBefore(mode,map);map.parentNode.insertBefore(tabs,map);press(tabs,0);show(window.matchMedia('(max-width:700px)').matches)})();
''', encoding='utf-8')
print('ok')
