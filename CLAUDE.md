# bakerydemo 현대화 — 2022 원본을 Wagtail 8.1 · Django 6 · Python 3.12로

Wagtail 공식 예제 사이트(2022-04-11, 태그 `legacy-start`)를 유저가 쓰는 기능은 그대로 둔 채 현행 판으로 올린다. 답과 보고는 한국어로 쓴다.

## 목표

- 판: Wagtail 8.1.x · Django 6.1.x · Python 3.12(키트 `..\.tools\python\cpython-3.12.16-*`). 근거와 결정은 `notes/gap.md` 「목표 판의 결정」.
- 그대로 둘 것: `notes/request.md`의 유지할 기능과 `notes/keep.md`의 체크리스트(한 줄 = 기능 하나 = 테스트 하나). 범위는 유저 화면과 `/api/v2/`. 관리 화면(`/admin/`)은 기동만 되면 된다.
- 풀 문제: `notes/problems.md`(P1 ~ P8). 완료 기준: `harness/CONTRACT.md`.

## 실행 명령

가상환경은 활성화하지 않고 Python을 경로로 부른다. 명령은 이 저장소 맨 위(`bakerydemo`)에서, 한 줄에 하나씩 친다(`;` · `&&` · `cd …&&`를 붙이지 않는다).

| 하는 일 | 원본(2022) — `.venv` | 목표 — `.venv312` |
|---|---|---|
| Python | `.\.venv\Scripts\python.exe` (3.10.22) | `.\.venv312\Scripts\python.exe` (3.12.16) |
| 서버 | `.\.venv\Scripts\python.exe manage.py runserver 8040` | `.\.venv312\Scripts\python.exe manage.py runserver 8041` |
| 기능 중심 테스트 | `.\.venv\Scripts\python.exe manage.py test tests` | `.\.venv312\Scripts\python.exe manage.py test tests` |
| 경고까지 보며 테스트 | — | `.\.venv312\Scripts\python.exe -Wa manage.py test tests` |
| Django 점검 | `.\.venv\Scripts\python.exe manage.py check` | `.\.venv312\Scripts\python.exe manage.py check` |
| 빠진 마이그레이션 | — | `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run` |
| 설치된 판 | `py -3.12 ..\setup\kituv.py pip list -p .venv` | `.\.venv312\Scripts\python.exe -m pip list` |

- Git Bash에서는 `.venv312/Scripts/python.exe`처럼 `/`로 쓴다.
- 서버는 한 번에 하나만 켠다. 가상환경에 설치하기 전과 DB를 복사 · 되돌리기 전에는 서버를 끈다(Windows는 쓰는 파일이 잠긴다).
- 실제 DB는 `bakerydemodb`(git이 무시한다). 테스트는 Django가 만드는 별도 테스트 DB를 쓰고, 예제 데이터는 앱의 `load_initial_data`로 넣는다 — 실제 DB와 `bakerydemo/media/`는 바꾸지 않는다.
- 기대값 기록(`BAKERY_CAPTURE_EXPECTED=1`)은 원본 `.venv`(Wagtail 2.16)에서만 돌고, 4부 「기능 고정」에서 한 번만 쓴다. 다시 쓰지 않는다.

## 폴더 규칙

| 폴더 · 파일 | 역할 | Claude가 해도 되는 일 |
|---|---|---|
| `notes/` | 요청 · 체크리스트 · 차이 분석 · 문제 · 판단(`decisions.md`) · 보고(`report.md`) | 묻지 않고 쓴다 |
| `tests/expected/` | 2022 원본이 실제로 낸 출력(기대값) | **고치지 않는다**(권한 파일이 막는다). 원본 동작과 다른 결과를 받아들일지는 사람이 정한다 |
| `tests/*.py` | 기능 중심 테스트 | 「기능 고정」 단계에서 feature-tests 스킬로만 쓴다. 기준점 태그 `tests-fixed` 뒤로는 고치지 않는다 |
| `harness/` | 검증 기준 `CONTRACT.md` | 사람이 승인한 뒤 고친다 |
| `requirements/` · `.claude/` | 의존성 · 하네스(권한 · 스킬) | 고칠 때마다 묻는다 |
| `bakerydemo/` | 앱 코드 · 템플릿 · 정적 파일 · 마이그레이션 · 예제 데이터 | 판 올리기에 필요한 곳만 고친다(고칠 때 묻는다) |
| `.venv/` · `legacy-start` 태그 · `..\setup\` | 원본 가상환경 · 기준점 · 키트 셋업 | **바꾸지 않는다**. `.venv`에 설치하지 않는다 |
| `bakerydemodb` | 실제 DB | 테스트가 다 통과하고 사람이 「실제 DB 올리기」를 맡길 때만, 백업(`..\bakerydemodb.before`) 뒤에 바꾼다 |

## 공통 규칙

- 목표 판으로 한 번에 올린다(새 가상환경 `.venv312`). 실패가 많아 원인을 가릴 수 없으면 멈추고 묻는다 — 기준점으로 돌아가 판을 나눠 올릴지는 사람이 정한다.
- 테스트가 실패하면 테스트와 기대값은 그대로 두고 앱 코드를 고친다. 테스트나 기대값이 틀려 보이면 고치지 말고 멈춰서 근거와 함께 묻는다.
- 새 판이 원본의 동작(버그 포함)을 바꾸면 원본을 재현하는 쪽으로 고친다. 재현하지 않으려면 사람이 정하고 `notes/decisions.md`에 한 줄로 적는다.
- 테스트를 통과시키려고 테스트 데이터의 값에 맞춘 분기나 상수를 넣지 않는다.
- 판 올리기와 관계없는 정리(서식 · 이름 바꾸기 · 리팩터링)는 하지 않는다.
- 내가 정하지 않은 판단(지원 중단 경고를 남길지, 동작 차이를 받아들일지)은 `notes/decisions.md`에 까닭과 함께 한 줄씩 남기고 보고에서 묻는다.
- 커밋 · 태그 · push · `git reset --hard` · `git clean`은 사람이 한다. 커밋할 때가 되면 멈추고 알린다.
- 이 저장소 밖(`..\setup\` · `..\.tools\` · 다른 실습 폴더)은 읽기만 한다. 예외: 실제 DB 백업 `..\bakerydemodb.before`.

## 보고 틀

1. 결론 한 줄
2. 표 하나: 항목 | 결과 | 근거(파일:줄 또는 실행한 명령과 출력의 요약 줄)
3. 사람이 판단할 것: 1 ~ 3줄과, 마음에 들지 않을 때 다시 요청하는 말 한 줄

- 테스트 결과는 명령 출력의 마지막 줄(`Ran N tests …` · `OK` · `FAILED (…)`)을 그대로 붙인다. 기능은 `notes/keep.md`의 말과 테스트 번호(K01 …)로 말한다.
- 직접 확인하지 못한 것은 「추측」이라고 쓴다.

## 이름 규칙

- 테스트: `tests/test_features.py`. 테스트 이름은 `harness/CONTRACT.md` 「지킬 기능」 표의 번호로 시작한다(`test_k01_…`). 테스트 바로 위 주석 한 줄에 `notes/keep.md`의 기능 이름을 적는다.
- 기대값: `tests/expected/k01_menu.json`처럼 번호 + 짧은 이름.
- 기록: `notes/decisions.md`(판단) · `notes/report.md`(전후 비교 보고) · `notes/analysis-<주제>.md`(원인 분석).
