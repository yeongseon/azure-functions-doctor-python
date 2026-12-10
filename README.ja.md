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

他の言語: [English](README.md) | [한국어](README.ko.md) | [简体中文](README.zh-CN.md)

> ℹ️ この翻訳はコミュニティによる参考用であり、最新の [English README](README.md) より古い場合があります。正確な最新情報は英語版を参照してください。

Azure Functions Doctor は、**Azure Functions Python v2 プログラミングモデル**で構築されたプロジェクトのための診断 CLI ツールです。

このツールは、ローカルプロジェクトにおける以下のような一般的な問題をチェックします：

- サポートされていない Python バージョン
- `host.json` または `requirements.txt` の欠如
- `azure-functions` 依存関係の欠如
- 仮想環境（virtual environments）の欠如
- Azure Functions Core Tools の欠如
- 不完全なローカル開発環境のセットアップ

## Why Use It

Azure Functions Python プロジェクトのセットアップには、複数の設定ファイル、依存関係、ツールが必要です。いずれか一つでも欠けると、分かりにくいランタイムエラーが発生します。`azure-functions-doctor` は厳選されたルールセットに基づいてプロジェクトをチェックし、問題が本番環境に到達する前に報告します。

## What it does

- **41 個の診断チェック** — Python バージョン、依存関係、`host.json`、Core Tools、Durable Functions など
- **複数の出力形式** — CI 連携向けの table、JSON、SARIF、JUnit
- **プロファイル対応** — 用途に応じて `minimal`、`deploy`、`development`、`full` のルールセットを選択
- **公式 GitHub Action** — CI ゲート用の `yeongseon/azure-functions-doctor@v1`

## Scope

このリポジトリは、デコレータベースの Azure Functions Python v2 プログラミングモデルのみを対象としています。

- サポートされているモデル: `@app.route()` などのデコレータを使用した `func.FunctionApp()`
- サポートされていないモデル: 従来の `function.json` ベースの Python v1 プロジェクト

## Installation

