[English](#english) | [日本語](#日本語)

# 04 — Grounding Multimodal Knowledge Work

## English

### Objective
Demonstrate cross-format enterprise knowledge synthesis across heterogeneous documents (`sample_data/`): a Markdown service specification, a CSV metrics table, plain-text steering meeting notes (plus any optional `.png`/`.jpg` architecture diagrams dropped into `sample_data/`). The pipeline detects hidden contradictions and produces an executive comparison report with strict `[filename:section/row/timestamp]` citations.

### Seeded Cross-Format Discrepancies
- `product_spec.md`: Defines SLOs (`P95 <= 250ms`, `Availability >= 99.95%`, `Budget <= $18,000/mo`, `4-hour` failover rollback policy).
- `q3_metrics.csv`: Shows September breaches across all metrics (`340ms`, `99.82%`, `\$21,400`, `0.45%` error rate) during `us-central1-failover`.
- `steering_meeting_notes.txt`: VP of Sales mistakenly believes September met all SLOs and budget; Engineering Lead & FinOps confirm a 19-hour failover overrun (vs. 4-hour policy).

### Model Routing Design
- **Stage 1 — Fast Per-Source Extraction (`gemini-4-hydrogen`, `low`)**: Extracts structured `SourceDigest` facts with location references from each document quickly.
- **Stage 2 — Grounded Cross-Format Synthesis (`gemini-4-neon`, `high`)**: Reconciles all sources and generates `logs/grounded_report_neon.md` with inline citations (also compared against `gemini-4-hydrogen`, `medium`).

### How to Run
```bash
# Inspect loaded heterogeneous sources locally without API calls
.venv/bin/python 04-multimodal-knowledge-work/run_synthesis.py --dry-run

# Run full extraction (Hydrogen) -> grounded synthesis (Neon + Hydrogen comparison)
.venv/bin/python 04-multimodal-knowledge-work/run_synthesis.py
```

### What to Observe & Compare
- **Citation fidelity**: Whether every metric and discrepancy carries an exact `[filename:section/row/timestamp]` citation.
- **Contradiction detection**: Flagging the VP of Sales' false assumption against CSV actuals and the 19-hour vs. 4-hour policy breach.
- **Model comparison**: Compare `logs/grounded_report_neon.md` vs. `logs/grounded_report_hydrogen.md` and token/latency metrics in `logs/`.

---

## 日本語

### 検証の狙い
異種フォーマットのドキュメント群（Markdown 仕様書・CSV 実測データ・テキスト議事録、さらに `sample_data/` に `.png`/`.jpg` 図表を追加すれば自動でマルチモーダル入力として同梱）を横断し、事実の矛盾検知と `[ファイル名:セクション/行/時刻]` 形式の出典付き比較レポートを生成するグラウンディング・パイプラインを検証します。

### `sample_data/` に仕込んだ横断的な矛盾・逸脱
- `product_spec.md`: SLO・コスト上限（P95 <= 250ms、稼働率 >= 99.95%、月額 <= \$18,000、フェイルオーバーは4時間以内に切り戻し）。
- `q3_metrics.csv`: 9月に全指標が逸脱（340ms、99.82%、\$21,400、エラー率 0.45%）。
- `steering_meeting_notes.txt`: 営業VPが「9月は全SLO達成・予算内」と誤認発言、開発・FinOps側が19時間のフェイルオーバー超過を指摘。

### モデル使い分けの設計
- **Stage 1 — ソース別・高速抽出（`gemini-4-hydrogen`, `low`）**: 各ドキュメントから数値・ポリシー・主張を出典箇所つきで構造化抽出。
- **Stage 2 — 横断統合・矛盾検知（`gemini-4-neon`, `high`）**: 異種フォーマットを突き合わせて `logs/grounded_report_neon.md` を生成（比較用に `gemini-4-hydrogen` `medium` でも出力）。

### 実行手順
```bash
# API 呼び出しなしで sample_data/ の読み込みを確認
.venv/bin/python 04-multimodal-knowledge-work/run_synthesis.py --dry-run

# 全パイプライン実行（Hydrogen抽出 -> Neon統合 + Hydrogen比較）
.venv/bin/python 04-multimodal-knowledge-work/run_synthesis.py
```

### 確認できる挙動・比較ポイント
- **出典グラウンディング精度**: すべての数値・指摘に `[ファイル名:箇所]` が正確に付与されているか。
- **異種データ間の矛盾検知**: 議事録内の誤認発言、CSV実測値、仕様書の4時間ポリシー違反を統合的に指摘できるか。
- **レポート比較**: `logs/grounded_report_neon.md` と `logs/grounded_report_hydrogen.md` の精度・レイテンシを比較。
