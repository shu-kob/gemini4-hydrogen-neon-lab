[English](#english) | [日本語](#日本語)

# Gemini 4 Hydrogen & Neon Lab

## English

Minimal, reproducible verification labs implementing the four enterprise agentic use cases featured in the Google Cloud Blog post:
**[How enterprises are scaling agentic work with Gemini 4 Hydrogen and Neon on Google Cloud](https://cloud.google.com/blog/products/ai-machine-learning/gemini-4-hydrogen-and-gemini-4-neon-on-google-cloud?hl=en)**.

Each directory is intentionally lightweight (a few files, runnable in minutes) and captures structured latency, token usage, and output logs so the division of labor between **Gemini 4 Neon** and **Gemini 4 Hydrogen** is transparent and directly usable for technical write-ups.

### Model Routing Philosophy

| Model | Model ID | Primary Role in This Lab |
| --- | --- | --- |
| **Gemini 4 Neon** | `gemini-4-neon` | Complex planning, multi-file debugging/refactoring, root-cause security analysis, patch generation, and deep synthesis |
| **Gemini 4 Hydrogen** | `gemini-4-hydrogen` | Low-latency tool execution, high-frequency iteration, rapid code Q&A / UI prototyping, fast vulnerability triage, and parallel sub-tasks |

### Repository Structure

```text
gemini4-hydrogen-neon-lab/
├── shared/                           # Common Google Gen AI client, timing metrics, and JSON log helpers
├── 01-multi-step-agents/             # Use Case 1: Running multi-step agents (Neon planner + Hydrogen executor)
├── 02-shipping-production-code/      # Use Case 2: Shipping production code (multi-file refactor vs. fast iteration)
├── 03-defending-code-and-systems/    # Use Case 3: Defending code and systems (Hydrogen triage -> Neon patch)
├── 04-multimodal-knowledge-work/     # Use Case 4: Grounding multimodal knowledge work (cross-format synthesis with citations)
├── .env.example
├── pyproject.toml
└── requirements.txt
```

### Quick Start

1. **Create a virtual environment and install dependencies**
   ```bash
   python3 -m venv .venv
   .venv/bin/pip install -r requirements.txt
   ```

2. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```
   Edit `.env` with your Google Cloud project (`GOOGLE_CLOUD_PROJECT`) and authenticate via ADC:
   ```bash
   gcloud auth application-default login
   ```
   *(Alternatively, set `GOOGLE_GENAI_USE_VERTEXAI=false` and provide `GEMINI_API_KEY`.)*

3. **Run any lab**
   See each directory's `README.md` for lab-specific commands and comparison points.

---

## 日本語

Google Cloud 公式ブログ **[How enterprises are scaling agentic work with Gemini 4 Hydrogen and Neon on Google Cloud](https://cloud.google.com/blog/products/ai-machine-learning/gemini-4-hydrogen-and-gemini-4-neon-on-google-cloud?hl=en)** で紹介されている4つのエンタープライズ向けエージェント・ユースケースを、それぞれ最小構成で再現・検証するためのモノレポです。

各ディレクトリは数ファイル・数分で動作確認できる軽量な構成に留め、**Gemini 4 Neon** と **Gemini 4 Hydrogen** の役割分担やレイテンシ・トークン消費の違いがコードと実行ログ（`logs/`）から明確に比較できるよう設計しています。

### モデル使い分けの基本方針

| モデル | モデルID | 本リポジトリでの主な役割 |
| --- | --- | --- |
| **Gemini 4 Neon** | `gemini-4-neon` | 複雑な計画立案・オーケストレーション、複数ファイル横断の改修・デバッグ、脆弱性の根本原因分析・修正パッチ生成、深い統合分析 |
| **Gemini 4 Hydrogen** | `gemini-4-hydrogen` | 低レイテンシなツール実行、高頻度イテレーション、高速なコードQ&A・UI試作、脆弱性の一次トリアージ、並列サブタスク実行 |

### ディレクトリ構成

1. [`01-multi-step-agents/`](./01-multi-step-agents/) — **Running multi-step agents**: ツール呼び出しと分岐を含む多段階タスクにおける Neon（計画・調整）× Hydrogen（高速実行）連携
2. [`02-shipping-production-code/`](./02-shipping-production-code/) — **Shipping production code**: バグ・改善余地を含むミニアプリに対する Neon（複数ファイル横断リファクタリング）× Hydrogen（高速Q&A・UI試作）
3. [`03-defending-code-and-systems/`](./03-defending-code-and-systems/) — **Defending code and systems**: 典型的な脆弱性コードに対する Hydrogen（高速トリアージ）→ Neon（根本原因分析・修正パッチ生成）パイプライン
4. [`04-multimodal-knowledge-work/`](./04-multimodal-knowledge-work/) — **Grounding multimodal knowledge work**: テキスト・CSV・Markdown仕様書（＋必要に応じて画像等）を横断した出典付き比較・統合レポート生成

### セットアップ手順

1. **仮想環境の作成と依存関係のインストール**
   ```bash
   python3 -m venv .venv
   .venv/bin/pip install -r requirements.txt
   ```

2. **環境変数の設定**
   ```bash
   cp .env.example .env
   ```
   `.env` に `GOOGLE_CLOUD_PROJECT` を設定し、ADC で認証します（Vertex AI 利用時）:
   ```bash
   gcloud auth application-default login
   ```
   （※ Gemini Developer API キーを使う場合は `GOOGLE_GENAI_USE_VERTEXAI=false` と `GEMINI_API_KEY` を設定してください）

3. **各ユースケースの実行**
   各ディレクトリ内の `README.md` に記載されたコマンドを実行し、`logs/` に出力される比較ログを確認します。
