# CLAUDE.md — KSP 궤도 뷰어 작업 지침

이 파일은 Claude Code가 이 저장소에서 이어서 작업할 때 읽는 지침이다. 사용자(Scookie)와는 **한국어**로 대화한다.

## 1. 프로젝트 개요

Kerbal Space Program(KSP)의 Kerbin–Mun–Minmus 계를 3D 와이어프레임으로 보여주는 브라우저용 단일 페이지 도구.

- 게임 내 날짜(Year/Day/시:분:초)를 입력하면 그 시각의 Mun·Minmus 위치를 케플러 궤도로 계산해 그린다.
- 커리어 계약의 궤도 요소(Ap·Pe 고도, 경사각 i, 승교점 경도 LAN, 근점 편각 AoP)를 입력하면 목표 궤도를 Kerbin/Mun/Minmus 주위에 그린다.
- Kerbin 궤도의 경우 KSC가 목표 궤도면 아래를 지나는 "발사 창" 시각과 발사 방위각을 계산한다.
- 사용자는 **JNSQ 1x (스톡 스케일, Rescale_1X)** 를 플레이 중이며 이것이 기본 프리셋이다. Principia는 쓰지 않는다고 가정한다.

## 2. 파일 구조

```
index.html     전부 여기에 있다 (HTML + CSS + JS, 빌드 없음, 외부 라이브러리 없음)
.nojekyll      GitHub Pages가 Jekyll 처리를 하지 않게 하는 빈 파일
tests/smoke.py Playwright 헤드리스 점검 스크립트
README.md      사용자용 설명
CLAUDE.md      이 파일
```

**원칙: 단일 파일, 의존성 없음을 유지한다.** 외부 로드는 Google Fonts(Inter, Space Grotesk) 하나뿐이고 없어도 동작해야 한다. 3D는 three.js 없이 Canvas 2D에 직접 원근 투영한다.

## 3. index.html 안의 구조 (스크립트는 `{ }` 블록 하나)

| 영역 | 주요 이름 | 역할 |
|---|---|---|
| 행성계 데이터 | `jnsq(s)`, `PRESETS`, `usePreset(k)` | 프리셋별 Kerbin/Mun/Minmus/KSC/달력 값. `usePreset`가 전역 `KER`, `MOONS`, `BODY`, `KSC`, `CAL.kron`을 바꾼다 |
| 궤도역학 | `basis`, `perif`, `m2nu`, `nu2M`, `moonState`, `bodyPos`, `elOf` | 궤도 요소 → 관성 좌표 |
| Kerbin 자전·KSC | `rotDeg`, `kscPos`, `launchWins` | KSC 관성 위치, 발사 창(궤도면 통과 시각 이분법 탐색) |
| 날짜 | `CAL`, `split`, `joinDate`, `sfloor`, `fmtDate`, `fmtDur` | UT ↔ 게임 날짜 (Kronometer 방식 포함) |
| 상태·저장 | `S`, `KEY='kspOrbitViewer.v1'`, `save()` | localStorage에 시간·프리셋·달력·궤도 목록 저장 |
| UI | `syncInputs`, `setT`, `readInputs`, `renderList`, `updateWins`, `updateDyn`, `sysNote`, `setFocus` | 입력창·목록·읽기값 |
| 렌더 | `setCam`, `toCam`, `scr`, `proj`, `pline`, `seg`, `sphere`, `ring`, `draw` | 원근 투영, 근평면 클리핑, 와이어프레임 |
| 입력·루프 | pointer/wheel 핸들러, `frame` | 드래그 회전, 휠·핀치 확대, `dirty` 플래그로 필요할 때만 다시 그림 |

## 4. 좌표계와 규약 (바꾸지 말 것)

- 관성 좌표: **+X = 기준 방향**(KSP Solar Prime Vector), **+Z = 북극(Kerbin 자전축)**, 오른손 좌표계. 공전·자전 모두 +Z에서 내려다볼 때 반시계(순행).
- 궤도 회전: `R3(LAN)·R1(i)·R3(AoP)`. 모든 천체의 적도가 Kerbin 적도와 평행하므로 Mun/Minmus 주위 궤도도 같은 축을 쓰고 중심만 위성 위치로 옮긴다.
- 위성 위치: `M = M0 + n·UT` (epoch 0), `n = sqrt(μ_Kerbin / a³)`.
- **KSC 관성 경도 = initialRotation + 90° + 360°·UT/자전주기 + KSC 경도.**
  - +90°는 KSP 본체 좌표계(PlanetaryFrame)에서 경도 0이 자전각보다 90° 앞서기 때문이다.
  - 근거: 이 보정을 넣으면 JNSQ에서 시계 00:00일 때 KSC가 태양 반대편(자정)에 오고(오차 약 1.4°), JNSQ가 `initialRotation +180`과 시계 오프셋(반나절)을 넣은 의도와 맞는다. 게임 화면으로 직접 검증한 적은 아직 없다.
- 거리 단위는 내부적으로 m, 각도는 입력·저장 시 도(°), 계산 시 라디안.

## 5. 수치 출처와 검증된 값

### JNSQ (출처: github.com/Galileo88/JNSQ)
- `GameData/JNSQ/JNSQ_Bodies/{Sun,Kerbin,Mun,Minmus}.cfg` — 기본(2.7x) 값
- `Optional Mods/JNSQ_Rescale/Rescale_1X/...` — 1x는 반지름·장반경 ×0.4, Kerbin `rotationPeriod` ×0.5, 대기 70 km
- `GameData/JNSQ/JNSQ_Configs/OffsetTime.cfg` — Kerbin `initialRotation` +180, Kronometer `offsetTime` (1x: 10800, 2.7x: 21600)
- `GameData/JNSQ/JNSQ_Configs/Kronometer.cfg` — `useHomeDay = true`, `useHomeYear = true`
- μ는 Kopernicus 방식 `geeASL × 9.80665 × R²`, SOI는 `a·(μ/μ_parent)^0.4`

