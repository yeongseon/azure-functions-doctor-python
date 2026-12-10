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

其他语言: [English](README.md) | [한국어](README.ko.md) | [日本語](README.ja.md)

> ℹ️ 本翻译由社区维护，仅供参考，可能落后于最新的 [English README](README.md)。请以英文版为准。

Azure Functions Doctor 是一个用于诊断基于 **Azure Functions Python v2 编程模型** 构建的项目的 CLI 工具。

它会检查本地项目中存在的常见问题，例如：

- 不支持的 Python 版本
- 缺失 `host.json` 或 `requirements.txt`
- 缺失 `azure-functions` 依赖项
- 缺失虚拟环境 (virtual environments)
- 缺失 Azure Functions Core Tools
- 本地开发环境配置不完整

## Why Use It

设置 Azure Functions Python 项目需要多个配置文件、依赖项和工具。缺少任何一个都会导致令人困惑的运行时错误。`azure-functions-doctor` 会根据精选的规则集检查项目，并在问题到达生产环境之前报告。

## What it does

- **41 项诊断检查** — Python 版本、依赖项、`host.json`、Core Tools、Durable Functions 等
- **多种输出格式** — 便于 CI 集成的 table、JSON、SARIF、JUnit
- **配置文件支持** — 按需选择 `minimal`、`deploy`、`development` 或 `full` 规则集
- **官方 GitHub Action** — 用于 CI 门禁的 `yeongseon/azure-functions-doctor@v1`

## Scope

本项目仅针对基于装饰器的 Azure Functions Python v2 编程模型。

- 支持的模型：使用 `@app.route()` 等装饰器的 `func.FunctionApp()`
- 不支持的模型：传统的基于 `function.json` 的 Python v1 项目

## Installation

