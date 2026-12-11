# travelreels — 무료 여행 릴스 자동 제작
1. 사진 9:16 자르기: `python3 crop916.py <사진폴더> <출력폴더> [--variants 3]`
2. 영상 만들기: `python3 make_reel.py specs/sample_hotel.json out/` → mp4 + 캡션 txt (음성 edge-tts, 안 되면 gTTS; 자막·켄번즈 포함)
3. (선택) 쿠팡 API로 스펙 생성: `python3 coupang_fetch.py "부산 호텔" --out specs/x.json` (키는 환경변수)
주의: 대본은 "정보 소개"로 쓴다(다녀온 척 금지). 쿠팡 공식 사진 사용은 약관상 주의 사용 — 대표님이 최종 판단. 광고 표기 문구는 caption.txt에 자동 포함.
