# 자동화 (AI 토큰 0)
- news_fetch.py  RSS→기사 JSON(중복제거 state/seen.json, 지역분류 regions.py)
- songan_add.py  송안일보 정적 페이지 추가 / 명주일보는 hangyeol-ilbo-site daily-publish.js
- shorts_build.py FFmpeg 쇼츠 조립 / youtube_upload.py 유튜브 API 업로드
- 워크플로 .github/workflows/daily-news.yml (10:23·15:47 KST)
- 필요 시크릿: HG_REPO_TOKEN(비공개 repo 읽기 PAT), 선택 SUMMARY_API_URL/KEY/MODEL, 유튜브용 YT_CLIENT_ID/YT_CLIENT_SECRET/YT_REFRESH_TOKEN
