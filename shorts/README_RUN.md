# 매일 TikTok 게시 (글자카드 ↔ 애니메이션 번갈아)
규칙: 같은 종류 연속 금지. 편마다 다른 음악. 영상 속 사실은 공식 확인된 것만. AI 부분은 화면 표시 + TikTok AI 라벨 켬.
## 준비 (새 세션마다)
mkdir -p /home/claude/tt /home/claude/music /home/claude/shp; cd <이 저장소>/shorts
cp anim.py queue.py posted.json /home/claude/tt/; cp music/* /home/claude/music/; cp lib.py build_all.py /home/claude/shp/
photos/ 는 /mnt/user-data/uploads/Downloads/ 로 복사 (build_all.py 가 그 경로를 읽음)
## 1회 실행 = 2편 (queue.py 가 알려주는 종류부터)
1. `python3 /home/claude/tt/queue.py` → 다음 종류.
2. T(글자카드): 아직 TikTok에 없는 편만. 먼저 shorts/ready/ 의 새 소속사 편(일일 미션이 만든 것)을 쓰고, 없으면 taxi(shp_taxi), hybe. (JYP 편은 12/8 게시 완료) TikTok 내 콘텐츠 목록으로 중복 확인. 없으면 이번엔 건너뛰고 대표님께 새 글자카드 소재 필요하다고 보고.
3. A(애니메이션 편집): 유튜브 쇼츠 중 사실 확인된 편(6 N버스,7 즉시환급,8 궁궐,9 호텔세금)부터, 안 올린 편 순서. PC 바탕화면\영어쇼츠_유튜브\업로드용_압축\shortNN.mp4 를 device_stage_files 로 가져와 anim.py build() 로 11~12초 컷(훅 문구 + 정보카드 4장 1.4초 + 마지막 커플 + FOLLOW). 컷 구간은 contact sheet(`ffmpeg ... tile`)로 보고 고름. 원본 음성 제거, 음악은 pick_music 자동.
4. TikTok 게시: Chrome 새 탭 → tiktokstudio/upload → find 로 file-input → file_upload(/home/claude 아래 복사본, 3.8MB 이하) → 설명 JS execCommand → `.Switch__root` 2번(AI 생성 콘텐츠) 클릭 → '게시' 버튼 JS 클릭 → /tiktokstudio/content 로 이동되면 성공. 화면 캡처가 멈추면 새 탭. 로그인 화면이면 중단하고 보고.
5. 설명란 끝에 음악 출처 표기: Fork and Spoon / Faceoff / Stratosphere / Ghost Dance / Sugar Plum Dark Mix 는 "Music: <곡명> by Kevin MacLeod (incompetech.com), CC BY 3.0". Better 는 YouTube 라이브러리 곡.
6. `python3 queue.py add A|T 이름` 로 기록 → posted.json 과 music/used.txt 를 저장소 shorts/ 에 복사해 commit·push.
7. 보고 3줄 이내.
