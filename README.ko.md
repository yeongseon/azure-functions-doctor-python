# Azure Functions Doctor

[![PyPI](https://img.shields.io/pypi/v/azure-functions-doctor.svg)](https://pypi.org/project/azure-functions-doctor/)
[![Downloads](https://static.pepy.tech/badge/azure-functions-doctor/month)](https://pepy.tech/project/azure-functions-doctor)
[![Python Version](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13%20%7C%203.14-blue)](https://pypi.org/project/azure-functions-doctor/)
[![CI](https://github.com/yeongseon/azure-functions-doctor-python/actions/workflows/ci-test.yml/badge.svg)](https://github.com/yeongseon/azure-functions-doctor-python/actions/workflows/ci-test.yml)
[![Release](https://github.com/yeongseon/azure-functions-doctor-python/actions/workflows/publish-pypi.yml/badge.svg)](https://github.com/yeongseon/azure-functions-doctor-python/actions/workflows/publish-pypi.yml)
[![Security Scans](https://github.com/yeongseon/azure-functions-doctor-python/actions/workflows/security.yml/badge.svg)](https://github.com/yeongseon/azure-functions-doctor-python/actions/workflows/security.yml)
[![codecov](https://codecov.io/gh/yeongseon/azure-functions-doctor-python/branch/main/graph/badge.svg)](https://codecov.io/gh/yeongseon/azure-functions-doctor-python)
[![pre-commit](https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit)](https://pre-commit.com/)
[![Docs](https://img.shields.io/badge/docs-yeongseon.dev-blue)](https://yeongseon.dev/azure-functions-python/doctor/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

다른 언어: [English](README.md) | [日本語](README.ja.md) | [简体中文](README.zh-CN.md)

> ℹ️ 이 번역은 커뮤니티가 관리하는 참고용 문서로, 최신 [English README](README.md)보다 뒤처질 수 있습니다. 정확한 최신 정보는 영어 원문을 기준으로 하세요.

Azure Functions Doctor는 **Azure Functions Python v2 프로그래밍 모델**로 구축된 프로젝트를 위한 진단 CLI 도구입니다.

이 도구는 로컬 프로젝트에서 다음과 같은 일반적인 문제들을 점검합니다:

- 지원되지 않는 Python 버전
- `host.json` 또는 `requirements.txt` 누락
- `azure-functions` 의존성 누락
- 가상 환경(virtual environments) 누락
- Azure Functions Core Tools 누락
- 불완전한 로컬 개발 환경 설정

## Why Use It

Azure Functions Python 프로젝트를 설정하려면 여러 설정 파일, 의존성, 도구가 필요합니다. 그 중 하나라도 빠지면 이해하기 어려운 런타임 오류가 발생합니다. `azure-functions-doctor`는 엄선된 규칙 집합을 기반으로 프로젝트를 점검하고, 문제가 프로덕션에 도달하기 전에 보고합니다.

## What it does

- **41개 진단 검사** — Python 버전, 의존성, `host.json`, Core Tools, Durable Functions 등
- **다양한 출력 형식** — CI 연동을 위한 table, JSON, SARIF, JUnit
- **프로필 지원** — 필요에 따라 `minimal`, `deploy`, `development`, `full` 규칙 집합 선택
- **공식 GitHub Action** — CI 게이트용 `yeongseon/azure-functions-doctor@v1`

## Scope

이 리포지토리는 데코레이터 기반의 Azure Functions Python v2 프로그래밍 모델만을 대상으로 합니다.

- 지원되는 모델: `@app.route()`와 같은 데코레이터를 사용하는 `func.FunctionApp()`
- 지원되지 않는 모델: 기존 `function.json` 기반의 Python v1 프로젝트

## Installation

PyPI에서 설치:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install azure-functions-doctor==0.23.1
```

POSIX 셸 기준입니다. 소스 설치와 개발 환경은 [기여 가이드](CONTRIBUTING.md)를 참고하세요.

## Quick Start

먼저 [실패 → 수정 → 재검사 가이드](docs/getting-started.md)를 따라 하세요.
2026년 12월 10일 Python 3.11.15의 새 가상 환경에서 PyPI 최신 게시 버전
0.23.1로 재검증했습니다. Doctor는 프로젝트 설정을 점검하며 Host를
실행하거나 임의의 런타임 장애를 자동 진단하지 않습니다.
Doctor 실행 환경은 Python `>=3.11,<3.15`이고, 분석 대상 3.10–3.14와
Azure 지원 범위는 다릅니다. Linux Consumption은 3.12까지입니다.
[최신 호환성 안내](docs/supported_versions.md)를 확인하세요.

기존 Python v2 프로젝트의 루트에서 첫 검사 실행:

```bash
azure-functions-doctor doctor --path . --profile minimal --target-python 3.12 --verbose
```

가이드의 결과를 재현하려면 가이드에서 만든 `doctor-first-run` 디렉터리로 이동한 뒤
위 명령을 실행하세요. 이 `host.json` 누락 프로젝트에서는 `2 fails, 0 warnings, 4 passed`,
`Exit code: 1`이 출력됩니다. `host.json`에 `{"version": "2.0"}`을 저장하고
같은 명령을 다시 실행하면 `0 fails, 0 warnings, 6 passed`, `Exit code: 0`입니다.
출력은 영어이며, 개수는 프로젝트와 프로필에 따라 달라집니다.
종료 코드 0은 선택한 필수 검사를 통과했다는 뜻이지 Azure 실행 성공을 보장하지 않습니다.
실제 앱 오류는 [런타임 로그와 원격 분석](docs/getting-started.md#static-diagnostics-or-azure-runtime-diagnostics)으로 조사하세요.

필수 항목만 점검하는 프로필 사용:

```bash
azure-functions-doctor doctor --profile minimal
```

CI를 위한 JSON 출력:

```bash
azure-functions-doctor doctor --format json
```

### CLI 옵션

`azure-functions-doctor`는 `doctor` 하위 명령을 생략하면 자동으로 추가합니다. 더 이상 사용되지 않는 `azure-functions` / `fdoctor` 별칭과 `python -m azure_functions_doctor.cli`는 `doctor` 하위 명령을 명시해야 합니다.

| 옵션 | 설명 |
| --- | --- |
| `--path <경로>` | 점검할 Azure Functions 앱 경로 (기본값 `.`) |
| `--profile <minimal\|deploy\|development\|full>` | 실행할 규칙 집합 |
| `--format <table\|json\|sarif\|junit>` | 출력 형식 (기본값 `table`) |
| `--output <파일>` | 결과를 파일로 저장 |
| `--summary-json <파일>` | 통과/경고/실패/건너뜀 개수 요약을 JSON으로 저장 |
| `--rules <파일>` | 사용자 정의 규칙 파일 |
| `--target-python <버전>` | 대상 Python 런타임 재정의 |
| `--deployment-mode <remote-build\|local\|local-prebuilt\|container>` | 의존성이 Azure에 전달되는 방식 (기본값 `remote-build`) |
| `--hosting-plan <linux-consumption\|flex-consumption\|premium\|dedicated>` | Python 버전 검증에 사용할 Azure 호스팅 플랜 |
| `-v`, `--verbose` | 실패한 검사에 대한 자세한 힌트 표시 |
| `--debug` | stderr로 디버그 로깅 활성화 |

프로필은 네 가지입니다: `minimal`(필수 게이트 검사), `deploy`(Azure 런타임/호스팅/배포 정합성),
`development`(로컬 개발 환경 검사), `full`(모든 규칙).

### 명령 이름과 사용 중단된 별칭

`azure-functions-doctor`가 **표준(canonical)** 명령입니다. 두 개의 레거시
콘솔 스크립트 별칭은 여전히 동작하지만 **사용 중단(deprecated)** 되었으며,
실행 시 경고를 출력합니다:

| 명령 | 상태 |
| --- | --- |
| `azure-functions-doctor` | 표준 — 이 명령을 사용하세요. |
| `azure-functions` | 사용 중단 — **v1.0.0**에서 제거 예정. |
| `fdoctor` | 사용 중단 — **v1.0.0**에서 제거 예정. |

v1.0.0 릴리스에서 별칭이 제거되기 전에 스크립트나 CI 파이프라인을
`azure-functions-doctor`로 마이그레이션하세요.

셸 스크립트, GitHub Actions, Makefile, pre-commit 훅을 다루는 단계별 예시는
[사용 중단된 별칭 마이그레이션 가이드](docs/deprecated-aliases.md)를 참고하세요.

## Demo

아래 데모는 VHS를 사용하여 [`demo/doctor-demo.tape`](demo/doctor-demo.tape)에서 생성되었습니다.
대표적인 예시 프로젝트와 의도적으로 오류를 발생시킨 복사본에 대해 실제 `azure-functions-doctor doctor` CLI를 실행하여 성공/실패 대비를 보여줍니다.

![Doctor demo](docs/assets/doctor-demo.gif)

최종 터미널 상태는 빠른 확인을 위해 정지 이미지로도 캡처되었습니다.

![Doctor final output](docs/assets/doctor-demo-final.png)

## Features

기본 규칙 집합은 다음 사항들을 검증합니다:

- Azure Functions Python v2 데코레이터 사용 여부
- Python 버전
- 가상 환경 활성화 여부
- Python 실행 파일 사용 가능 여부
- `requirements.txt`
- `azure-functions` 의존성 선언
- `host.json`
- `local.settings.json` (선택 사항)
- Azure Functions Core Tools 존재 및 버전 (선택 사항)
- Durable Functions 호스트 설정 (선택 사항)
- Application Insights 설정 (선택 사항)
- `extensionBundle` 설정 (선택 사항)
- ASGI/WSGI callable 노출 (선택 사항)
- 프로젝트 트리 내의 일반적인 불필요한 파일 (선택 사항)

## Examples

- [examples/v2/http-trigger/README.md](examples/v2/http-trigger/README.md)
- [examples/v2/multi-trigger/README.md](examples/v2/multi-trigger/README.md)

## Requirements

- Python 3.11+
- 개발 워크플로우를 위한 Hatch
- 로컬 실행을 위해 Azure Functions Core Tools v4+ 권장

Doctor는 Python 3.10 대상 프로젝트를 계속 분석하며, Azure Functions에서
Python 3.10은 2026년 10월에 지원이 종료되었습니다. Python 3.14는 GA이며,
Linux Consumption은 Python 3.12까지만 지원합니다.

## Documentation

- [docs/index.md](docs/index.md)
- [docs/usage.md](docs/usage.md)
- [docs/rules.md](docs/rules.md)
- [docs/diagnostics.md](docs/diagnostics.md)
- [docs/development.md](docs/development.md)
- [규칙 목록](docs/rule_inventory.md) · [고급 CLI 옵션](docs/usage.md) · [기여 절차](CONTRIBUTING.md)

## Ecosystem

이 패키지는 **Azure Functions Python DX Toolkit**의 일부입니다.

**설계 원칙:** `azure-functions-doctor`는 배포 전 진단을 담당합니다. 이슈를 직접 수정하거나 코드를 생성하지 않으며 — 개발자가 고칠 수 있도록 실행 가능한 문제점을 드러냅니다. 런타임 동작은 [`azure-functions-openapi`](https://github.com/yeongseon/azure-functions-openapi-python)(API 문서화 및 스펙 생성), [`azure-functions-validation`](https://github.com/yeongseon/azure-functions-validation-python)(요청/응답 검증), [`azure-functions-langgraph`](https://github.com/yeongseon/azure-functions-langgraph-python)(LangGraph 런타임 노출)에 속합니다.

| 패키지 | 역할 |
|---------|------|
| [azure-functions-openapi-python](https://github.com/yeongseon/azure-functions-openapi-python) | OpenAPI 스펙 생성 및 Swagger UI |
| [azure-functions-validation-python](https://github.com/yeongseon/azure-functions-validation-python) | 요청/응답 검증 및 직렬화 |
| [azure-functions-db-python](https://github.com/yeongseon/azure-functions-db-python) | SQLAlchemy 기반 DB 통합 헬퍼 (폴링 기반 의사 트리거, 입력/출력/클라이언트 주입) |
| [azure-functions-langgraph-python](https://github.com/yeongseon/azure-functions-langgraph-python) | Azure Functions용 LangGraph 배포 어댑터 |
| [azure-functions-scaffold-python](https://github.com/yeongseon/azure-functions-scaffold-python) | 프로젝트 스캐폴딩 CLI |
| [azure-functions-logging-python](https://github.com/yeongseon/azure-functions-logging-python) | 구조화된 로깅 및 관측성 |
| **azure-functions-doctor-python** | 배포 전 진단 CLI |
| [azure-functions-cookbook-python](https://github.com/yeongseon/azure-functions-cookbook-python) | 도그푸드 예제 — 전체 툴킷을 활용하는 실행 가능한 레시피 |

## Disclaimer

이 프로젝트는 독립적인 커뮤니티 프로젝트이며 Microsoft와 제휴되어 있지 않고, Microsoft의 후원이나 유지보수를 받지 않습니다.

Azure 및 Azure Functions는 Microsoft Corporation의 상표입니다.

## License

MIT
