"""일정 비교(compare.html)와 일정별 상세(trip-0717/6/7/9/0729.html)를 만든다.

사용법: python3 -I build_pages.py <시트를 xlsx로 내려받은 저장 파일들>
준 파일의 일정만 바꾸고, 나머지는 data/trips.json(마지막으로 읽은 시트 내용)을 그대로 쓴다.
확정 일정(0717)과 4안(0729)은 [고객용] 시트에서 읽는다.
"""
import base64, datetime, glob, html, io, json, os, re, sys, zipfile
import xml.etree.ElementTree as ET

M = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
IDS = {'1jB53AJZHaoadYfwTCR3kw6RIRa9xWmapLsVsm4Qe7E4': '6',
       '1JGlaEhrE8_JIDEwztkn9RI6Whd6qA4sgzvq7LxXx6nY': '7',
       '1vFtOh2XIg6UYEzWnLGLMb325odbyIyd4QXgoptDE13M': '9',
       '1_X2ecmCTCamN6qhQ6jO244TCaW_Q86OFeeLKHex1ilY': '0729',
       '1sozd5IpNVUPgvisZkSZhqAKeuqIAfl3UF36XyaH-kWI': '0717'}


def read_sheet(path):
    j = json.load(open(path, encoding='utf8'))
    z = zipfile.ZipFile(io.BytesIO(base64.b64decode(j['content'])))
    ss = [''.join(t.text or '' for t in si.iter(M + 't'))
          for si in ET.fromstring(z.read('xl/sharedStrings.xml'))]
    cells = {}
    for c in ET.fromstring(z.read('xl/worksheets/sheet1.xml')).iter(M + 'c'):
        v = c.find(M + 'v')
        if v is None:
            continue
        m = re.match(r'([A-Z]+)(\d+)', c.get('r'))
        cells[(int(m[2]), m[1])] = ss[int(v.text)] if c.get('t') == 's' else v.text
    rows = sorted({r for r, c in cells if c == 'A' and str(cells[(r, c)]).startswith('DAY')})
    days = []
    for r in rows:
        g = lambda c: str(cells.get((r, c), '')).strip()
        date = g('B')
        if re.fullmatch(r'\d+(\.0)?', date):  # 시트의 날짜값 → '7월 31일'
            d = datetime.date(1899, 12, 30) + datetime.timedelta(days=int(float(date)))
            date = f'{d.month}월 {d.day}일'
        days.append(dict(no=g('A'), date=date, area=g('C').replace('두드림\n유르트', '두드림유르트'), move=g('D'), time=g('E'), plan=g('F'), meal=g('G')))
    head = lambda r, c='C': str(cells.get((r, c), '')).strip()
    return IDS[j['id']], dict(title=head(3, 'A'), people=head(5), price=head(5, 'F'), base=head(6),
                              inc=head(7), exc=head(8), note=head(9), days=days)