从 PyPI 安装：

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install azure-functions-doctor==0.23.1
```

以上命令适用于 POSIX shell。源码开发环境请参阅[贡献指南](CONTRIBUTING.md)。

## Quick Start

请先阅读[失败 → 修复 → 重新检查指南](docs/getting-started.md)。
2026 年 12 月 10 日，已在 Python 3.11.15 的全新虚拟环境中，使用 PyPI
最新发布的 0.23.1 重新验证此示例。
Doctor 检查项目配置，不运行 Host，也不会自动诊断任意运行时故障。
Doctor 自身需要 Python `>=3.11,<3.15`，分析目标范围为 3.10–3.14；
这与 Azure 支持范围不同。Linux Consumption 最高支持 3.12。
请查看[最新兼容性说明](docs/supported_versions.md)。

在现有 Python v2 项目根目录中执行首次检查：

```bash
azure-functions-doctor doctor --path . --profile minimal --target-python 3.12 --verbose
```

要复现指南中的结果，请先进入指南创建的 `doctor-first-run` 目录，再运行上述命令。
这个缺少 `host.json` 的项目会输出 `2 fails, 0 warnings, 4 passed`，
`Exit code: 1`。将 `{"version": "2.0"}` 保存为 `host.json`，重新运行同一命令后，
输出为 `0 fails, 0 warnings, 6 passed`，`Exit code: 0`。
CLI 输出为英文，数量会随项目和配置而变化。
退出码 0 仅表示选定的必要检查通过，不保证函数在 Azure 上运行成功。
运行中的应用故障应通过[运行时日志和遥测](docs/getting-started.md#static-diagnostics-or-azure-runtime-diagnostics)调查。

使用仅包含必要检查项的配置：

```bash
azure-functions-doctor doctor --profile minimal
```

为 CI 输出 JSON 格式：

```bash
azure-functions-doctor doctor --format json
```

### CLI 选项

`azure-functions-doctor` 在省略 `doctor` 子命令时会自动补上。已弃用的 `azure-functions` / `fdoctor` 别名以及 `python -m azure_functions_doctor.cli` 需要显式指定 `doctor` 子命令。

| 选项 | 说明 |
| --- | --- |
| `--path <路径>` | 目标 Azure Functions 应用路径（默认 `.`） |
| `--profile <minimal\|deploy\|development\|full>` | 要执行的规则集 |
| `--format <table\|json\|sarif\|junit>` | 输出格式（默认 `table`） |
| `--output <文件>` | 将结果保存到文件 |
| `--summary-json <文件>` | 将通过/警告/失败/跳过计数摘要写入 JSON |
| `--rules <文件>` | 自定义规则文件 |
| `--target-python <版本>` | 覆盖目标 Python 运行时 |
| `--deployment-mode <remote-build\|local\|local-prebuilt\|container>` | 依赖项交付到 Azure 的方式（默认 `remote-build`） |
| `--hosting-plan <linux-consumption\|flex-consumption\|premium\|dedicated>` | 用于 Python 版本校验的 Azure 托管计划 |
| `-v`, `--verbose` | 显示失败检查的详细提示 |
| `--debug` | 启用输出到 stderr 的调试日志 |

共有四种配置文件：`minimal`（必需的门禁检查）、`deploy`（Azure 运行时/托管/部署正确性）、
`development`（本地开发环境检查）、`full`（全部规则）。

### 命令名称与已弃用的别名

`azure-functions-doctor` 是**正式（canonical）**命令。两个旧的控制台
脚本别名仍可使用，但已**弃用（deprecated）**，调用时会打印警告：

| 命令 | 状态 |
| --- | --- |
| `azure-functions-doctor` | 正式 — 请使用此命令。 |
| `azure-functions` | 已弃用 — 计划在 **v1.0.0** 移除。 |
| `fdoctor` | 已弃用 — 计划在 **v1.0.0** 移除。 |

请在 v1.0.0 发布移除别名之前，将脚本或 CI 流水线迁移到
`azure-functions-doctor`。

有关涵盖 shell 脚本、GitHub Actions、Makefile 和 pre-commit 钩子的逐步示例，
请参阅[已弃用别名迁移指南](docs/deprecated-aliases.md)。

## Demo

以下演示是使用 VHS 从 [`demo/doctor-demo.tape`](demo/doctor-demo.tape) 生成的。
它通过对代表性示例项目以及一个故意损坏的副本运行真实的 `azure-functions-doctor doctor` CLI，来展示成功与失败的对比。

![Doctor demo](docs/assets/doctor-demo.gif)

最终的终端状态也被捕获为静态图像，以便快速查看。

![Doctor final output](docs/assets/doctor-demo-final.png)

## Features

默认规则集会验证以下内容：

- Azure Functions Python v2 装饰器的使用情况
- Python 版本
- 虚拟环境激活状态
- Python 可执行文件的可用性
- `requirements.txt`
- `azure-functions` 依赖声明
- `host.json`
- `local.settings.json` (可选)
- Azure Functions Core Tools 的存在及其版本 (可选)
- Durable Functions 主机配置 (可选)
- Application Insights 配置 (可选)
- `extensionBundle` 配置 (可选)
- ASGI/WSGI callable 的公开情况 (可选)
- 项目树中常见的冗余文件 (可选)

## Examples

- [examples/v2/http-trigger/README.md](examples/v2/http-trigger/README.md)
- [examples/v2/multi-trigger/README.md](examples/v2/multi-trigger/README.md)

## Requirements

- Python 3.11+
- 开发工作流所需的 Hatch
- 建议安装 Azure Functions Core Tools v4+ 以进行本地运行

Doctor 仍可分析以 Python 3.10 为目标的项目；Azure Functions 对 Python 3.10
的支持已于 2026 年 10 月结束。Python 3.14 已正式发布（GA），Linux Consumption
支持的最高版本仍为 Python 3.12。

## Documentation

- [docs/index.md](docs/index.md)
- [docs/usage.md](docs/usage.md)
- [docs/rules.md](docs/rules.md)
- [docs/diagnostics.md](docs/diagnostics.md)
- [docs/development.md](docs/development.md)
- [规则索引](docs/rule_inventory.md) · [高级 CLI 选项](docs/usage.md) · [贡献流程](CONTRIBUTING.md)

## Ecosystem

本包是 **Azure Functions Python DX Toolkit** 的一部分。

**设计原则：** `azure-functions-doctor` 负责部署前诊断。它不修复问题或生成代码 —— 而是呈现可操作的发现，供开发者自行修复。运行时行为归属于 [`azure-functions-openapi`](https://github.com/yeongseon/azure-functions-openapi-python)（API 文档与规范生成）、[`azure-functions-validation`](https://github.com/yeongseon/azure-functions-validation-python)（请求/响应校验）和 [`azure-functions-langgraph`](https://github.com/yeongseon/azure-functions-langgraph-python)（LangGraph 运行时暴露）。

| 包 | 职责 |
|---------|------|
| [azure-functions-openapi-python](https://github.com/yeongseon/azure-functions-openapi-python) | OpenAPI 规范生成与 Swagger UI |
| [azure-functions-validation-python](https://github.com/yeongseon/azure-functions-validation-python) | 请求/响应校验与序列化 |
| [azure-functions-db-python](https://github.com/yeongseon/azure-functions-db-python) | 基于 SQLAlchemy 的数据库集成助手（基于轮询的伪触发器，输入/输出/客户端注入） |
| [azure-functions-langgraph-python](https://github.com/yeongseon/azure-functions-langgraph-python) | 面向 Azure Functions 的 LangGraph 部署适配器 |
| [azure-functions-scaffold-python](https://github.com/yeongseon/azure-functions-scaffold-python) | 项目脚手架 CLI |
| [azure-functions-logging-python](https://github.com/yeongseon/azure-functions-logging-python) | 结构化日志与可观测性 |
| **azure-functions-doctor-python** | 部署前诊断 CLI |
| [azure-functions-cookbook-python](https://github.com/yeongseon/azure-functions-cookbook-python) | 内部实践示例 — 可运行的完整工具链演示 |

## Disclaimer

本项目是独立的社区项目，与 Microsoft 没有关联，也未获得 Microsoft 的认可或维护。

Azure 和 Azure Functions 是 Microsoft Corporation 的商标。

## License

MIT
