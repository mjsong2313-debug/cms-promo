# 등록 후 가동 절차 (송안일보·명주일보)

## A. 신문사 등록·도메인 확정 후 (사람 10분)
1. `site_config.json` 에 값 입력: domain(예 https://example.kr), regno, regdate(YYYY.MM.DD), phone, email, youth_officer
   (서치어드바이저·서치콘솔에서 받은 소유확인 코드는 naver_verification / google_verification / bing_verification)
2. `python automation/register_apply.py` → 미리보기, 이상 없으면 `python automation/register_apply.py --apply`
   - 자리표시자 교체, 모든 주소(canonical·JSON-LD·사이트맵·RSS) 도메인 전환, robots.txt, 워크플로 SITE_PUBLISH_URL 갱신, 백업(../backup/register_시각), 점검까지 자동
3. 사이트 폴더를 도메인 루트에 배포(Pages 사용 시 폴더 안에 CNAME 파일 추가)
4. 네이버 서치어드바이저: 사이트 등록→소유확인→사이트맵(sitemap.xml, sitemap-news.xml)·RSS(rss.xml) 제출
5. 구글 서치콘솔: 등록→사이트맵 제출. (구글 뉴스는 신청 없이 자동 평가)

## B. AI 본문 작성 켜기 (키만 넣으면 가동)
- GitHub 저장소 Settings → Secrets → `ANTHROPIC_API_KEY` 등록 (선택 `REWRITE_MODEL`)
- 키가 없으면 지금처럼 보도자료 그대로(자체기사 0%로 집계), 있으면 매 게재 때 본문을 새로 쓰고 유사도 40% 이하만 게재
- 안전장치: 숫자·고유명사 창작 차단, 원문 유사도 검사, 실패 시 원문 유지
- 점검: `python automation/site_check.py` 가 주간 자체기사 비율(신문법 30%, 네이버 50% 목표) 표시

## C. 이미 적용된 기반
색인 허용, NewsArticle/Breadcrumb JSON-LD, 뉴스 사이트맵(보도자료 전재 제외), sitemap·RSS, IndexNow, robots(검색·AI 검색 봇 허용), 기본 OG 이미지.

## D. site_config.json 추가 항목 (2026-12-04)
issue_date(발행연월일), address(발행소·주소), staff(기자·편집국 목록: name/role/bio/email) — staff를 채우면 staff.html(기자·편집국 소개)이 생성되고 about 페이지에 링크가 붙습니다(구글 투명성: 기자 약력·실제 연락처).

## E. SNS 자동 게시 (키만 넣으면 가동)
`automation/social_post.py` 가 매 게재 뒤 새 기사 링크를 올린다(편집국 작성 기사만, 1회 신문당 2건). Secrets: TELEGRAM_BOT_TOKEN + TELEGRAM_CHAT_ID_SONGAN/MYEONGJU, THREADS_USER_ID/THREADS_TOKEN(신문별 접미사 가능), X_BEARER_USER_TOKEN + X_ENABLE=1(비용 발생 가능). 키 없는 채널은 건너뜀.
네이버 블로그·카페는 공식 API가 없고 자동 대량 발행이 스팸 취급되므로 자동화하지 않는다(초안만 제공).
