[English](#english) | [日本語](#日本語)

# 04 — Grounding Multimodal Knowledge Work

## English

### Objective
Demonstrate cross-format enterprise knowledge synthesis by feeding heterogeneous documents (Markdown specs, CSV metrics tables, plain-text meeting notes, and optional visual diagram assets) into a grounded pipeline that outputs a comparative report with explicit file/section citations.

### Model Routing Design
- **Fast Per-Source Extraction (`gemini-4-hydrogen`)**: Extracts structured facts and anomalies from individual documents in parallel with low latency.
- **Cross-Document Grounded Synthesis (`gemini-4-neon`)**: Cross-checks extracted facts and raw sources together to resolve discrepancies and generate an executive comparison report with strict `[source_file:section/row]` citations.

### How to Run
*(Implementation coming after Step 4)*
```bash
.venv/bin/python 04-multimodal-knowledge-work/run_synthesis.py
```

### What to Observe & Compare
- Citation fidelity (exact file names, row/section grounding) and discrepancy detection across CSV + Markdown + text/image inputs.
- Latency and quality comparison between **Hydrogen** and **Neon** on cross-format synthesis.
- Generated grounded reports and metrics under `04-multimodal-knowledge-work/logs/`.

---

## 日本語

### 検証の狙い
テキスト議事録・CSV表データ・Markdown仕様書（および必要に応じて図表画像等）といった異種フォーマットのドキュメント群をコンテキストに渡し、出典（ファイル名・該当箇所）を明示した比較・統合レポートを生成するグラウンディング・パイプラインを検証します。

### モデル使い分けの設計
- **ソース別・高速抽出（`gemini-4-hydrogen`）**: 各ドキュメントから要点・数値・論点を低レイテンシで構造化抽出。
- **横断統合・矛盾検知（`gemini-4-neon`）**: 複数フォーマット間の整合性・矛盾を突き合わせ、`[ファイル名:セクション/行]` 形式の根拠付きレポートを生成。

### 実行手順
*（`03` 完了後に実装予定）*
```bash
.venv/bin/python 04-multimodal-knowledge-work/run_synthesis.py
```

### 確認できる挙動・比較ポイント
- 異種フォーマット間（CSV数値 vs. 仕様書・議事録）の矛盾検知と出典グラウンディングの正確さ。
- Hydrogen と Neon の統合レポート品質・レイテンシ比較。
- `04-multimodal-knowledge-work/logs/` に出力されるレポートと実行メトリクス。