PyPI からインストール：

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install azure-functions-doctor==0.23.1
```

POSIX シェル用です。ソースからの開発環境は[コントリビューションガイド](CONTRIBUTING.md)を参照してください。

## Quick Start

まず[失敗 → 修正 → 再検査ガイド](docs/getting-started.md)を参照してください。
2026 年 12 月 10 日、Python 3.11.15 の新しい仮想環境で、PyPI の最新公開版
0.23.1 を使って再検証しました。
Doctor はプロジェクト設定を検査します。Host の実行や任意のランタイム障害の自動診断はしません。
Doctor 自体は Python `>=3.11,<3.15`、分析対象は 3.10–3.14 です。
Azure の対応範囲とは異なり、Linux Consumption は 3.12 までです。
[最新の互換性ガイド](docs/supported_versions.md)を確認してください。

既存の Python v2 プロジェクトのルートで最初の検査を実行：

```bash
azure-functions-doctor doctor --path . --profile minimal --target-python 3.12 --verbose
```

ガイドの結果を再現するには、ガイドで作成した `doctor-first-run` ディレクトリに移動してから
上のコマンドを実行してください。この `host.json` がないプロジェクトでは `2 fails, 0 warnings, 4 passed`、
`Exit code: 1` と表示されます。`host.json` に `{"version": "2.0"}` を保存し、
同じコマンドを再実行すると `0 fails, 0 warnings, 6 passed`、`Exit code: 0` になります。
出力は英語で、件数はプロジェクトとプロファイルによって異なります。
終了コード 0 は選択した必須チェックの通過であり、Azure での実行成功を保証しません。
稼働中のアプリの障害は[ランタイムログとテレメトリ](docs/getting-started.md#static-diagnostics-or-azure-runtime-diagnostics)で調査してください。

必須項目のみをチェックするプロファイルを使用：

```bash
azure-functions-doctor doctor --profile minimal
```

CI 用に JSON 形式で出力：

```bash
azure-functions-doctor doctor --format json
```

### CLI オプション

`azure-functions-doctor` は `doctor` サブコマンドを省略すると自動的に補います。非推奨の `azure-functions` / `fdoctor` エイリアスと `python -m azure_functions_doctor.cli` では `doctor` サブコマンドを明示する必要があります。

| オプション | 説明 |
| --- | --- |
| `--path <パス>` | 対象となる Azure Functions アプリのパス（既定値 `.`） |
| `--profile <minimal\|deploy\|development\|full>` | 実行するルールセット |
| `--format <table\|json\|sarif\|junit>` | 出力形式（既定値 `table`） |
| `--output <ファイル>` | 結果をファイルに保存 |
| `--summary-json <ファイル>` | 成功/警告/失敗/スキップ件数のサマリを JSON で保存 |
| `--rules <ファイル>` | カスタムルールファイル |
| `--target-python <バージョン>` | 対象 Python ランタイムの上書き |
| `--deployment-mode <remote-build\|local\|local-prebuilt\|container>` | 依存関係が Azure に届く方法（既定値 `remote-build`） |
| `--hosting-plan <linux-consumption\|flex-consumption\|premium\|dedicated>` | Python バージョン検証に使う Azure ホスティングプラン |
| `-v`, `--verbose` | 失敗したチェックの詳細なヒントを表示 |
| `--debug` | stderr へのデバッグログを有効化 |

プロファイルは 4 種類です: `minimal`（必須のゲートチェック）、`deploy`（Azure ランタイム/ホスティング/デプロイ整合性）、
`development`（ローカル開発環境チェック）、`full`（すべてのルール）。

### コマンド名と非推奨のエイリアス

`azure-functions-doctor` が**正式（canonical）**コマンドです。既存の 2 つの
コンソールスクリプトエイリアスは引き続き動作しますが、**非推奨（deprecated）**であり、
実行時に警告を出力します：

| コマンド | 状態 |
| --- | --- |
| `azure-functions-doctor` | 正式 — これを使用してください。 |
| `azure-functions` | 非推奨 — **v1.0.0** で削除予定。 |
| `fdoctor` | 非推奨 — **v1.0.0** で削除予定。 |

v1.0.0 リリースでエイリアスが削除される前に、スクリプトや CI パイプラインを
`azure-functions-doctor` に移行してください。

シェルスクリプト、GitHub Actions、Makefile、pre-commit フックをカバーする
ステップバイステップの例は、[非推奨エイリアス移行ガイド](docs/deprecated-aliases.md)を参照してください。

## Demo

以下のデモは、VHS を使用して [`demo/doctor-demo.tape`](demo/doctor-demo.tape) から生成されました。
代表的なサンプルプロジェクトと、意図的にエラーを発生させたコピーに対して実際の `azure-functions-doctor doctor` CLI を実行し、成功と失敗の対比を示しています。

![Doctor demo](docs/assets/doctor-demo.gif)

最終的なターミナルの状態は、素早く確認できるように静止画像としてもキャプチャされています。

![Doctor final output](docs/assets/doctor-demo-final.png)

## Features

デフォルトのルールセットは以下を検証します：

- Azure Functions Python v2 デコレータの使用
- Python バージョン
- 仮想環境の有効化
- Python 実行ファイルの利用可能性
- `requirements.txt`
- `azure-functions` 依存関係の宣言
- `host.json`
- `local.settings.json`（オプション）
- Azure Functions Core Tools の存在とバージョン（オプション）
- Durable Functions ホスト設定（オプション）
- Application Insights 設定（オプション）
- `extensionBundle` 設定（オプション）
- ASGI/WSGI callable の公開（オプション）
- プロジェクトツリー内の一般的な不要ファイル（オプション）

## Examples

- [examples/v2/http-trigger/README.md](examples/v2/http-trigger/README.md)
- [examples/v2/multi-trigger/README.md](examples/v2/multi-trigger/README.md)

## Requirements

- Python 3.11+
- 開発ワークフローのための Hatch
- ローカル実行のために Azure Functions Core Tools v4+ を推奨

Doctor は Python 3.10 を対象とするプロジェクトの解析を継続し、Azure Functions
での Python 3.10 のサポートは 2026 年 10 月に終了しました。Python 3.14 は
GA で、Linux Consumption がサポートする最後のバージョンは Python 3.12 です。

## Documentation

- [docs/index.md](docs/index.md)
- [docs/usage.md](docs/usage.md)
- [docs/rules.md](docs/rules.md)
- [docs/diagnostics.md](docs/diagnostics.md)
- [docs/development.md](docs/development.md)
- [ルール一覧](docs/rule_inventory.md) · [高度な CLI オプション](docs/usage.md) · [貢献の手順](CONTRIBUTING.md)

## Ecosystem

このパッケージは **Azure Functions Python DX Toolkit** の一部です。

**設計原則:** `azure-functions-doctor` はデプロイ前診断を担当します。問題を直接修正したりコードを生成したりはせず — 開発者が修正できるよう、実行可能な発見事項を提示します。ランタイムの動作は [`azure-functions-openapi`](https://github.com/yeongseon/azure-functions-openapi-python)（API ドキュメントとスペック生成）、[`azure-functions-validation`](https://github.com/yeongseon/azure-functions-validation-python)（リクエスト/レスポンスのバリデーション）、[`azure-functions-langgraph`](https://github.com/yeongseon/azure-functions-langgraph-python)（LangGraph ランタイムの公開）に属します。

| パッケージ | 役割 |
|---------|------|
| [azure-functions-openapi-python](https://github.com/yeongseon/azure-functions-openapi-python) | OpenAPI スペック生成と Swagger UI |
| [azure-functions-validation-python](https://github.com/yeongseon/azure-functions-validation-python) | リクエスト/レスポンスのバリデーションとシリアライズ |
| [azure-functions-db-python](https://github.com/yeongseon/azure-functions-db-python) | SQLAlchemy ベースの DB 統合ヘルパー（ポーリングベースの擬似トリガー、入力/出力/クライアント注入） |
| [azure-functions-langgraph-python](https://github.com/yeongseon/azure-functions-langgraph-python) | Azure Functions 向け LangGraph デプロイアダプター |
| [azure-functions-scaffold-python](https://github.com/yeongseon/azure-functions-scaffold-python) | プロジェクトスキャフォールディング CLI |
| [azure-functions-logging-python](https://github.com/yeongseon/azure-functions-logging-python) | 構造化ロギングと可観測性 |
| **azure-functions-doctor-python** | デプロイ前診断 CLI |
| [azure-functions-cookbook-python](https://github.com/yeongseon/azure-functions-cookbook-python) | ドッグフード例 — ツールキット全体を活用する実行可能なレシピ |

## Disclaimer

このプロジェクトは独立したコミュニティプロジェクトであり、Microsoft と提携・承認・保守関係にはありません。

Azure および Azure Functions は Microsoft Corporation の商標です。

## License

MIT