FIX = '0717'  # 확정 일정(2026-12-29 진우님). 나머지 1~4안은 비교용이다.
META = {
    '0717': dict(no='확정', name='9일 알라이·레닌봉 + 타슈켄트', nav='일정 (7/17)', date='7월 17일(토)~7월 25일(일)',
              nights='7박 9일', tag='집틱 패스 이틀 + 레닌봉', course='alay', air='대한항공, 토 출발·일 귀국',
              trek='3일 + 고소적응 1일', passes='집틱 패스, 트래블러스 패스', peak='4,185m', stay='3박 (유르트 2)', city='타슈켄트, 오시, 비슈케크', inner='타슈켄트-오시 항공, 오시-비슈케크 국내선, 비슈케크-타슈켄트 항공',
              card='집틱 패스를 넘어 두드림유르트에서 자고, 다음 날 게이트로 내려와 레닌봉 베이스캠프로 갑니다. 일출 무렵 트래블러스 패스를 다녀온 뒤 오시와 비슈케크를 둘러보고 타슈켄트에서 돌아옵니다.',
              lead='집틱 패스를 이틀에 나누어 넘고 레닌봉 트래블러스 패스까지 걷는 일정입니다. 타슈켄트로 들어가 오시와 비슈케크를 둘러보고 돌아옵니다.'),
    '6': dict(no='1안', name='6일 레닌봉', date='8월 3일~8일 (예시)', nights='4박 6일', tag='입문, 짧은 휴가', course='lenin', air='티웨이, 화 출발·일 귀국',
              trek='2일', passes='트래블러스 패스', peak='4,150m', stay='2박 (유르트 1)', city='오시', inner='비슈케크-오시 항공',
              card='아침에 베이스캠프로 올라 정비한 뒤 트래블러스 패스를 다녀옵니다. 다음 날 일출을 보고 내려오며, 오시 1박으로 귀국편 여유가 있습니다.',
              lead='레닌봉 하나에 집중하는 가장 짧은 일정입니다. 베이스캠프 유르트에서 하룻밤 자며 트래블러스 패스와 일출을 봅니다.'),
    '7': dict(no='2안', name='7일 알라이·레닌봉', date='7월 31일~8월 6일 (예시)', nights='5박 7일', tag='핵심 코스 전체', course='alay', air='티웨이, 토 출발·금 귀국',
              trek='3일', passes='집틱 패스, 트래블러스 패스', peak='4,185m', stay='3박 (유르트 2)', city='오시', inner='비슈케크-오시 항공',
              card='집틱 패스를 넘어 두드림유르트에서 자고, 사리모굴을 거쳐 레닌봉으로 이어 갑니다. 새벽 5시에 출발하는 패스 산행이 가장 힘든 날입니다.',
              lead='알라이 산맥과 레닌봉을 이어 걷는 키르기스 트레킹의 핵심 일정입니다.'),
    '9': dict(no='3안', name='9일 + 사마르칸트', date='7월 30일~8월 7일 (예시)', nights='7박 9일', tag='트레킹 + 실크로드', course='alay', air='아시아나, 금 출발·토 귀국',
              trek='3일', passes='집틱 패스, 트래블러스 패스', peak='4,185m', stay='3박 (유르트 2)', city='타슈켄트, 사마르칸트', inner='타슈켄트-오시 항공, 고속열차',
              card='7일과 같은 트레킹에 타슈켄트 시내 관광과 사마르칸트 1박을 더합니다. 패스를 다녀온 날 밤 항공으로 타슈켄트로 이동합니다.',
              lead='7일 일정과 같은 트레킹에 우즈베키스탄 3박을 더한 일정입니다.'),
    '0729': dict(no='4안', name='9일 레닌봉·집틱 + 타슈켄트', nav='9일 + 타슈켄트 (7/29)', date='7월 29일(목)~8월 6일(금)',
              nights='7박 9일', tag='레닌봉에서 먼저 고도 적응', course='lenin', air='트리니티항공 출발·우즈베키스탄항공 귀국, 목 출발·금 귀국',
              trek='3일 + 고소적응 1일', passes='트래블러스 패스, 집틱 패스', peak='4,185m', stay='3박 (유르트 1)', city='오시, 타슈켄트', inner='비슈케크-오시 국내선, 오시-타슈켄트 항공',
              card='사리모굴과 레닌봉에서 사흘을 자며 고도에 적응한 뒤, 집틱 패스를 게이트에서 CBT 유르트까지 하루에 넘습니다. 비슈케크로 들어가 타슈켄트에서 돌아옵니다.',
              lead='레닌봉을 먼저 걷고 집틱 패스를 마지막에 넘는 일정입니다. 비슈케크로 들어가 오시와 타슈켄트를 둘러보고 돌아옵니다.'),
}
ALT = {
    '0717': [('D1', 450, 450), ('D2', 963, 963), ('D3', 2200, 2200), ('D4', 4185, 3841), ('D5', 3600, 3600), ('D6', 4150, 963), ('D7', 963, 800), ('D8', 800, None)],
    '6': [('D1', 800, 800), ('D2', 3600, 3000), ('D3', 4150, 3600), ('D4', 3600, 963), ('D5', 963, None)],
    '7': [('D1', 800, 800), ('D2', 2200, 2200), ('D3', 4185, 3841), ('D4', 3600, 3600), ('D5', 4150, 963), ('D6', 963, None)],
    '9': [('D1', 450, 450), ('D2', 963, 963), ('D3', 2200, 2200), ('D4', 4185, 3841), ('D5', 3600, 3600), ('D6', 4150, 450), ('D7', 700, 700), ('D8', 700, None)],
    '0729': [('D1', 800, 800), ('D2', 963, 963), ('D3', 3600, 3000), ('D4', 3600, 3600), ('D5', 4150, 3000), ('D6', 4185, 963), ('D7', 963, 450), ('D8', 450, None)],
}
# 일정별로 걷는 구간. 1~3안은 현장 실측(2026-11-09), 확정 일정과 4안의 집틱 패스와 '두드림유르트 → 게이트'는 올트레일 경로 기준.
BC = '툴파르콜 → 베이스캠프<br>3km · 1시간'
TP = '베이스캠프에서 왕복<br>10.3km · 4시간'
J1 = 'CBT 유르트 → 두드림유르트<br>6.8km · 4시간'
J2 = '두드림유르트 → 게이트<br>약 5.4km · 3시간'
WALK = [
    ('고소적응', {'6': [('DAY 2', '이숨루드노에 호수 산책<br>1~2시간')], '7': [('DAY 2', '시간이 남으면 마을 주변')], '9': [('DAY 3', '시간이 남으면 마을 주변')],
               '0729': [('DAY 3', '치이르치크 고개(약 2,400m)<br>2~3시간'), ('DAY 4', '희망자만 캠프 주변<br>2~3시간')], '0717': [('DAY 3', '코조켈렌 마을과 협곡<br>2시간')]}),
    ('집틱 패스', {'6': [], '7': [('DAY 3', J1), ('DAY 4', J2)], '9': [('DAY 4', J1), ('DAY 5', J2)],
               '0729': [('DAY 6', '게이트 → CBT 유르트<br>13.8km · 7시간 30분~8시간')], '0717': [('DAY 4', 'CBT 유르트 → 두드림유르트<br>8.4km · 5~6시간'), ('DAY 5', '두드림유르트 → 게이트<br>5.4km · 약 2시간')]}),
    ('레닌봉 베이스캠프', {'6': [('DAY 3', BC)], '7': [('DAY 4', BC)], '9': [('DAY 5', BC)], '0729': [('DAY 4', BC)], '0717': [('DAY 5', '게이트에서 현지차량으로 이동')]}),
    ('트래블러스 패스', {'6': [('DAY 3', TP)], '7': [('DAY 5', TP)], '9': [('DAY 6', TP)], '0729': [('DAY 5', TP)], '0717': [('DAY 6', TP)]}),
]
WALK_KM = {'6': '13.3km', '7': '약 25.5km', '9': '약 25.5km', '0729': '27.1km', '0717': '24.1km'}
WALK_NOTE = ('확정 일정과 4안의 집틱 패스, 2안·3안의 두드림유르트 → 게이트 구간은 올트레일 경로 기준이고, 나머지는 현장 실측입니다. '
             '재는 방법이 달라 같은 구간도 확정 일정과 2안·3안의 숫자가 다릅니다. 합계에 고소적응 걷기는 넣지 않았습니다.')
