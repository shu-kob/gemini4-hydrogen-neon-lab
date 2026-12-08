[English](#english) | [日本語](#日本語)

# 01 — Running Multi-Step Agents

## English

### Objective
Demonstrate a multi-step agent workflow involving tool calls and conditional branching (e.g., incident/order triage with mock external APIs), highlighting how **Gemini 4 Neon** orchestrates the plan and final decision while **Gemini 4 Hydrogen** executes high-frequency tool-calling sub-steps with low latency.

### Model Routing Design
- **Planner / Coordinator (`gemini-4-neon`)**: Decomposes the user request into an execution plan, interprets aggregated tool results, and produces the final policy-compliant action plan.
- **Fast Executor (`gemini-4-hydrogen`)**: Executes individual tool-calling sub-tasks (mock inventory, billing, and SLA lookups) and normalizes raw responses quickly.

### How to Run
*(Implementation coming in Step 2)*
```bash
.venv/bin/python 01-multi-step-agents/run_agent.py
```

### What to Observe & Compare
- Total end-to-end latency and token breakdown: **Hybrid (Neon + Hydrogen)** vs. **Neon-only** baseline.
- Branching accuracy when tool outputs trigger fallback or escalation paths.
- Structured execution trace saved under `01-multi-step-agents/logs/`.

---

## 日本語

### 検証の狙い
外部データ取得（モックAPI）と条件分岐を含む多段階エージェントタスクを実行し、**Gemini 4 Neon** による計画・調整と **Gemini 4 Hydrogen** による高速なツール実行を組み合わせる実用パターンを検証します。

### モデル使い分けの設計
- **計画・最終判断（`gemini-4-neon`）**: タスクをステップに分解し、収集したツール結果を踏まえて条件分岐・最終アクションを決定。
- **高速ツール実行（`gemini-4-hydrogen`）**: 在庫・請求・SLA照会などの軽量なツール呼び出しサブステップを低レイテンシで実行・要約。

### 実行手順
*（Step 2 で実装予定）*
```bash
.venv/bin/python 01-multi-step-agents/run_agent.py
```

### 確認できる挙動・比較ポイント
- **ハイブリッド構成（Neon + Hydrogen）** と **Neon 単体構成** のレイテンシ・トークン消費の比較。
- ツール結果に応じた分岐・エスカレーション判断の正確性。
- `01-multi-step-agents/logs/` に保存されるステップごとの実行トレース。