| JNSQ 1x | 값 |
|---|---|
| Kerbin | R 640 km, μ 4.01680384e12, 자전 21,600 s, 대기 70 km, initialRotation 180°, SOI ≈ 92,635 km |
| Mun | a 36,384 km, e 0.005, i 0.5°, LAN 45°, AoP 165°, M0 0, R 160 km, 주기 ≈ 688,027 s, SOI ≈ 5,544 km |
| Minmus | a 58,788 km, e 0.03, i 6°, LAN 75°, AoP 315°, M0 30°, R 64 km, 주기 ≈ 1,413,099 s, SOI ≈ 2,811 km |
| KSC | 위도 0°, 경도 −91.8° |
| Kronometer | 하루 = Kerbin 태양일 ≈ 21,646.886 s, 1년 = Kerbin 공전주기 ≈ 9,972,558.8 s (≈ 460.69일), 오프셋 10,800 s |

사용자 확인: 게임에서 Mun 고도가 약 35,000 km대 → 계산값 35,560~35,930 km와 일치.

### Kronometer 날짜 규칙 (출처: github.com/linuxgurugamer/Kronometer `src/ClockFormatter.cs` `GetDate`)
- 표시 시각 T = UT + offsetTime
- Year = floor(T / year) + 1
- Day = SmartFloor(T / day) − SmartFloor(floor(T/year)·year / day) + 1
- 시:분:초 = (T mod day)를 3600/60/1로 나눔 → 하루가 6시간 0분 47초이므로 시는 0~6
- 해의 경계가 하루 중간에 올 수 있다(그날은 새해 Day 1로 넘어가고 시각은 이어짐). `useLeapYears`는 false.
- `SmartFloor(x)`: ceil(x) − x < 1e-4이면 ceil, 아니면 floor.

### 스톡
- Kerbin R 600 km, μ 3.5316e12, 자전 21,549.425 s, initialRotation 90°, KSC −0.0972°, −74.5575°
- Mun a 12,000 km, M0 1.7 rad / Minmus a 47,000 km, i 6°, LAN 78°, AoP 38°, M0 0.9 rad
- 달력 6시간/426일, 오프셋 없음

## 6. 수정할 때 지킬 것

1. **저장 데이터 호환**: localStorage 키 `kspOrbitViewer.v1`과 궤도 객체 필드(`id,name,body,ap,pe,i,O,w,color,on`; ap/pe는 해수면 고도 m)를 유지한다. 구조를 바꾸면 불러올 때 변환 코드를 넣는다.
2. **새 행성계 프리셋**은 `PRESETS`에 `{label,K,moons,ksc,kron}` 형태로 추가하고 `#sys` `<select>`에 옵션을 넣는다. 값은 반드시 해당 모드의 cfg 파일에서 가져오고 출처를 주석에 적는다. 기억에 의존해 수치를 넣지 않는다.
3. UI 문구는 한국어. 계약창 값(m, 쉼표 포함)을 그대로 붙여 넣을 수 있어야 한다(`num()`).
4. 스크립트는 `<body>` 맨 끝 `{ }` 블록 하나. 사용 전에 선언하고, 사용자 입력 문자열은 `esc()`로 이스케이프한다.
5. 라이트/다크 테마 모두 확인(`PAL`, CSS `light-dark()`). 캔버스 색은 JS 팔레트에서 가져온다(커스텀 속성은 canvas에서 해석되지 않음).
6. 모바일(폭 820px 이하)에서는 캔버스가 위, 패널이 아래로 쌓인다.

## 7. 점검 방법

```bash
# 문법 점검 (Node만 있으면 됨)
python3 -c "import re;s=open('index.html',encoding='utf-8').read();open('/tmp/a.js','w',encoding='utf-8').write(re.findall(r'<script>(.*?)</script>',s,re.S)[-1])" && node --check /tmp/a.js

# 브라우저 점검 (pip install playwright && python -m playwright install chromium)
python3 tests/smoke.py
```

`tests/smoke.py`가 확인하는 것: 페이지 오류 없음, JNSQ 1x 기본값에서 UT 0 → `Y1 D1 03:00:00`, 날짜 → UT → 날짜 왕복 일치, Mun 거리 36,200~36,570 km 범위, 스크린숏 저장(`tests/out.png`).

수치를 바꿨다면 Mun/Minmus 공전 주기를 직접 계산해 5절 표와 맞는지 확인한다.

## 8. 배포

- GitHub Pages: 저장소를 공개로 전환 → Settings → Pages → Source "Deploy from a branch" → `main` / `/ (root)`.
- 주소: `https://scookie35491.github.io/ksp-orbit-viewer/`
- `main`에 push하면 1~2분 뒤 자동 반영.

## 9. 다음에 해볼 만한 것 (사용자가 원할 때만)

- 게임 화면과 대조해 KSC/발사 창 각도 검증, 어긋나면 4절 보정값 조정
- LKO 위성에서 Mun/Minmus 전이 위상각·출발 시각 계산
- 특정 시각의 미션 궤도 위 위성 위치 표시(평균근점이각 입력)
- 프리셋 추가(다른 리스케일, Principia 미지원 명시)