# 내부 시트의 '차도까지 하산' 한 줄에 빠진 구간 설명을 채운다(2안·3안). 거리와 오르내림은 올트레일 경로, 3시간은 시트 값.
GATE_OLD = '차도까지 하산 트레킹 3시간, 차량으로 사리모굴 이동 후 점심 식사'
GATE_NEW = '''두드림유르트 - 게이트(약 3,300m) / 약 5.4km(3시간), 오르막 약 30m·내리막 약 570m
처음 약 2km는 가파르고, 그 뒤로는 계곡을 따라 완만하게 내려가는 길
게이트에서 차량으로 사리모굴 이동 후 점심 식사'''


def local_car(t):
    """확정 일정과 4안의 키르기스 차량은 '현지차량'으로만 쓴다(2026-12-29 진우님). 시트가 아직 옛 표현이어도 페이지는 맞춘다."""
    fix = lambda s: re.sub(r'전용 ?지프', '현지차량', re.sub(r'전용 지프로', '현지차량으로', re.sub(r'(전용 )?오프로드 지프\([^)]*\)', '현지차량', s)))
    t['base'] = fix(t['base'])
    for d in t['days']:
        d['plan'], d['move'] = fix(d['plan']), fix(d['move'])
    return t


def fill_gate(t):
    for d in t['days']:
        if GATE_OLD in d['plan']:
            d['plan'] = d['plan'].replace(GATE_OLD, GATE_NEW)
            d['area'] = d['area'].replace('두드림유르트\n', '두드림유르트\n게이트\n', 1)
    return t



