[English](#english) | [日本語](#日本語)

# 03 — Defending Code and Systems

## English

### Objective
Demonstrate a two-stage defensive security pipeline over intentionally vulnerable sample files (`vulnerable_app/`): **Gemini 4 Hydrogen** executes high-speed structured triage, and **Gemini 4 Neon** performs deep root-cause analysis and generates production-safe remediation diffs.

### Seeded Vulnerabilities in `vulnerable_app/`
- `auth.py`: Hardcoded JWT secret (CWE-798), plaintext password equality check (CWE-256/208), and client-controlled `X-Debug-Admin` auth bypass (CWE-287/863).
- `db.py`: Unparameterized `SELECT`/`UPDATE` SQL injection (CWE-89) and raw SQL logging (CWE-532).
- `config.yaml`: Production `debug: true`, wildcard CORS with `allow_credentials: true`, insecure HTTP/cookie flags, and unredacted auth headers.

### Model Routing Design
- **Stage 1 — Fast Triage (`gemini-4-hydrogen`, `low`)**: Scans all files in one pass, outputs a Pydantic-validated `TriageReport` with CWE, severity, line hints, and `escalate_to_neon` flags.
- **Stage 2 — Deep Remediation (`gemini-4-neon`, `high`)**: Consumes only escalated high/critical findings alongside the source code to produce root-cause analysis, unified diffs, and security regression tests.

### How to Run
```bash
# Inspect scan targets locally without API calls
.venv/bin/python 03-defending-code-and-systems/run_security_pipeline.py --dry-run

# Run full Hydrogen triage -> Neon patch pipeline
.venv/bin/python 03-defending-code-and-systems/run_security_pipeline.py
```

### What to Observe & Compare
- **Triage speed & recall**: How quickly Hydrogen flags all seeded CWEs in structured JSON.
- **Patch quality**: Whether Neon fixes subtle combinations (e.g., `allow_origins: ["*"]` + `allow_credentials: true`, parameterized queries, `hmac.compare_digest` + password hashing).
- **Audit trail**: Structured JSON logs saved under `03-defending-code-and-systems/logs/`.

---

## 日本語

### 検証の狙い
典型的なセキュリティ脆弱性を含むサンプル群（`vulnerable_app/`）を対象に、**Gemini 4 Hydrogen** による高速一次トリアージから **Gemini 4 Neon** による根本原因分析・修正パッチ生成へと繋ぐ2段階防御パイプラインを検証します。

### `vulnerable_app/` に含まれる脆弱性サンプル
- `auth.py`: ハードコードされた秘密鍵（CWE-798）、平文パスワード比較（CWE-256/208）、`X-Debug-Admin` ヘッダによる認証バイパス（CWE-287/863）。
- `db.py`: f-string による SQL インジェクション（CWE-89）、生SQLクエリのログ出力（CWE-532）。
- `config.yaml`: 本番 `debug: true`、ワイルドカード CORS + `allow_credentials: true`、Cookie の `secure`/`httponly` 無効化など。

### モデル使い分けの設計
- **Stage 1 — 高速トリアージ（`gemini-4-hydrogen`, `low`）**: 全ファイルを高速スキャンし、CWE・深刻度・行番号・エスカレーション要否を構造化JSON（`TriageReport`）で出力。
- **Stage 2 — 根本原因分析・パッチ生成（`gemini-4-neon`, `high`）**: エスカレーションされた重要案件について、影響分析・安全な unified diff パッチ・回帰テスト案を生成。

### 実行手順
```bash
# API 呼び出しなしでスキャン対象バンドルを確認
.venv/bin/python 03-defending-code-and-systems/run_security_pipeline.py --dry-run

# Hydrogen トリアージ -> Neon パッチ生成パイプラインを実行
.venv/bin/python 03-defending-code-and-systems/run_security_pipeline.py
```

### 確認できる挙動・比較ポイント
- **トリアージ速度と網羅性**: Hydrogen が複数ファイルの CWE をどれだけ速く漏れなく構造化抽出できるか。
- **修正パッチの安全性**: Neon がパラメータ化クエリ・CORS設定・定数時間比較など実運用レベルの安全な修正を出力できるか。
- **監査ログ**: `03-defending-code-and-systems/logs/` に保存されるトリアージ結果・パッチ出力・トークンメトリクス。
