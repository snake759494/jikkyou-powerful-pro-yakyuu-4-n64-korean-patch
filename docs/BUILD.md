# 빌드 방법

글꼴 파일과 원본 ROM, 에뮬레이터 코어는 저장소에 없으므로 아래처럼 준비합니다. (Windows, Git Bash 기준)

## 준비
폴더 하나(예: `game/`)를 만들고 그 안의 `work/`에 이 저장소를 둡니다.
- Python 3.11 이상, Pillow, NumPy (검사 도구 일부는 Capstone)
- `work/data/orig.z64` — 원본 `Jikkyou Powerful Pro Yakyuu 4 (Japan) (Rev 1).z64`(README의 해시와 일치)
- `work/fonts/` — `Galmuri7.ttf`, `Galmuri9.ttf`, `Galmuri11.ttf`, `Galmuri11-Bold.ttf`, `Galmuri11-Condensed.ttf`, `Galmuri14.ttf`
- `game/` — 나눔스퀘어 네오 `NanumSquareNeo-aLt·bRg·cBd·dEb·eHv.ttf`
- 빈 폴더 `work/out/`
- (화면 검사용) `work/tools/libretro/parallel_n64_libretro.dll` — libretro용 parallel_n64 코어, 빈 폴더 `work/shots/`

## 순서
`work/`에서 차례로 실행합니다.
1. `./p tools/klz.py` — 원본 그림 파일 풀기 → `data/f/`
2. `./p tools/ext0.py`, `./p tools/ext1.py` — 원본 문자열 자리 찾기
3. `./p tools/build.py` → `out/ko.z64`의 MD5가 README의 결과 ROM과 같아야 합니다.
4. 차분 파일: `xdelta3 -e -0 -f -s 원본.z64 out/ko.z64 Jikkyou_Powerful_Pro_Yakyuu_4_N64_KO_v1.0.xdelta`

글꼴 판이나 Pillow 판이 다르면 글자 모양이 조금 달라져 MD5가 다를 수 있습니다.

## 파일
- `tr/ko/*.txt` — 석세스 대본, `tr/str.txt` — 메뉴·안내 문구, `tr/names.txt` — 선수 이름
- `meta/units.json` — 원문 해시와 번역 번호, `meta/pal.json` — 그림별 색 순서
- `tools/gfx.py`, `gfxd.py` — 그림 글자 도구와 내용, `sign.py`, `signd.py` — 간판, `bg54.py`, `bg54d.py` — 배경 그림
- `tools/engine.py`, `keys.py`, `masm.py` — 글자 출력 엔진, 조합형 자판, MIPS 어셈블러
- `tools/codec.py`, `font.py`, `kfont.py` — 글자 번호와 글꼴
- `tools/klz.py`, `script.py`, `units.py`, `unit.py`, `spr.py`, `live.py` — 압축, 대본, 그림 자료 읽기
- `tools/emu.py`, `play.py`, `auto.py`, `phase.py`, `zc.py`, `*.sh` — 화면 없는 에뮬레이터 검사 도구