# 인원 구간별 1인 권장 판매가(만원). output/270720_키르기스_5종원가/03_cost_report.md, 2026-11-05 진우님 확정 구간가.
# (8~9명, 10~13명, 14~20명) 항공 불포함 / 항공 포함
PRICE = {'6': ((246, 229, 208), (355, 338, 317)),
         '7': ((290, 271, 246), (399, 380, 356)),
         '9': ((423, 393, 354), (581, 551, 511)),
         # 확정 일정·4안: [고객용] 시트의 2027년 예상가(2026-12-29). 항공 불포함만 있다.
         '0729': ((337, 314, 285),),
         '0717': ((379, 355, 321),)}
BANDS = ('8~9명', '10~13명', '14~20명')
PRICE_NOTE = '1인 요금, 항공 불포함, 2027년 예상 요금입니다. 환율 1USD=1,450원 기준이며 확정 견적 때 바뀔 수 있습니다.'
PRICE_NOTE_NEW = '1인 요금, 국제선 항공 불포함, 2027년 예상 요금입니다. 확정 견적 때 바뀔 수 있습니다.'
PRICE_NOTE_ALL = '모두 1인 기준, 국제선 항공 불포함 예상가이며 확정 견적 때 바뀔 수 있습니다. 1~3안은 2026년 11월에 다른 기준으로 계산한 금액이라, 확정 일정·4안과 같은 조건으로 비교하기 어렵습니다.'
NEW = ('0717', '0729')


def won(k, i):
    return f'{PRICE[k][0][i]}만원' if PRICE[k] else '다시 계산 중'


def th(k):
    return f'<th><a href="trip-{k}.html"><b>{META[k]["no"]}</b><span>{META[k]["name"]}</span></a></th>'


def price_table(keys):
    """인원 구간별 1인 요금 표(항공 불포함만 보여 준다). keys가 하나면 상품 하나, 여럿이면 비교표."""
    if len(keys) == 1:
        rows = ''.join(f'<tr><td>{n}</td><td><b>{won(keys[0], i)}</b></td></tr>' for i, n in enumerate(BANDS))
        return f'<div class="scroll"><table class="cmp"><tr><th>출발 인원</th><th>1인 요금 (항공 불포함)</th></tr>{rows}</table></div>'
    head = ''.join(th(k) for k in keys)
    rows = ''.join(f'<tr><td>{n}</td>' + ''.join(f'<td><b>{won(k, i)}</b></td>' for k in keys) + '</tr>'
                   for i, n in enumerate(BANDS))
    return f'<div class="scroll"><table class="cmp price"><tr><th>출발 인원</th>{head}</tr>{rows}</table></div>'
NAV = [('index.html', '코스 지도'), ('compare.html', '일정 비교')] + [
    (f'trip-{k}.html', f'{m["no"]} {m.get("nav", m["name"])}') for k, m in META.items()]
ALT_NOTE = '막대는 그날 오른 최고 지점, 점은 자는 곳입니다. 점이 없는 날은 기내 숙박입니다. 코조캘렌은 2,200m(Visit Alay) 기준입니다.'


def esc(s):
    return html.escape(s, quote=False)


def red(s):
    """손님이 보는 페이지라 내부용 [확인 필요] 표시를 지운다(고객용 PDF와 같은 규칙)."""
    s = re.sub(r'\[확인 ?필요\]km\(([^)]*)\)', r'\1', s)
    s = re.sub(r'\s*•\s*해외여행자보험\s*\[확인 ?필요\]', '', s)
    s = re.sub(r'\s*\[[^\]\n]*확인 ?필요\]', '', s)
    return esc(s)


def nav_html(cur):
    on = ' aria-current="page"'
    return '<nav aria-label="주 메뉴">' + ''.join(f'<a href="{h}"{on if h == cur else ""}>{n}</a>' for h, n in NAV) + '</nav>'


