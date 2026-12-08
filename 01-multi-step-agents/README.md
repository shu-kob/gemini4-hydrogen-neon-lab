[English](#english) | [日本語](#日本語)

# 01 — Running Multi-Step Agents

## English

### Objective
Demonstrate a multi-step enterprise order-triage agent involving tool calls and conditional SLA branching (`ORD-9042` with partial Tokyo stockout, Osaka backup stock, and Platinum SLA escalation rules). Compare a **Hybrid (Neon + Hydrogen)** architecture against a **Neon-only** baseline.

### Model Routing Design
- **Stage 1 — Planner (`gemini-4-neon`, `thinking_level="high"`)**: Decomposes the incident into 4 ordered tool sub-tasks using structured JSON output (`ExecutionPlan`).
- **Stage 2 — Tool Executor (`gemini-4-hydrogen`, `thinking_level="low"`)**: Executes individual function-calling sub-steps against mock APIs (`get_order_status`, `check_inventory`, `get_customer_sla`, `get_compensation_policy`) with low latency.
- **Stage 3 — Decision & Synthesis (`gemini-4-neon`, `thinking_level="high"`)**: Evaluates all gathered tool outputs against SLA policy thresholds (delay > 24h, split shipment from `osaka-dc`, 10% credit = \$1,200, account manager escalation) and drafts the action summary.

### Files
- `tools.py`: Deterministic mock APIs designed to trigger multi-step conditional branching.
- `run_agent.py`: 3-stage pipeline runner supporting `--mode compare`, `--mode hybrid`, `--mode neon-only`, and `--dry-run`.

### How to Run
```bash
# Local mock verification without API calls
.venv/bin/python 01-multi-step-agents/run_agent.py --dry-run

# Compare Hybrid (Neon + Hydrogen) vs. Neon-only baseline
.venv/bin/python 01-multi-step-agents/run_agent.py --mode compare

# Run Hybrid mode only
.venv/bin/python 01-multi-step-agents/run_agent.py --mode hybrid
```

### What to Observe & Compare
- **Latency reduction**: Offloading 4 sequential tool-calling steps to `gemini-4-hydrogen` (`low`) vs. running all steps on `gemini-4-neon` (`high`).
- **Thought token efficiency**: Compare `thoughts_tokens` and `total_tokens` in the summary table and saved JSON log under `01-multi-step-agents/logs/`.
- **Branching accuracy**: Verify both modes correctly derive the Osaka split shipment, \$1,200 (10%) service credit, fee waiver, and escalation to `am-enterprise-east@example.com`.

---

## 日本語

### 検証の狙い
外部データ取得（モックAPI）と条件分岐を含むエンタープライズ注文インシデント対応（東京倉庫欠品・大阪倉庫在庫あり・Platinum SLA による自動エスカレーションと10%クレジット対象）を題材に、**ハイブリッド構成（Neon + Hydrogen）** と **Neon 単体構成** の挙動・速度・トークン消費を比較検証します。

### モデル使い分けの設計
- **Stage 1 — 計画（`gemini-4-neon`, `thinking_level="high"`）**: インシデント内容を4つのツール実行サブタスク（構造化JSON）へ分解。
- **Stage 2 — 高速ツール実行（`gemini-4-hydrogen`, `thinking_level="low"`）**: Function Calling でモックAPI（`get_order_status`, `check_inventory`, `get_customer_sla`, `get_compensation_policy`）を順次呼び出し。
- **Stage 3 — 分岐判断・最終要約（`gemini-4-neon`, `thinking_level="high"`）**: 収集した全ツール結果から SLA ポリシー条件（遅延30h > 24h、大阪倉庫からの緊急分納、\$1,200クレジット、AMエスカレーション）を判定し最終アクションを生成。

### ファイル構成
- `tools.py`: 条件分岐を確実に発生させるモックAPI群。
- `run_agent.py`: `--mode compare` / `hybrid` / `neon-only` および API 呼び出しなしの `--dry-run` に対応した実行スクリプト。

### 実行手順
```bash
# API 呼び出しなしでモックツールのみ動作確認
.venv/bin/python 01-multi-step-agents/run_agent.py --dry-run

# ハイブリッド（Neon + Hydrogen）と Neon 単体の比較実行
.venv/bin/python 01-multi-step-agents/run_agent.py --mode compare

# ハイブリッド構成のみ実行
.venv/bin/python 01-multi-step-agents/run_agent.py --mode hybrid
```

### 確認できる挙動・比較ポイント
- **レイテンシ差**: 4回のツール呼び出しステップを `gemini-4-hydrogen` (`low`) に任せた場合と、`gemini-4-neon` (`high`) 単体で回した場合の総実行時間の差。
- **トークン消費**: 出力テーブルおよび `01-multi-step-agents/logs/` の JSON ログで `thoughts_tokens` / `total_tokens` を比較。
- **分岐判断の正確性**: 大阪倉庫からの分納・送料免除・10%クレジット（\$1,200）・アカウントマネージャーへのエスカレーションが漏れなく導出されるかを確認。
