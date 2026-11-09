# 알라이·레닌봉 트레킹 코스 지도

맵박스 지도 웹페이지. 코스선, 거점 마커, 고도계, 트레일 미리보기(지형 위 카메라 이동).

- 페이지: `index.html`(코스 지도), `compare.html`(일정 비교), `trip-6/7/9.html`(일정 상세). 헤더는 `index.html`과 `build_pages.py`의 NAV에 있다.
- 일정표가 바뀌면 시트를 xlsx로 받아 `python3 -I build_pages.py <저장 파일 3개>`로 다시 만든다. 파일 없이 실행하면 `data/trips.json`을 쓴다.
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
- 추정 위치: CBT 유르트·두드림유르트는 실측 오르막·내리막에 맞춰 고개 고도에서 760m·341m 낮은 지점, 차도 끝(패스에서 약 11km). 현장 GPS로 `build.py`의 S, E 값과 yurt 계산을 고친다.