def page(cur, title, body):
    return f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | 키르기스 트레킹</title><link href="site.css?v=5" rel="stylesheet"></head>
<body><header class="hdr"><a class="logo" href="index.html">두드림 키르기스 트레킹</a>{nav_html(cur)}</header>
<main class="wrap">{body}</main>
<footer class="ft">두드림여행사 · 010-2782-2660 · dodreamtour.com</footer></body></html>
'''


def alt_svg(key, small=False):
    """일자별 고도 막대. small은 비교 페이지용(휴대폰 폭에서도 글자가 줄지 않는 크기)."""
    width, band = (340, 36) if small else (560, 58)
    base, k, x = 176, 128 / 4500, 46
    y = lambda v: base - v * k
    s = [f'<line x1="0" x2="{width}" y1="{y(3000):.1f}" y2="{y(3000):.1f}" stroke="#a5abb3" stroke-dasharray="4 4"/>'
         f'<text x="0" y="{y(3000) - 4:.1f}">3,000m</text>']
    for i, (d, h, sl) in enumerate(ALT[key]):
        bx = x + i * band + 4
        w = band - 12
        c = bx + w / 2
        over = h >= 4000
        s.append(f'<rect x="{bx}" y="{y(h):.1f}" width="{w}" height="{base - y(h):.1f}" rx="3" fill="{"#2a78d6" if over else "#d9d8d1"}"><title>{d} {h:,}m</title></rect>')
        if over:
            s.append(f'<text x="{c}" y="{y(h) - 5:.1f}" text-anchor="middle" class="v">{h:,}</text>')
        if sl:
            s.append(f'<circle cx="{c}" cy="{y(sl):.1f}" r="4.5" fill="#111" stroke="#fff" stroke-width="1.4"><title>자는 곳 {sl:,}m</title></circle>')
        s.append(f'<text x="{c}" y="{base + 15}" text-anchor="middle">{d}</text>')
    s.append(f'<line x1="0" x2="{width}" y1="{base}" y2="{base}" stroke="#b9bec5"/>')
    return f'<svg class="alt" viewBox="0 0 {width} 196" role="img" aria-label="{META[key]["name"]} 일자별 고도">{"".join(s)}</svg>'


def cards():
    return '<div class="cards">' + ''.join(
        f'<a class="card" href="trip-{k}.html"><b><i>{m["no"]}</i> {m["name"]}</b><div class="d">{m["nights"]} · {m["tag"]}</div>'
        f'<p>{m["card"]}</p><span class="go">상세 일정 보기 →</span></a>' for k, m in META.items() if k != FIX) + '</div>'


def fact_grid(key):
    m = META[key]
    facts = [('기간', m['nights']), ('최고 고도', m['peak']), ('트레킹 일수', m['trek']), ('항공', m['air']),
             ('산악 숙박', m['stay']), ('1인 요금 (항공 불포함)', f'{min(PRICE[key][0])}만원부터' if PRICE[key] else '다시 계산 중')]
    return '<div class="facts">' + ''.join(f'<div class="fact"><span>{a}</span><b>{b}</b></div>' for a, b in facts) + '</div>'


def fixed():
    m = META[FIX]
    return (f'<section class="fixed"><p class="opt"><i>확정 일정</i> {m["date"]}</p><h2>{m["name"]}</h2><p class="lead">{m["card"]}</p>{fact_grid(FIX)}'
            f'<div class="acts"><a class="btn" href="trip-{FIX}.html">확정 일정 자세히 보기</a><a class="btn sec" href="index.html?course={m["course"]}">코스 지도에서 보기</a></div></section>')


def walk_table():
    cell = lambda xs: ''.join(f'<p><b>{d}</b>{x}</p>' for d, x in xs) or '없음'
    rows = ''.join(f'<tr><td>{n}</td>' + ''.join(f'<td>{cell(w[k])}</td>' for k in META) + '</tr>' for n, w in WALK)
    total = ''.join(f'<td><b>{WALK_KM[k]}</b></td>' for k in META)
    return (f'<div class="scroll"><table class="cmp wide walk"><tr><th>구간</th>{"".join(th(k) for k in META)}</tr>{rows}'
            f'<tr><td>합계</td>{total}</tr></table></div>')


def compare():
    rows = [('기간', 'nights'), ('날짜 (2027년)', 'date'), ('항공', 'air'), ('트레킹 일수', 'trek'), ('넘는 고개', 'passes'),
            ('최고 고도', 'peak'), ('산악 숙박', 'stay'), ('도시 관광', 'city'), ('내부 이동', 'inner')]
    tr = ''.join(f'<tr><td>{n}</td>' + ''.join(f'<td>{META[k][f]}</td>' for k in META) + '</tr>' for n, f in rows)
    head = ''.join(th(k) for k in META)
    alts = ''.join(f'<figure><figcaption><b>{m["no"]}</b> {m["name"]}</figcaption>{alt_svg(k, True)}</figure>' for k, m in META.items())
    return page('compare.html', '일정 비교', f'''
