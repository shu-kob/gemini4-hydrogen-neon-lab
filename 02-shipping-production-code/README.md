[English](#english) | [日本語](#日本語)

# 02 — Shipping Production Code

## English

### Objective
Validate developer workflows against a minimal 3-file Python invoicing app (`sample_app/`) seeded with realistic cross-file defects: using **Gemini 4 Neon** for cross-file debugging/refactoring and **Gemini 4 Hydrogen** for low-latency codebase Q&A and UI prototyping.

### Deliberate Defects in `sample_app/`
1. **Cross-file attribute mismatch**: `pricing.py` accesses `item.price` instead of `item.unit_price` (`models.py`).
2. **Case-sensitive discount lookup**: `DISCOUNT_RATES` uses lowercase keys (`"vip20"`), silently failing for `"VIP20"`.
3. **Business-logic bug**: Tax is applied to pre-discount subtotal instead of post-discount amount.
4. **Edge-case crash**: `report.py` divides by `len(invoice.items)`, raising `ZeroDivisionError` on empty invoices.
5. **Input validation gap**: `OrderItem` accepts negative quantities/prices.

### Model Routing Design
- **Cross-File Debugging & Patching (`gemini-4-neon`, `high`)**: Reads all 4 files jointly, traces every defect across module boundaries, and emits cohesive unified diffs (also compared against `gemini-4-hydrogen`, `medium`).
- **Rapid Codebase Q&A (`gemini-4-hydrogen`, `low`)**: Answers targeted developer questions with minimal latency.
- **Fast UI Prototyping (`gemini-4-hydrogen`, `low`)**: Generates a standalone HTML/CSS/JS invoice dashboard prototype (`logs/prototype_dashboard.html`) directly from the `report.py` output schema.

### How to Run
```bash
# Confirm deliberate defects locally via unit tests (no API calls)
.venv/bin/python 02-shipping-production-code/run_workflow.py --dry-run

# Run full workflow (Neon vs. Hydrogen refactor + Hydrogen Q&A + UI prototype)
.venv/bin/python 02-shipping-production-code/run_workflow.py
```

### What to Observe & Compare
- **Patch completeness**: Whether all 5 defects (including input validation and tax-after-discount ordering) are caught cleanly by Neon vs. Hydrogen.
- **Iteration speed**: Turnaround time of Hydrogen (`low`) on Q&A and UI prototyping.
- **Artifacts**: Inspect `02-shipping-production-code/logs/prototype_dashboard.html` in a browser and review JSON metrics in `logs/`.

---

## 日本語

### 検証の狙い
意図的に複数ファイル横断のバグを仕込んだ3ファイル構成の請求計算ミニアプリ（`sample_app/`）を対象に、**Gemini 4 Neon** による横断デバッグ・パッチ生成と、**Gemini 4 Hydrogen** による高速なコードQ&A・UI試作のワークフローを比較検証します。

### `sample_app/` に仕込んだ意図的な不具合
1. **ファイル間フィールド名不整合**: `pricing.py` が `models.py` にない `item.price` を参照（正しくは `unit_price`）。
2. **割引コードの大文字・小文字不一致**: `DISCOUNT_RATES` が小文字キーのため `"VIP20"` が適用されない。
3. **税計算順序の仕様バグ**: 割引前金額に課税している（仕様は割引後金額に課税）。
4. **エッジケースクラッシュ**: 空の注文リストで `report.py` が `ZeroDivisionError`。
5. **バリデーション欠如**: `OrderItem` に負の数量・価格を許容。

### モデル使い分けの設計
- **複数ファイル横断デバッグ・改修（`gemini-4-neon`, `high`）**: 全ファイルを一括読解し、一貫した unified diff パッチを生成（比較用に `gemini-4-hydrogen` `medium` でも同時実行）。
- **高速コードQ&A（`gemini-4-hydrogen`, `low`）**: 仕様・バグ箇所に関する質問に低レイテンシで回答。
- **高速UI試作（`gemini-4-hydrogen`, `low`）**: `report.py` の出力JSONを表示する単一HTMLプロトタイプ（`logs/prototype_dashboard.html`）を即座に生成。

### 実行手順
```bash
# API 呼び出しなしで sample_app のテスト失敗（バグ再現）を確認
.venv/bin/python 02-shipping-production-code/run_workflow.py --dry-run

# 全ワークフロー実行（改修比較 + 高速Q&A + UIプロトタイプ生成）
.venv/bin/python 02-shipping-production-code/run_workflow.py
```

### 確認できる挙動・比較ポイント
- **修正網羅性**: 5つの不具合（特に税計算順序や入力バリデーション）を Neon / Hydrogen がどこまで漏れなく直せるか。
- **反復速度**: Q&A と UI 試作における Hydrogen（`low`）の応答スピード。
- **成果物**: `logs/prototype_dashboard.html` をブラウザで開いて試作UIを確認し、`logs/` のJSONメトリクスを比較。
