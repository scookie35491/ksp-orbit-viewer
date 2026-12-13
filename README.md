# KSP 궤도 뷰어 (v0.5.0)

Kerbal Space Program의 항성계를 3D 와이어프레임으로 보여주는 웹 도구입니다. 화면 오른쪽 위의 국기 메뉴에서 **한국어 / English** 를 고를 수 있습니다.

| 행성계 | 범위 | 기본 달력 |
|---|---|---|
| JNSQ 1x (스톡 스케일) — 기본값 | Kerbol 계 전체 (Rescale_1X) | Kronometer |
| JNSQ 기본 (2.7x) | Kerbol 계 전체 | Kronometer |
| 스톡 | Kerbol 계 전체 | Kerbin |
| 스톡 + OPM + MPE | 스톡 + Outer Planets Mod + Minor Planets Expansion | Kerbin |
| RSS (실제 태양계) | Real Solar System | 실제 날짜 (1951-01-01 시작) |

- 게임 내 날짜를 넣으면 그 시각의 모든 행성·위성 위치를 케플러 궤도로 계산해 보여 줍니다.
- 계약 미션의 Ap·Pe 고도, 경사각, LAN, AoP를 넣으면 어느 천체 주위든 목표 궤도를 그립니다. 모행성(Kerbin/Earth) 궤도는 다음 발사 창과 방위각도 알려 줍니다.
- 위쪽 버튼으로 항성계 전체 / 모행성 계 / 모행성 보기를 바꾸고, 목록에서 아무 천체나 골라 볼 수 있습니다.
- 드래그로 회전, 휠·핀치로 확대·축소.

## 변경 이력

- **v0.5.0** — 지속 점화(저추력) 모드: 추력·질량·Isp(·연료)를 넣으면 탈출 나선 → 전이 나선 → 포획 나선을 수치 적분(RK4)해 Δv, 점화·전체 시간, 연료 소모, 최종 질량, 출발 창을 계산하고 지도에 궤적을 그림. 포획 점화 선택을 버튼으로 변경
- **v0.4.1** — 행성 간 전이를 실제 거리로 계산: 출발 시 출발 행성 거리와 도착 시 목표의 실제 거리(반복 계산), 목표가 도착점에 오도록 창 탐색. 이심·경사 궤도(Moho, Dres, Eeloo)에서 전이 궤도가 목표를 비껴가던 문제 수정. 타원 출발 궤도는 근점 점화로 계산
- **v0.4.0** — 전이 궤적 3구간: 전이 궤도, 목표 영향권 안 접근 쌍곡선(+포획 원궤도), 포획 점화를 끄면 플라이바이 후 이탈 궤적과 모천체 기준 궤도(Pe·Ap). 다음 전이 창 탐색을 구간 탐색+이분법으로 바꿔 안정화
- **v0.3.2** — 확대 시 렉 수정: 화면보다 훨씬 커진 점선(대기·SOI 원, 전이 궤도 등)을 화면 영역에서 잘라 그림
- **v0.3.1** — 최적화: 궤도선 균등 점 캐시, 구 와이어프레임 세밀도를 화면 크기에 맞춤, 불투명 캔버스. 국기를 이미지로 교체, 입력 자동완성 끔
- **v0.3.0** — 기동(호만 전이) 모드: 내 궤도에서 다른 궤도·위성·행성으로 가는 Δv(출발·포획), 전이 시간, 위상각, 다음 전이 창, 탈출 각도·v∞, 궤도면 차이 경고, 지도에 전이 궤도 표시
- **v0.2.2** — RSS를 황도면 기준으로 표시(공전면 수평, 자전축 23.4° 기울어짐), 확대 시 화면을 가로지르는 다른 천체 궤도선 숨김
- **v0.2.1** — 먼 궤도의 궤도선이 천체 중심에서 어긋나던 문제 수정, 천체 색을 게임 색으로 변경, 렌더링 최적화(멀거나 화면 밖 천체 숨김, 재생·드래그 중 해상도 조절)
- **v0.2.0** — 한국어/영어 전환(국기 메뉴), 항성계 전체 표시, 스톡 전체·OPM+MPE·RSS 프리셋 추가, JNSQ도 전체 행성계로 확장, RSS 실제 날짜 달력
- **v0.1.0** — Kerbin–Mun–Minmus 계 (JNSQ 1x / JNSQ 2.7x / 스톡), 미션 궤도, KSC 발사 창

## 열기

`index.html` 을 브라우저로 열면 됩니다. 설치나 빌드는 필요 없습니다.

## 웹 주소로 쓰기 (GitHub Pages)

1. 저장소 **Settings → General → Danger Zone → Change visibility** 에서 Public 으로 바꿉니다. (무료 계정은 공개 저장소만 Pages 가능)
2. **Settings → Pages** 에서 Source를 **Deploy from a branch**, Branch를 **main** / **/(root)** 로 저장합니다.
3. 1~2분 뒤 `https://scookie35491.github.io/ksp-orbit-viewer/` 에서 열립니다.

## Claude Code에서 이어서 작업하기

**웹(claude.ai/code)에서:** 새 세션을 열 때 저장소로 `scookie35491/ksp-orbit-viewer` 를 고르고 하고 싶은 작업을 적습니다.

**내 컴퓨터 터미널에서:**

```bash
git clone https://github.com/scookie35491/ksp-orbit-viewer.git
cd ksp-orbit-viewer
claude
```

Claude Code는 시작할 때 `CLAUDE.md` 를 읽고 프로젝트 구조, 좌표계, JNSQ 수치 출처, 점검 방법을 파악합니다. 첫 요청 예시:

- "CLAUDE.md 읽고 현재 상태 요약해 줘"
- "LKO에서 Mun으로 가는 전이 위상각과 출발 시각 계산 기능을 추가해 줘"
- "수정한 뒤 tests/smoke.py 돌려서 확인하고 main에 커밋·푸시해 줘"

## 수치 출처

- JNSQ: https://github.com/Galileo88/JNSQ (`JNSQ_Bodies/*.cfg`, `Optional Mods/JNSQ_Rescale/Rescale_1X`, `JNSQ_Configs/OffsetTime.cfg`, `Kronometer.cfg`)
- 스톡: https://github.com/alexmoon/ksp (`src/celestialbodies.coffee`, 질량·반지름·궤도 요소)
- OPM: https://github.com/Poodmund/Outer-Planets-Mod (`GameData/OPM/KopernicusConfigs`)
- MPE: https://github.com/ExosLab/Minor-Planets-Expansion (`Gamedata/MPE/KopConfigs`, OPM과 함께 쓸 때 궤도를 바꾸는 `Patches/PlanetMods/MPE_OPM.cfg`)
- RSS: https://github.com/KSP-RO/RealSolarSystem (`RSSKopernicus/*`, `RSSKopernicusSettings.cfg` 의 Epoch, `Earth.cfg` 의 SpaceCenter)
- Kronometer 날짜 계산: https://github.com/linuxgurugamer/Kronometer (`src/ClockFormatter.cs`)

`tools/gen_systems.py` 가 위 cfg 파일에서 표를 다시 만듭니다(사용법은 파일 머리말).

KSC 위치와 발사 창은 계산값이며 게임 화면과 직접 대조하지는 않았습니다. Principia는 지원하지 않습니다. RSS의 근일점 세차 같은 장기 섭동도 반영하지 않습니다(게임도 고정 케플러 궤도).
