[English](#english) | [日本語](#日本語)

# 03 — Defending Code and Systems

## English

### Objective
Build a two-stage security defense pipeline over intentionally vulnerable sample code (SQL injection, broken authentication, insecure configuration): **Gemini 4 Hydrogen** performs fast initial triage, and **Gemini 4 Neon** conducts deep root-cause analysis and generates verified remediation patches.

### Model Routing Design
- **Rapid Triage (`gemini-4-hydrogen`)**: Scans multiple files quickly, flags candidate vulnerabilities with severity and line references, and filters out low-risk noise.
- **Root-Cause Analysis & Patching (`gemini-4-neon`)**: Deeply analyzes triaged high/critical findings, explains exploit paths, and generates secure unified diffs with regression checks.

### How to Run
*(Implementation coming after Step 3)*
```bash
.venv/bin/python 03-defending-code-and-systems/run_security_pipeline.py
```

### What to Observe & Compare
- Speed and recall of **Hydrogen** during multi-file security triage.
- Depth of exploit analysis and patch safety produced by **Neon**.
- End-to-end pipeline logs and generated diffs under `03-defending-code-and-systems/logs/`.

---

## 日本語

### 検証の狙い
典型的なセキュリティ脆弱性（SQLインジェクション、認証不備、設定ミス等）を含むサンプルコードに対し、**Gemini 4 Hydrogen** による高速トリアージから **Gemini 4 Neon** による根本原因分析・修正パッチ生成へと繋ぐ防御パイプラインを検証します。

### モデル使い分けの設計
- **高速トリアージ（`gemini-4-hydrogen`）**: 複数ファイルを素早くスキャンし、脆弱性候補・深刻度・該当箇所を構造化出力で抽出。
- **根本原因分析・パッチ生成（`gemini-4-neon`）**: トリアージされた重要案件の攻撃経路を分析し、安全な修正パッチ（unified diff）と再発防止策を生成。

### 実行手順
*（`02` 完了後に実装予定）*
```bash
.venv/bin/python 03-defending-code-and-systems/run_security_pipeline.py
```

### 確認できる挙動・比較ポイント
- Hydrogen による一次トリアージの速度と検知網羅性。
- Neon による根本原因の説明粒度と修正パッチの正確性。
- `03-defending-code-and-systems/logs/` に保存されるトリアージ結果・パッチ出力ログ。
