# CLAUDE.md — KSP 궤도 뷰어 작업 지침

이 파일은 Claude Code가 이 저장소에서 이어서 작업할 때 읽는 지침이다. 사용자(Scookie)와는 **한국어**로 대화한다.

## 1. 프로젝트 개요

Kerbal Space Program(KSP)의 항성계를 3D 와이어프레임으로 보여주는 브라우저용 단일 페이지 도구. 현재 **v0.5.0** (`VERSION` 상수, README 변경 이력).

- 행성계 프리셋: JNSQ 1x(기본), JNSQ 2.7x, 스톡, 스톡+OPM+MPE, RSS. 모두 항성 아래 전체 천체 트리를 갖는다.
- 게임 내 날짜(Year/Day/시:분:초)를 입력하면 그 시각의 모든 천체 위치를 케플러 궤도로 계산해 그린다.
- 커리어 계약의 궤도 요소(Ap·Pe 고도, 경사각 i, 승교점 경도 LAN, 근점 편각 AoP)를 입력하면 목표 궤도를 아무 천체 주위에나 그린다.
- 모행성(`HOME`: Kerbin 또는 Earth) 궤도의 경우 KSC가 목표 궤도면 아래를 지나는 "발사 창" 시각과 발사 방위각을 계산한다.
- UI는 한국어/영어 두 언어(오른쪽 위 국기 메뉴).
- 사용자는 **JNSQ 1x (스톡 스케일, Rescale_1X)** 를 플레이 중이며 이것이 기본 프리셋이다. Principia는 쓰지 않는다고 가정한다.

## 2. 파일 구조

```
index.html     전부 여기에 있다 (HTML + CSS + JS, 빌드 없음, 외부 라이브러리 없음)
.nojekyll      GitHub Pages가 Jekyll 처리를 하지 않게 하는 빈 파일
tests/smoke.py Playwright 헤드리스 점검 스크립트
tools/         cfg → 천체 표 생성기 (gen_systems.py, kop.py). 페이지 실행에는 필요 없음
README.md      사용자용 설명
CLAUDE.md      이 파일
```

**원칙: 단일 파일, 의존성 없음을 유지한다.** 외부 로드는 Google Fonts(Inter, Space Grotesk) 하나뿐이고 없어도 동작해야 한다. 3D는 three.js 없이 Canvas 2D에 직접 원근 투영한다.

## 3. index.html 안의 구조 (스크립트는 `{ }` 블록 하나)

