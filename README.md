# 알라이·레닌봉 트레킹 코스 지도

맵박스 지도 웹페이지. 코스선, 거점 마커, 고도계, 트레일 미리보기(지형 위 카메라 이동).

- 페이지: `index.html`(코스 지도), `compare.html`(일정 비교), `trip-0717.html`(확정 일정 상세), `trip-6/7/9/0729.html`(비교용 1~4안 상세). 헤더 메뉴는 `build_pages.py`의 META에서 만들고 `index.html`에도 같이 넣는다.
- 일정표가 바뀌면 시트를 xlsx로 받아 `python3 -I build_pages.py <저장 파일들>`로 다시 만든다. 준 파일의 일정만 바뀌고 나머지는 `data/trips.json`을 쓴다.
- 확정 일정(`0717`, 7/17 출발)과 4안(`0729`, 7/29 출발)은 [고객용] 시트의 xlsx를 넣는다. 5안(`0731`)은 2026-12-29에 뺐고 2e3eb4c 커밋에 남아 있다. 예전 주소 `trip-0731.html`은 비교 페이지로 넘겨 주는 빈 페이지다. 요금은 `build_pages.py`의 PRICE, 걷는 구간 표는 WALK에 있다.
- 두드림유르트 → 게이트 하산 구간: 2안·3안 시트에는 '차도까지 하산 3시간'만 있어 `fill_gate`가 구간 설명을 채운다. 약 5.4km, 오르막 약 30m, 내리막 약 570m는 올트레일 경로 기준이다. 2안·3안 PDF에는 아직 없다.
- CBT 유르트 → 두드림유르트는 실측 6.8km, 올트레일 8.4km(6.5+1.9)로 다르다. 올트레일 출발점이 약 90m 낮고(오르막 850m, 실측 760m) 그만큼 아래에서 출발한 것으로 보인다. 1~3안과 지도는 실측, 확정 일정과 4안은 올트레일 값을 쓴다.
- 미리보기 카메라: 경로를 미리 계산(`buildPath`)하고 `setPitchBearing`으로 움직인다. `lookAtPoint`는 각도 한계(85°)에 걸려 카메라 높이가 튄다. 지형 과장값 EX를 바꾸면 카메라 높이 계산에도 같이 반영된다.
- 일정표 파일: `files/trip-N.pdf`와 쪽별 이미지 `files/trip-N-pK.png`는 시트에서 받은 복사본이다. 시트를 고치면 시트를 PDF·xlsx로 내려받아 `make_files.py`(PDF 저장 파일, pymupdf 필요)와 `build_pages.py`(xlsx 저장 파일)를 차례로 실행한다.
- CSS를 고치면 `site.css?v=N` 번호를 `index.html`과 `build_pages.py`에서 함께 올린다.
- 고객용 PDF: `make_files.py`는 `[고객용]` 사본 시트(`[확인 필요]` 없음)의 PDF만 받는다. 상세 페이지 내용은 내부 시트 xlsx로 `build_pages.py`가 만든다.
- 레닌봉 코스 데이터는 베이스캠프 → 트래블러스 패스 → 베이스캠프 복귀 구간까지 붙어 있다(`build.py`).
- 실행: `python3 -m http.server 3011` (launch.json `alay-lenin-map`)
- 데이터 다시 만들기: `python3 -I build.py` → `data.js`
- 토큰: `config.js`. 공개 배포 때는 dolomiti.co.kr로 주소가 제한된 토큰으로 바꾼다.
- 경로: OSM 등산로를 BRouter(hiking-mountain)로 연결(`data/*-brouter.json`). 차량 구간은 OSRM, 오시-코조캘렌-CBT 유르트는 개략 직선.
- 실측 수치(2026-11-09, 진우님): CBT 유르트→집틱 패스→두드림유르트 6.8km·4시간·↑760m·↓341m, 툴파르콜→베이스캠프 3km·1시간·↑160m·↓75m, 베이스캠프↔트래블러스 패스 왕복 10.3km·4시간·↑↓518m. 지도의 수치 카드는 `build.py`의 OFFICIAL 값을 쓴다.
- 추정 위치: CBT 유르트·두드림유르트는 실측 오르막·내리막에 맞춰 고개 고도에서 760m·341m 낮은 지점, 게이트(고개 너머에서 처음 3,300m가 되는 곳). 현장 GPS로 `build.py`의 S, E 값과 yurt 계산을 고친다.
