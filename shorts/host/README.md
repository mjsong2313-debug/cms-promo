# 호스트 쇼츠 조립
1. 대본 -> `python3 tts2.py 대본.txt rest.mp3 1.12` (ELEVENLABS_API_KEY는 /home/claude/work/elevenlabs_onboard/.env, 저장소에 두지 않음)
2. 인트로: Kling Avatar(마스터 이미지 + 인트로 음성) -> 약 2.4s 클립(수동, 크레딧 소모)
3. `python3 make_host_short.py spec.json` -> 1080x1920 30fps h264+aac(44.1k stereo), 썸네일 포함. 음악은 넣지 않음(플랫폼 라이브러리).
spec.example.json 참고. 호스트는 가상 인물·AI 음성 고지, 개인 사용·효능 주장 금지.
4. 업로드 음악: YouTube 믹스 수준 8(키보드로 설정, 100=음악만), TikTok은 음량 손대지 않고 기본값(0dB) 그대로 (12/13 대표: 소리 줄이라는 말은 유튜브만). YouTube는 음성이 묻히면 안 됨.