| 영역 | 주요 이름 | 역할 |
|---|---|---|
| 다국어 | `I18N.{ko,en}`, `tr(key,...)`, `LANG`, `applyLang`, `FLAGS` | 정적 문구는 `data-i`/`data-iph`/`data-ia` 속성, 동적 문구는 `tr()` |
| 행성계 데이터 | `R_JNSQ1`, `R_JNSQ`, `R_STOCK`, `R_OPMMPE`, `R_RSS`, `PRESETS`, `HOMEROT`, `usePreset(k)` | 천체 행 `[이름,부모,R,μ,a,e,i,LAN,AoP,M0(rad),epoch,대기상한,SOI,색]` (항성은 `[이름,null,R,μ,색]`). `usePreset`가 전역 `BODY`, `ORDER`, `ROOT`, `HOME`, `KSC`, `PRE`, `CAL.kron`을 바꾼다 |
| 궤도역학 | `basis`, `perif`, `perE`, `m2nu`, `nu2M`, `relState`, `bodyPos`, `elOf` | 궤도 요소 → 관성 좌표. `bodyPos`는 부모 위치를 재귀로 더하고 시각별로 캐시 |
| Kerbin 자전·KSC | `rotDeg`, `kscPos`, `launchWins` | KSC 관성 위치, 발사 창(궤도면 통과 시각 이분법 탐색) |
| 날짜 | `CAL`, `split`, `joinDate`, `sfloor`, `fmtDate`, `fmtDur` | UT ↔ 게임 날짜 (Kronometer 방식 포함) |
| 상태·저장 | `S`, `KEY='kspOrbitViewer.v1'`, `save()` | localStorage에 시간·프리셋·달력·궤도 목록 저장 |
| UI | `syncInputs`, `setT`, `readInputs`, `renderList`, `updateWins`, `updateDyn`, `sysNote`, `buildFbar`, `setFocus` | 입력창·목록·읽기값. 초점은 천체 이름 또는 `'sys'`(모행성 계) |
| 렌더 | `setCam`, `toCam`, `scr`, `proj`, `pxAt`, `offscreen`, `orbitPts`, `pline`, `seg`, `sphere`, `ring`, `col`, `draw` | 원근 투영, 근평면 클리핑, 와이어프레임. 아래 '렌더링 규칙' 참고 |
| 기동(호만) | `S.man={from,to,alt,show,cap}`, `hoh`, `arrival`, `drawFly`, `capture`, `defAlt`, `manTargets`, `renderMan`, `phaseAt`, `computeMan`, `updateMan`, `transferPts`, `drawMan` | 출발 궤도(미션 궤도) → 목표. 종류: `orb`(같은 천체의 다른 궤도), `moon`(모천체의 위성, 위상각만), `sib`(모천체와 같은 부모를 도는 천체, 패치드 코닉: v∞·탈출각·다음 창). 모두 원궤도·동일 평면 가정, 평면 차이 0.5° 넘으면 경고. `arrival`: 도착 v∞(원궤도 목표 속도 기준)로 순행 쌍곡선(근점 = R+도착 고도)을 만들고, 포획 궤도 또는 영향권 이탈 상태벡터 → 모천체 기준 궤도를 계산. 영향권 안 구간은 목표의 **현재** 위치에 붙여 그리고, 플라이바이 후 궤도는 도착 시점 기준 모천체 좌표로 그린다. 다음 창은 위상 오차를 1/240 회합주기 간격으로 훑은 뒤 이분법. `sib`는 `geo(td)`로 r1=출발 행성 실제 거리, r2=도착 시 목표 실제 거리(전이 시간과 반복 수렴)를 쓰고, 창 조건은 '도착 시 목표가 출발점 반대편(출발 행성 궤도면에 투영)'. 전이 호는 출발 궤도면에 그리되 목표의 면외 성분(`zoff`)을 (1−cos f)/2로 섞어 끝점이 정확히 목표에 닿게 한다. 점검: 모든 행성에서 호 끝과 목표 위치 차이 0 km |
| 지속 점화 | `S.man.mode('h'/'lt'),F,M,I,P`(kN·t·s·t 문자열), `spiral`, `computeLT`, `updateLT`, `drawLT`, `LTC`(입력 키 캐시), `rotW` | `spiral(mu,r0,lim,F,m0,mdot,dir,mMin,rMin)`: 2D RK4, 추력은 속도 방향(dir ±1). `lim==='esc'`는 E≥0까지. 반지름 목표는 ①먼 쪽 궤도 끝(ra/rp)이 lim에 닿을 때까지 점화 ②그 궤도 끝(vr 부호 변화)까지 관성 비행 ③원궤도화 점화(e>0.05면 궤도 끝 ±60°에서만, rp≥0.995·lim 또는 ra≤1.005·lim에서 종료). 강한 추력이면 호만, 약하면 Edelbaum |v1−v2|에 수렴(점검: Kerbin→Duna 1,752~1,914 m/s, 호만 1,744·Edelbaum 1,764). 행성 간: 탈출 나선(출발 궤도→E≥0) + 태양 기준 전이(r1=출발 행성 실제 거리, r2=도착 시 목표 실제 거리 3회 갱신) + 포획 나선(포획 궤도에서의 탈출 나선을 뒤집은 근사, 질량은 로켓 방정식). 창은 호만과 같은 훑기+이분법. 매 틱 재계산하지 않고 입력이 바뀔 때만 |
| 입력·루프 | pointer/wheel 핸들러, `frame` | 드래그 회전, 휠·핀치 확대, `dirty` 플래그로 필요할 때만 다시 그림 |

