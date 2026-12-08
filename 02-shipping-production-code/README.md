[English](#english) | [日本語](#日本語)

# 02 — Shipping Production Code

## English

### Objective
Validate developer workflows against a small multi-file sample app containing deliberate bugs and technical debt: using **Gemini 4 Neon** for cross-file debugging/refactoring and **Gemini 4 Hydrogen** for rapid codebase Q&A and lightweight UI prototyping.

### Model Routing Design
- **Cross-File Refactoring & Debugging (`gemini-4-neon`)**: Reads all app modules together, identifies cross-file root causes (e.g., schema mismatch, state bug, missing validation), and outputs a cohesive multi-file fix plan/patch.
- **Fast Iteration (`gemini-4-hydrogen`)**: Answers rapid architecture/code Q&A and drafts a lightweight HTML/CSS/JS UI prototype with minimal turnaround time.

### How to Run
*(Implementation coming after Step 2)*
```bash
.venv/bin/python 02-shipping-production-code/run_workflow.py
```

### What to Observe & Compare
- Patch completeness and cross-file consistency produced by **Neon** vs. **Hydrogen**.
- Turnaround speed of **Hydrogen** on iterative Q&A and UI prototyping tasks.
- Structured comparison logs saved under `02-shipping-production-code/logs/`.

---

## 日本語

### 検証の狙い
意図的にバグや改善余地を仕込んだ数ファイル構成のミニアプリを対象に、**Gemini 4 Neon** による複数ファイル横断のリファクタリング／デバッグと、**Gemini 4 Hydrogen** による高速なコードQ&A・UI試作のワークフローを比較検証します。

### モデル使い分けの設計
- **複数ファイル横断の改修・デバッグ（`gemini-4-neon`）**: モジュール間の不整合やバグの根本原因を特定し、一貫性のある修正パッチを生成。
- **高速イテレーション（`gemini-4-hydrogen`）**: コードベースへの素早いQ&Aや、軽量なUIプロトタイプ（HTML/CSS/JS）の試作を低レイテンシで反復。

### 実行手順
*（`01` 完了後に実装予定）*
```bash
.venv/bin/python 02-shipping-production-code/run_workflow.py
```

### 確認できる挙動・比較ポイント
- 複数ファイルにまたがる修正の一貫性・網羅性（Neon vs. Hydrogen）。
- コードQ&A・UI試作における Hydrogen の応答速度と実用性。
- `02-shipping-production-code/logs/` に保存される比較ログと生成成果物。