<h1>키르기스 트레킹 일정</h1>
{fixed()}
<h2>비교용 일정</h2>
<p class="cap" style="margin:-4px 0 0">확정 일정과 견주어 보실 수 있게 1~4안을 함께 두었습니다.</p>
{cards()}
<h2>핵심 지표</h2>
<p class="swipe">표를 옆으로 밀면 4안까지 보입니다.</p>
<div class="scroll"><table class="cmp wide"><tr><th>지표</th>{head}</tr>{tr}
<tr><td>출발 인원</td><td colspan="{len(META)}">모두 최소 8명 · 최대 20명</td></tr></table></div>
<p class="cap">항공은 1~3안이 2026년, 확정 일정과 4안이 2027년 여름 시간표 기준입니다. 확정 일정은 같은 요일의 8월 항공편을 기준으로 적어, 7월 시간표가 나오면 시간이 바뀔 수 있습니다.</p>
<h2>걷는 구간</h2>
<p class="swipe">표를 옆으로 밀면 4안까지 보입니다.</p>
{walk_table()}
<p class="cap">{WALK_NOTE}</p>
<div class="note"><b>두드림유르트 → 게이트 하산 (확정 일정 DAY 5, 2안 DAY 4, 3안 DAY 5)</b>
<p>약 5.4km이고 내리막이 약 550m입니다. 시간은 일정에 따라 2~3시간으로 잡았습니다. 두드림유르트(3,841m)에서 자고 다음 날 아침 게이트(약 3,300m)까지 걸어 내려갑니다. 처음 약 2km는 가파르고, 그 뒤로는 계곡을 따라 완만합니다. 게이트에서 확정 일정은 레닌봉 베이스캠프로, 2안과 3안은 사리모굴로 차를 타고 갑니다.</p>
<p>4안은 이 길을 거꾸로 올라갑니다.</p></div>
<h2>인원별 1인 요금</h2>
<div class="note" style="margin:0 0 12px">{PRICE_NOTE_ALL}</div>
{price_table(list(META))}
<h2>일자별 고도</h2>
<p class="fig">4,000m를 넘는 날은 1안 1번, 나머지 2번</p>
<div class="alts">{alts}</div>
<p class="cap">{ALT_NOTE}</p>''')


def day_html(d):
    items = []
    stay = ''
    lines = [l.strip() for l in d['plan'].split('\n') if l.strip()]
    for i, l in enumerate(lines):
        if l.startswith('숙박'):
            stay = l.split(':', 1)[-1].strip()
            continue
        cls = ''
        if i == 0 and len(l) <= 26 and ',' not in l and re.search(r'(트레킹|관광|산책)$', l):
            cls = ' class="t"'
        elif re.search(r' - .* / |주변 / | - .*km|^총 [\d.]+km', l):
            cls = ' class="r"'
        items.append(f'<li{cls}>{red(l)}</li>')
    join = lambda s, sep: sep.join(x.strip() for x in s.split('\n') if x.strip())
    meta = [('교통', join(d['move'], ' · ')), ('시간', join(d['time'], ' · ')),
            ('식사', join(d['meal'].replace('조:', '조').replace('중:', '중').replace('석:', '석'), ' · '))]
    if stay:
        meta.insert(0, ('숙박', stay))
    m = ''.join(f'<span><b>{n}</b> {red(v)}</span>' for n, v in meta if v)
    return (f'<article class="day"><div><div class="no">{esc(d["no"])}</div><div class="dt">{esc(d["date"])}</div></div>'
            f'<div><div class="route">{esc(join(d["area"], " → "))}</div><ul>{"".join(items)}</ul><div class="meta">{m}</div></div></article>')


def sheet_modal(key, t):
    """일정표를 이미지로 먼저 보여 주고, 그 안에서 PDF를 내려받게 한다."""
    pages = sorted(glob.glob(os.path.join(here, 'files', f'trip-{key}-p*.png')))
    title = esc(t['title'])
    name = t['title'].replace(' ', '_') + '_일정표'
    imgs = ''.join(f'<img src="files/{os.path.basename(p)}" alt="{title} 일정표 {i}쪽" loading="lazy">'
                   for i, p in enumerate(pages, 1))
    return f'''<dialog class="sheet" id="sheet" aria-labelledby="sheet-title">