### 렌더링 규칙 (v0.2.2)
- **궤도선 정밀도**: 궤도는 이심근점이각 E로 균등 160점 + 천체 현재 위치 주변을 1.6배씩 좁혀 가며(최소 1e-7 rad) 촘촘히 찍는다(`orbitPts`, `DENSE`). 균등 분할만 쓰면 큰 궤도의 현 오차가 천체 반지름보다 커져(JNSQ 1x Kerbin 공전궤도에서 약 1,200 km) 확대했을 때 궤도선이 천체 중심을 비껴간다.
- **표시 좌표계 `FR`**: 계산(`relState`, 발사 창, 읽기값)은 모행성 적도 좌표 그대로. 그릴 때만 `xf()`/`xfB()`로 돌린다(`bodyPos`, `b.BD`, 미션 궤도, KSC, 구의 위도선·극). 보통은 항등이고, `PRESETS.rss.ecliptic`이면 Earth 공전면 법선을 +Z, 춘분점 방향을 +X로 둔다 → 공전면은 수평, 모든 천체 자전축(KSP에서는 전부 지구와 평행)이 약 23.4° 기울어 보인다.
- **확대 시 궤도선 정리**: `a / cam.dist`가 15 이상이면 흐려지기 시작해 45 이상이면 숨긴다(화면을 가로지르는 직선이 될 뿐이라서). 초점 천체 자신의 궤도는 최소 0.35 불투명도로 남긴다.
- **숨김**: 부모 위치에서 궤도 반지름이 화면상 `HIDE_PX`(5px) 미만이면 그 천체와 위성을 모두 생략. 궤도 전체가 화면 밖이면(`offscreen`) 생략. 라벨은 궤도가 30px 이상일 때만. 선분은 `clipS`로 화면(+40px)에 맞춰 자른다. 큰 원(`ring`)도 화면에 보이는 호만 선분으로 그린다. 확대 시 화면보다 수십 배 큰 점선을 그대로 그리면 래스터 비용이 3배 이상 늘어 30fps로 떨어졌다(v0.3.2에서 수정).
- **캐시**: 궤도의 균등 160점은 기저 객체(`b.BD`)별 `gridC`(WeakMap)에 저장하고 천체 주변 촘촘한 점만 매 프레임 계산. 구는 화면 반지름에 따라 원당 24/40/72분할. 캔버스는 `alpha:false`.
- **해상도**: 정지 중 `min(devicePixelRatio,2)`, 재생·드래그 중 1. 고해상도 캔버스 채우기가 가장 큰 비용이다.
- 캔버스 크기는 ResizeObserver(`VW`,`VH`)로 받는다(패널 innerHTML 갱신 직후 clientWidth를 읽으면 강제 레이아웃). 테마는 `DARK`에 캐시, 숫자 포맷은 `nf()`로 Intl 객체 재사용. 재생 중 패널 갱신은 400ms 간격.
- **색**: 행의 게임 색을 HSL 밝기만 보정해 쓴다(다크 ≥ 60%, 라이트 ≤ 42%, `col`). 모드 천체는 cfg `Orbit { color }`(맵 뷰 색), 스톡 천체는 cfg가 없어 github.com/meyerweb/ksp-resonant-orbit-data `systems.js`("게임 내 외형 기준") 값. JNSQ 항성은 cfg에 색이 없어 스톡 Kerbol 색.

## 4. 좌표계와 규약 (바꾸지 말 것)

- 관성 좌표: **+X = 기준 방향**(KSP Solar Prime Vector), **+Z = 북극(Kerbin 자전축)**, 오른손 좌표계. 공전·자전 모두 +Z에서 내려다볼 때 반시계(순행).
- 궤도 회전: `R3(LAN)·R1(i)·R3(AoP)`. 모든 천체의 적도가 Kerbin 적도와 평행하므로 Mun/Minmus 주위 궤도도 같은 축을 쓰고 중심만 위성 위치로 옮긴다.
- 천체 위치: `M = M0 + n·(UT − epoch)`, `n = sqrt(μ_부모 / a³)`. 위치는 항성(원점)부터 부모 위치를 더해 구한다.
- 기준면은 모행성 적도(RSS는 화면만 황도 기준, 위 '표시 좌표계' 참고). KSP는 모든 자전축이 같으므로 cfg의 경사각이 곧 이 좌표계 값이다. RSS의 cfg 궤도 요소도 B1950 지구 평균 적도 기준이라 그대로 쓴다(그래서 RSS 행성 궤도는 그리드에서 약 23° 기울어 보이는 게 맞다).
- Kopernicus의 `meanAnomalyAtEpoch`는 라디안, `meanAnomalyAtEpochD`는 도. MPE처럼 라디안 칸에 큰 값이 있어도 게임과 같게 라디안으로 읽는다.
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

