# KSP 궤도 뷰어 · Kerbin 계

Kerbal Space Program의 Kerbin–Mun–Minmus 계를 3D 와이어프레임으로 보여주는 웹 도구입니다. 기본값은 **JNSQ 1x (스톡 스케일)** 이고, JNSQ 기본(2.7x)과 스톡도 고를 수 있습니다.

- 게임 내 날짜를 넣으면 그 시각의 Mun·Minmus 위치를 계산해 보여 줍니다 (JNSQ는 Kronometer 달력 기준).
- 계약 미션의 Ap·Pe 고도, 경사각, LAN, AoP를 넣으면 목표 궤도를 그리고, Kerbin 궤도는 다음 발사 창과 방위각도 알려 줍니다.
- 드래그로 회전, 휠·핀치로 확대·축소.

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
- Kronometer 날짜 계산: https://github.com/linuxgurugamer/Kronometer (`src/ClockFormatter.cs`)

KSC 위치와 발사 창은 계산값이며 게임 화면과 직접 대조하지는 않았습니다. Principia는 지원하지 않습니다.