<div class="sheet-top"><b id="sheet-title">{title} 일정표</b>
<a class="btn" href="files/trip-{key}.pdf" download="{esc(name)}.pdf">PDF 다운로드</a>
<button class="sheet-x" id="close-sheet" type="button" aria-label="닫기">×</button></div>
<div class="sheet-body">{imgs}</div></dialog>
<script>
const dlg=document.getElementById('sheet');
document.getElementById('open-sheet').onclick=()=>dlg.showModal();
document.getElementById('close-sheet').onclick=()=>dlg.close();
dlg.addEventListener('click',e=>{{if(e.target===dlg)dlg.close();}});
</script>'''


def trip(key, t):
    m = META[key]
    info = [('출발 인원', t['people']), ('숙소·차량', t['base']), ('포함', t['inc']), ('불포함', t['exc']), ('참고', t['note'])]
    dl = ''.join(f'<dt>{a}</dt><dd>{red(b)}</dd>' for a, b in info if b)
    return page(f'trip-{key}.html', f'{m["no"]} {"일정 " if key == FIX else ""}{m["name"]}', f'''
<p class="opt">{"<i>확정 일정</i> " if key == FIX else m["no"] + " · "}{m["date"]}</p>
<h1>{esc(t["title"])}</h1>
<p class="lead">{m["lead"]}</p>
{fact_grid(key)}
<div class="acts"><a class="btn" href="index.html?course={m["course"]}">코스 지도에서 보기</a><button class="btn sec" id="open-sheet" type="button">일정표 미리보기</button><a class="btn sec" href="compare.html">일정 비교로 돌아가기</a></div>
{sheet_modal(key, t)}
<h2>인원별 1인 요금</h2>
{price_table([key])}
<p class="cap">{PRICE_NOTE_NEW if key in NEW else PRICE_NOTE}</p>
<h2>일자별 일정</h2>
{"".join(day_html(d) for d in t["days"])}
<h2>일자별 고도</h2>
{alt_svg(key)}
<p class="cap">{ALT_NOTE}</p>
<h2>상품 안내</h2>
<dl class="info">{dl}</dl>''')


here = os.path.dirname(os.path.abspath(__file__))
store = os.path.join(here, 'data', 'trips.json')
trips = json.load(open(store, encoding='utf8')) if os.path.exists(store) else {}
trips.update(read_sheet(p) for p in sys.argv[1:])
trips = {k: (local_car if k in NEW else fill_gate)(trips[k]) for k in META}
json.dump(trips, open(store, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
index = os.path.join(here, 'index.html')  # 지도 페이지는 메뉴만 바꾼다
src = open(index, encoding='utf8').read()
open(index, 'w', encoding='utf8').write(re.sub(r'<nav aria-label="주 메뉴">.*?</nav>', lambda _: nav_html('index.html'), src, count=1))
open(os.path.join(here, 'compare.html'), 'w', encoding='utf8').write(compare())
for k, t in trips.items():
    open(os.path.join(here, f'trip-{k}.html'), 'w', encoding='utf8').write(trip(k, t))
    print(k, t['title'], len(t['days']), 'days', t['people'], t['price'])
