# 매일 TikTok 게시 (글자카드 ↔ 애니메이션 번갈아)
규칙: 같은 종류 연속 금지. 편마다 다른 음악. 영상 속 사실은 공식 확인된 것만. AI 부분은 화면 표시 + TikTok AI 라벨 켬.
## 준비 (새 세션마다)
mkdir -p /home/claude/tt /home/claude/music /home/claude/shp; cd <이 저장소>/shorts
cp anim.py queue.py posted.json /home/claude/tt/; cp music/* /home/claude/music/; cp lib.py build_all.py /home/claude/shp/
photos/ 는 /mnt/user-data/uploads/Downloads/ 로 복사 (build_all.py 가 그 경로를 읽음)
## 1회 실행 = 2편 (queue.py 가 알려주는 종류부터)
1. `python3 /home/claude/tt/queue.py` → 다음 종류.
2. T(글자카드): 아직 TikTok에 없는 편만. 먼저 shorts/ready/ 의 새 소속사 편(일일 미션이 만든 것)을 쓰고, 없으면 taxi(shp_taxi), hybe. (JYP 편은 12/8 게시 완료) TikTok 내 콘텐츠 목록으로 중복 확인. 없으면 이번엔 건너뛰고 대표님께 새 글자카드 소재 필요하다고 보고.
3. A(애니메이션 편집): 유튜브 쇼츠 중 사실 확인된 편(6 N버스,7 즉시환급,8 궁궐,9 호텔세금)부터, 안 올린 편 순서. PC 바탕화면\영어쇼츠_유튜브\업로드용_압축\shortNN.mp4 를 device_stage_files 로 가져와 anim.py build() 로 11~12초 컷(훅 문구 + 정보카드 4장 1.4초 + 마지막 커플 + FOLLOW). 컷 구간은 contact sheet(`ffmpeg ... tile`)로 보고 고름. 원본 음성 제거, 영상은 무음으로 만든다(음악은 4단계에서 TikTok 앱 음원).
4. TikTok 게시: Chrome 새 탭 → tiktokstudio/upload → find 로 file-input → file_upload(/home/claude 아래 복사본, 3.8MB 이하) → 설명 JS execCommand → 편집 → 사운드(소속사 편은 가수 이름 검색, 그 밖은 '제한 없음' 탭)에서 지난 편과 다른 곡 '+' → 저장 → `.Switch__root` 2번(AI 생성 콘텐츠) 클릭 → '게시' 버튼 JS 클릭 → /tiktokstudio/content 로 이동되면 성공. 화면 캡처가 멈추면 새 탭. 로그인 화면이면 중단하고 보고.
5. 음악은 TikTok 앱 음원만 쓴다. pick_music·music/ 폴더(Kevin MacLeod 등)는 쓰지 않고, 설명란에 음악 출처 문구도 넣지 않는다. 곡을 못 넣으면 게시하지 말고 보고.
6. `python3 queue.py add A|T 이름` 로 기록 → posted.json 을 저장소 shorts/ 에 복사해 commit·push.
7. 보고 3줄 이내.

## 사진 원칙 (대표님 12/8: 사진을 최대한 쓴다)
- 쓰는 곳: Wikimedia Commons, 영어·한국어 위키백과 문서의 자유 라이선스 파일(en.wikipedia 로컬 파일도 CC 확인 후 사용: API prop=imageinfo extmetadata LicenseShortName), 공공누리(KOGL) 1유형 공공기관 사진, Google 이미지 '사용권 → 크리에이티브 커먼즈' 필터.
- 찾기 어려우면 다른 AI(Gemini·ChatGPT·Meta AI, 대표님 계정 사용 허가)에 '재사용 가능 라이선스 사진 출처 찾기'를 시킨다. 단 결과는 직접 라이선스 페이지에서 확인.
- 쓰지 않는 곳: 뉴스·블로그·나무위키·구글 일반 이미지(저작권 경고 → 채널 삭제 위험). 사용 허락 메일을 받은 사진은 가능.
- 사옥 사진은 최대한 실사진. 없으면 AI 일러스트('AI-GENERATED' 표시). 사진 출처는 화면 하단·설명란에 표기.
- 예: JYP 사옥 = en.wikipedia File:JYP Entertainment building in the Gangdong District.jpg (CC BY-SA 4.0, 작성자 Explicit).

## 게시 완료 기록
- HYBE: YouTube jf0R9ZtTqfE, TikTok 게시됨
- JYP: YouTube AnwfrU3qNzU(고정 댓글 완료, 12/8), TikTok 사진판 게시됨(일러스트판 삭제)
- 다음: YG (BLACKPINK·로제·제니·리사) → SM → 기타
- YG: YouTube 02AJhQ0xjrE (12/8), music 04_t3; ready/yg_tt.mp4 = TikTok용(글자카드 차례). 다음 SM(출구 공식확인 후, 로비·굿즈숍 입장 가능 훅)

## 음악 규칙 변경 (12/8, 대표 지시) — 직접 만든 배경음(Kevin MacLeod 등) 사용 금지
- 영상은 무음으로 만든다(ffmpeg -an). 음악은 플랫폼 내장 음원: TikTok Studio 업로드 → 편집 → 사운드 → '제한 없음' 탭(상업 이용 가능)에서 고르고 '+' → 저장 → 게시. YouTube는 Studio 편집기 오디오 라이브러리.
- 편마다 다른 곡. 설명란에 외부 음악 출처 문구는 더 이상 넣지 않는다.
- ready/yg_tt.mp4 는 이미 무음본. TikTok 사용 곡: JYP=Future(Official Sound Studio). YG는 다른 곡(예: Sunrise)으로.
- 12/8 재업로드(음악 규칙 변경): YouTube YG=m5Q-b9hWtio(Sugar Zone), JYP=BSBJ1rTQL90(Sunny Travel), 모두 YouTube 오디오 보관함 곡(출처 표기 불필요). 옛 02AJhQ0xjrE·AnwfrU3qNzU 삭제. TikTok JYP=Future(제한 없음 탭)로 재게시, 옛 편 삭제. YouTube 음악 넣기: Studio /video/<id>/editor → 시작하기 → 오디오 → 곡 '추가' → 저장 → 변경사항 확인(체크 후). 업로드는 비공개로 올린 뒤 편집 끝나고 공개.
- TikTok 음원 (12/8 확인): 편집 → 사운드 검색창에서 소속사 가수 이름으로 검색하면 실제 곡이 나옴(예: BLACKPINK). 그 곡을 '+'로 넣는다. 'Future'(제한 없음 탭)는 대체용.
- 12/8 저녁 게시: an06 야간버스(A, Digital Horizon; 요금·반딧불버스 카드는 공식 확인이 아니라 제외), YG 초안(T) 게시 완료. 다음은 애니메이션(7 또는 9).
- 확정 규칙(12/8 대표): TikTok 영상은 TikTok 곡, YouTube 영상은 YouTube 오디오 보관함 곡. 같은 영상을 두 플랫폼에 올릴 때도 각자 플랫폼 안에서 곡을 넣는다. 제작 스크립트는 항상 무음(-an)으로 출력.

## 썸네일 규칙 (12/8)
- 글자카드 Shorts는 첫 프레임이 베이지라 채널 그리드가 흐릿하게 보임 → 커스텀 썸네일 필수.
- `shorts/thumbs/make_thumbs.py`: 영상별 한복커플 장면(2초 프레임)+큰 제목(흰/노랑) 1080x1920 JPG 생성. M 딕셔너리에 `유튜브ID:(클립번호,제목1,제목2)` 추가.
- 업로드: Studio edit 페이지 → find "hidden thumbnail file-input" → file_upload(origin https://studio.youtube.com) → `ytcp-button#save` 클릭. 42편 적용 완료.
- 신규 Shorts 업로드 시 썸네일 단계 포함할 것.
- 12/8 밤 추가 게시: an07 세금환급(A, 법령 확인), taxi(T). 글자카드 재고 없음 → 새 소재 필요(SM 등). 9편은 영상 출처가 뉴스라 공식 확인 전 보류.

## 12/9 SM 편
- YouTube pHyYZ0maH88 (공개·고정 댓글, 음악 Spring In My Step). ready/sm_tt.mp4 = TikTok 다음 글자카드(무음 → TikTok에서 aespa/NCT 곡 추가). AI 장면 없음.
- TikTok 설명: How to visit SM (aespa & NCT): Suin-Bundang Line, Seoul Forest Station, Exit 5 (Visit Seoul). KWANGYA@SEOUL B1, free, 10:30-20:00. Photos: LERK, CartoonChess (CC BY-SA 4.0), Striker9498 (CC0). #kpop #aespa #nct #seoul
- 사진 확보: Commons Special:FilePath 열고 Chrome screenshot save_to_disk → 크롭 (PC 폴더 불필요).

## 12/9 번외: 부산 영도 해녀촌 편
- `shorts/agency/build_busan.py` → `shorts/ready/busan_tt.mp4` (14.9초, 무음). 사진 `shorts/photos/bn_1~3.jpg`: Choi2451(CC0, 흰여울마을 2점), Cheolsoo87(CC BY-SA 4.0, 태종대 바다). Commons에 해녀촌 사진은 없어 글자카드로 처리.
- 확인한 사실: 영도해녀촌=영도해녀문화전시관 1층(수산시장·길거리음식), 부산시티투어 그린라인 정류장(영도해녀촌→태종대), 전시관→태종대 차로 8분, 주소 동삼동 65-5. 영업시간·요금은 미확인이라 영상에서 뺐음(그린라인 수~일 운행만 표기).
- 게시 전 확인: 태종대 가을철 입산통제(11/1~12/15, 날씨 따라) 안내 있음 → 12/15 이전 게시면 접근 문구 확인. TikTok/YouTube 곡은 각 플랫폼에서 넣을 것.
- 12/9 게시: YouTube LagCr8V7-Dw (공개, 음악 Summer Smile = 오디오 보관함), TikTok(제한 없음 탭 Quick Slice, 게시 완료). 다음 편은 위 곡들과 다른 곡 사용.

## 12/9 저녁 게시
- A: an09 호텔 세금(뉴스 근거 카드 제외, 12초, TikTok 곡 Keys to the City, AI 라벨 ON). T: sm_tt(곡 Supernova/aespa). 설명란에 '@'·해시태그 쓰면 편집기가 문구를 중복시킴 → '@' 빼고 해시태그 생략. AI 스위치는 설정 '펼치기' 안. 오류 화면 시 새 탭.

## 12/10 HiKR Ground 편 (YouTube)
- `shorts/agency/build_hikr.py` → `shorts/ready/hikr_tt.mp4` (9.1초, 무음). 사진 `shorts/photos/hikr_1,3,4(4r=회전본).jpg` (Zero guk, CC BY-SA 2.0 KR — 영상·설명에 표기). 2번 사진은 Commons 429(요청 제한)로 못 받음. upload.wikimedia.org 허용 후 curl 가능, 연속 요청 시 429 → 간격 두고 재시도.
- YouTube guFewEE_sVg (공개, 음악 Statement=오디오 보관함, 고정 댓글 완료). 업로드 때 설명이 비어 저장됨 → 편집 페이지에서 채움(업로드 창 설명 입력 후 확인할 것).
- 확인한 사실: 무료, 40 Cheonggyecheon-ro, 종각역 1호선 5번 출구 도보 약 2분, 1·5층 매일 10~20시 / 2~4층 화~일 10~20시(VisitKorea). 게시 전 공식 사이트 재확인 안내를 설명에 넣음.
- TikTok: 글자카드(T)라 번갈아 규칙상 다음은 A(애니메이션) 올린 뒤 게시. 곡은 TikTok 안에서 추가(무음 출력).

## 12/10 IVE(스타쉽) 편 — 소속사 시리즈 #5
- `shorts/agency/build_ive.py` → `shorts/ready/ive_tt.mp4`(11.3초, 무음, TikTok 글자카드 대기: hikr_tt 다음). TikTok 곡은 검색창에서 IVE.
- YouTube VlYffLWDnHY (공개, 음악 Jazz In Paris, 고정 댓글, 썸네일). 사실: 4-5 Samseong-ro 146-gil, 청담역 7호선(visitgangnam.net, 강남구청). 출구 번호는 공식 미확인이라 안 씀.
- 소속사 편은 번호(#n) + 재생목록 "How to Get to K-pop Agencies in Seoul"(HYBE·JYP·YG·SM·IVE 담음)에 추가할 것. 다음 #6.
- Commons 429 시: 30~60초 간격, User-Agent는 일반 이름(SeoulByLocalsBot/1.0)만(이메일 넣지 않음).

## 12/10 저녁 게시
- A: an33 설날 2027(short33, 곡 Mere Wax, AI 라벨 ON; 월력요항 확인, '대중교통·궁 미발표' 카드는 제외). T: hikr_tt(곡 Tailgate Riff).
- 다음: A → ive_tt(T). 애니메이션 6~9·33 게시 완료. short02는 1330 운영시간 표기(07~24시)가 틀릴 수 있어 쓰지 않음(영어 24시간, 프로젝트 문서 K-ETA_1330 12/2).

## 12/10 밤 추가
- TikTok: A an34 인천 당일치기(곡 Sunrise, AI 라벨 ON), T ive_tt(곡 I AM/IVE, 검색어 "I AM IVE"가 결과 나옴, 라벨 OFF). 다음: A → T(새 소속사 편 #6).
- YouTube: short34 인천(WO5cmG3sd_4 추정, 제목 "Seoul to Incheon Day Trip…", 공개). 고정 댓글·썸네일 미적용.
- 블로그 K-pop 소속사 글 게시 + 허브 페이지 30번째 링크 추가(허브 169편, 사이드바 문구는 168로 남아 있음).

## 12/11 FNC 편 — 소속사 시리즈 #6
- `shorts/agency/build_fnc.py` → `shorts/ready/fnc_tt.mp4`(13.2초, 무음, TikTok 글자카드 대기. 곡은 TikTok 검색창에서 P1Harmony, AI 라벨 OFF).
- YouTube 6SCpMlpKpF8 (공개, 음악 If I Had a Chicken, 썸네일, 재생목록, 고정 댓글). 블로그 소속사 글에 FNC 항목 추가.
- 사실: 46 Dosan-daero 85-gil. Visit Seoul=압구정로데오역 2번 출구 약 970m·일반 비공개 / Visit Gangnam=청담역 7호선. 다음 #7.
## 12/11 저녁 게시
- A: an31 남이섬(short31 편집, 곡 Crystal Music Box = TikTok 제한 없음 탭, AI 라벨 ON, 설명에 "link in bio"). 다음: T → 글자카드(새 소속사 #6 또는 taxi/hybe 중 TikTok에 없는 편).
- 12/11 유튜브: 쇼츠 14편 고정 댓글+설명란에 블로그 주소·제휴 링크 적용(프로젝트 문서 제휴링크_작성지침_20261211). TikTok 프로필 소개글에 블로그 주소 기재(링크 칸 없음).
- T: fnc_tt 게시(곡 Pretty Boy/P1Harmony, AI 라벨 OFF, 설명에 link in bio). 다음: A → 애니메이션(short26~32 중 미게시 편, 예: 28 구글맵·30 택시·31 남이섬은 완료).
- A: an27 서울역 짐보관(곡 Static Eclipse, AI 라벨 ON, link in bio). 다음: T → 글자카드(새 소속사 #7 또는 taxi/hybe 중 TikTok 미게시).
- 12/11 #7 후보 조사: 큐브(성수 아차산로 83, 성수역 1번 출구 도보 약 5분 — Visit Seoul K-Star Road 페이지, 카페 CUBAKER 현재 영업 미확인). Commons에 큐브·플레디스·KQ·울림·판타지오 사옥 사진 없음(로고뿐) → 글자카드 제작 보류. 사진은 위키백과 영어판 로컬 파일 또는 AI 일러스트(표기)로만 가능.

## 12/12
- T: e-Arrival Card(`agency/build_eac.py`, `ready/eac_tt.mp4`, 곡 Late Spring, AI 라벨 OFF) → A: an29 한강버스 동절기(곡 Jingle Bells, AI 라벨 ON). 다음: T → 새 글자카드 소재 필요(기존 소재 모두 게시됨).

## 12/13 CUBE(i-dle) 편 — 소속사 시리즈 #7
- `shorts/agency/build_cube.py` → `shorts/ready/cube_tt.mp4`(11.3초, 무음, TikTok 글자카드 대기: 저녁 게시. 곡은 TikTok 검색창에서 i-dle, AI 라벨 OFF).
- TikTok 설명: How to get to CUBE Entertainment (i-dle, PENTAGON): Line 2 Seongsu Station, Exit 1, about 5 min walk (Visit Seoul). 83 Achasan-ro. It is an office, view from outside. Photos: LERK (CC BY-SA 4.0), Crossmr (CC BY-SA 3.0). Guide: link in bio
- YouTube RwqHEJ9Tvrs (공개, 음악 Bike Rides, 썸네일, 재생목록, 고정 댓글). 블로그 소속사 글에 CUBE 추가. 다음 #8.

- 음악 반복 금지: 올리기 전 직전 게시물의 음원을 확인하고 다른 곡을 고른다(유튜브·틱톡 각각). 사용한 곡명은 posted.json 항목의 "music"에 적는다. (직전 사용: 틱톡 Digital Horizon, 유튜브 Beat Your Competition)
- 12/13 JYP 재제작(agency/build_jyp_v2.py): YouTube oc2kTPrkTIc(Retro), TikTok 7718701834998664455(Quick Slice). 옛 BSBJ1rTQL90·옛 TikTok은 비공개.
- 길찾기 쇼츠 규칙(대표 12/13 '화면 멈춤' 지적): 모든 장면이 움직여야 함(정지 글자카드 금지). 안내하는 출구와 다른 출구 번호가 보이는 사진 금지, 사진이 없으면 도형 안내판으로.
- 12/13 채널 정리(대표 승인): YouTube 재생목록 5개 = K-pop Agencies / Getting Around Korea(교통) / Seoul Food and Markets / Busan Travel Guides / Korea Sights, Festivals and Travel Tips. 새 업로드는 해당 재생목록에 꼭 담는다(부산 교통·시장은 두 곳).
- 올리기 전 같은 주제가 이미 공개돼 있는지 확인(중복 게시 금지). 12/13 중복이라 비공개: rkIzkJ0UcyM, T4DUlOheGkc, WO5cmG3sd_4, tpg99m4rWe4, hcVcgUe08K0, S3dy_hIrktk.

## 12/13 밤 게시
- A: an19 한라산 겨울(곡 Swaggy Christmas, AI 라벨 ON; 예약·신분증 카드는 공식 확인 못 해 제외). T: cube_tt(곡 Queencard/i-dle). 다음: A → T(새 글자카드 필요 여부 ready/ 확인).

## 12/13 밤 틱톡 재게시(음악·사진 표지)
- 새로 게시(제한 없음 탭 곡, 기본 음량, AI 라벨 ON): 남이섬(Sunrise), 제주(Digital Horizon), DMZ(Future), 개성만두(Crystal Music Box), 화성(Quick Slice), 외국카드 키오스크(Digital Horizon), T-money(Future), 구글지도(Sunrise), HYBE(Crystal Music Box).
- 옛 판 10개는 '나만 보기'(음악 없음·글자 표지). 서울역 짐보관은 12/11 영상이 있어 옛 글자판만 내림.
- 원본: 인물 표지판 = 바탕화면\영어쇼츠_유튜브\스토리영상_킹컷_20261121\고도화완성_강한움직임\쇼츠NN편_고도화.mp4 (설명문은 meta_14_43.txt). 이번 재게시에는 이 판을 썼다(업로드용_압축 판은 쓰지 않음). 재게시는 번갈아 순서(posted.json)에 넣지 않는다.
- 해시태그는 설명 본문을 execCommand로 넣은 뒤 키 입력(type)으로 치면 중복되지 않는다.

## 12/13 올리브영 Top10 2편 (shorts/oy_top10.py, 사진 shorts/oy_assets = ChatGPT 생성 장면, 제품 없음)
- 블로그: https://seoulbylocals.blogspot.com/2026/12/olive-young-global-top-orders-10-items.html
- YouTube 공개: 1편 YnSkp59tC30(Statement), 2편 Rw74TtPm7PE(If I Had a Chicken), AI 사용 '예', 재생목록 Korea Sights.
- TikTok: 1편(Jingle Bells), 2편(Digital Horizon), AI 라벨 ON. 캡션에 '#10' 같은 # 숫자를 쓰면 문구가 중복된다.
- 순위는 대표님이 준 12/13 목록, 가격 10개는 상품 페이지에서 확인. 가격·순위 바뀌면 ITEMS·DATE 수정 후 재생성.

## 12/14 P NATION(PSY) 편 — 소속사 시리즈 #8
- `shorts/agency/build_pnation.py` → `shorts/ready/pnation_tt.mp4`(10.8초, 무음, TikTok 글자카드 대기. 곡은 TikTok 검색창에서 PSY, AI 라벨 OFF). 사진 없이 움직이는 안내 그래픽.
- TikTok 설명: PSY's agency (Gangnam Style!) P NATION: Line 3, Sinsa Station. 21 Nonhyeon-ro 151-gil. It is an office, view from outside. Guide: link in bio
- YouTube o92MKX3nPRg (공개, 음악 Rain Fuse, 썸네일 shorts/thumbs/pnation.jpg, 재생목록, 고정 댓글).
- 사실: visitgangnam.net/en/places/p-nation(신사역 3호선, 주소, PSY 설립), pnation.com(주소 일치). 출구·도보시간 공식 정보 없음 → 안 씀. 다음 #9 (Fantagio: Visit Gangnam 청담역 7호선).

## 12/14 게시 중단 (대표 13:12 지시)
- 이 저장소의 Seoul By Locals 게시·팔로우 작업은 중단, 매일 점검(읽기만)으로 전환. instagram_queue.md 도 중단 상태. 대표가 다시 지시하기 전에는 올리지 않는다.

- 12/14 13:33: 19:53 TikTok 게시 작업 끔. 예외: 핀터레스트 핀 하루 2개만 21:13 점검 작업이 게시(대표 지시). 영상 제작·게시는 계속 중단.