JNSQ 전체 천체(Moho~Nara, 위성 포함)는 같은 방식으로 `tools/gen_systems.py`가 cfg와 Rescale_1X 패치(`*=`, `/=`, `:NEEDS[!Principia]`)를 적용해 만든다. cfg 이름 `Jool2`는 게임 표시 이름 Jool로 바꾼다. Grannus는 GEP 모드 소속이라 넣지 않았다.

### 스톡 (출처: github.com/alexmoon/ksp `src/celestialbodies.coffee`)
- μ = 6.674e-11 × 질량. Kerbin R 600 km, μ ≈ 3.5316e12, 자전 21,549.425 s(항성일), initialRotation 90°, KSC −0.0972°, −74.5575°
- Mun a 12,000 km, M0 1.7 rad / Minmus a 47,000 km, i 6°, LAN 78°, AoP 38°, M0 0.9 rad
- 달력 6시간/426일, 오프셋 없음

### OPM + MPE
- OPM (github.com/Poodmund/Outer-Planets-Mod `GameData/OPM/KopernicusConfigs`): Sarnus, Urlum, Neidon, Plock와 위성. **Eeloo는 Sarnus 위성이 된다**(a 19,105,978 m).
- MPE (github.com/ExosLab/Minor-Planets-Expansion `Gamedata/MPE/KopConfigs`): Edas, Vant, Zore, Lint-Mikey, Geito, Crokslev, Havous, Mracksis, Ervo, Soden과 위성. OPM이 있으면 `Patches/PlanetMods/MPE_OPM.cfg`가 Crokslev·Ervo·Havous·Mracksis·Soden 궤도를 바꾼다(적용됨). ModuleManager의 `@key`는 없는 키를 만들지 않으므로 Crokslev은 원래의 `meanAnomalyAtEpochD`를 유지한다.
- Kerbin·KSC·달력은 스톡과 같다.

### RSS (github.com/KSP-RO/RealSolarSystem `GameData/RealSolarSystem/RSSKopernicus`)
- cfg 이름 Kerbin → Earth(`cbNameLater`), μ는 `gravParameter`. 소행성(Asteroids.cfg)·Oblate 패치는 제외.
- 전역 `Epoch = -31542641.784` s (RSSKopernicusSettings.cfg), UT 0 = 1951-01-01 00:00 TAI → 달력 `real`.
- Earth: R 6,371 km, 자전 86,164.098903691 s, initialRotation 100.1833°, 대기 140 km, KSC(SpaceCenter) 28.608389°, −80.604333°.
- 점검: UT 20,016,169 s에 달 거리 약 398,364 km (356k~407k 범위).

## 6. 수정할 때 지킬 것

1. **저장 데이터 호환**: localStorage 키 `kspOrbitViewer.v1`과 궤도 객체 필드(`id,name,body,ap,pe,i,O,w,color,on`; ap/pe는 해수면 고도 m)를 유지한다. 구조를 바꾸면 불러올 때 변환 코드를 넣는다.
2. **새 행성계 프리셋**: `tools/gen_systems.py`에 cfg 읽기를 추가해 `R_*` 표를 만들고, `PRESETS`에 `{name:{ko,en},rows,root,home,ksc,kronOff?,real?,src}`, `HOMEROT`에 `{rot,initRot}`, `SYS_ORDER`에 키를 넣는다. 값은 반드시 해당 모드의 cfg 파일에서 가져오고 출처(저장소·커밋)를 주석에 적는다. 기억에 의존해 수치를 넣지 않는다.
3. UI 문구는 `I18N.ko`와 `I18N.en`에 **둘 다** 넣는다. 계약창 값(m, 쉼표 포함)을 그대로 붙여 넣을 수 있어야 한다(`num()`). 천체 이름은 번역하지 않는다(항성만 `PRE.root`로 표시).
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

`tests/smoke.py`가 확인하는 것: 페이지 오류 없음, JNSQ 1x 기본값에서 UT 0 → `Y1 D1 03:00:00`, 날짜 → UT → 날짜 왕복 일치, Mun 거리 36,200~36,570 km 범위, 모든 프리셋 로드(천체 10개 이상), RSS 기본 달력 `real`과 달 거리 범위, 영어 전환, 스크린숏 저장(`tests/out*.png`). 테스트는 `locale=ko-KR`로 연다(첫 방문 언어는 브라우저 언어를 따른다). 기본 Playwright 브라우저가 없으면 `/opt/pw-browsers/chromium`으로 다시 시도한다.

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
- 행성 간 전이 창(포크찹) 계산
