# ScreenSort

**OCR + LLM でスクリーンショットを自動整理する CLI ツール**

```
スクリーンショットを投げ込むだけで
  内容を読み取り  →  OCR（Tesseract / Apple Vision）
  意味を理解し    →  LLM（Claude / GPT / Ollama）
  自動で整理する  →  フォルダ分け・ファイルリネーム
```

## インストール

```bash
pipx install screensort
```

Tesseract も必要です（OCR エンジン）:

```bash
# macOS
brew install tesseract tesseract-lang

# Ubuntu/Debian
sudo apt install tesseract-ocr tesseract-ocr-jpn

# Windows
winget install UB-Mannheim.TesseractOCR
```

## クイックスタート

```bash
# API キーを設定
export ANTHROPIC_API_KEY="sk-ant-..."

# デスクトップのスクショを一括整理（確認モード）
ss sort ~/Desktop/ --dry-run

# 実際に整理
ss sort ~/Desktop/

# フォルダを監視して自動整理
ss watch ~/Desktop/

# OS 起動時に自動実行（launchd / systemd / タスクスケジューラ）
ss install
```

## コマンド一覧

### `ss sort`

```bash
ss sort ~/Desktop/screenshot*.png        # 複数ファイル
ss sort ~/Desktop/ --ext png,jpg         # フォルダ指定
ss sort ~/Desktop/ --dry-run             # ドライラン（移動しない）
ss sort ~/Desktop/ --no-llm              # OCRのみ（高速モード）
ss sort ~/Desktop/ --preview             # 対話的プレビュー確認
ss sort ~/Desktop/ --provider openai     # OpenAI 使用
ss sort ~/Desktop/ --model gpt-4o-mini
```

### `ss watch`

```bash
ss watch                   # 設定ファイルの watch_dir を監視
ss watch ~/Desktop/        # フォルダ指定
ss watch --dry-run         # ドライラン
```

### `ss config`

```bash
ss config show                         # 現在の設定を表示
ss config set llm.model gpt-4o-mini    # 値を変更
ss config edit                         # 対話的に設定編集
ss config path                         # 設定ファイルのパスを表示
```

### `ss install` / `ss uninstall`

```bash
ss install            # OS 起動時の自動実行を登録
ss uninstall          # 自動実行を解除
```

## 出力フォルダ構成

```
~/Pictures/Screenshots/
├── 2026/
│   ├── work/
│   │   ├── github/
│   │   ├── slack/
│   │   └── vscode/
│   ├── personal/
│   └── reference/
└── unclassified/
```

ファイル名: `2026-06-07_github_pull-request-review.png`

## 設定ファイル

`~/.config/screensort/config.toml`:

```toml
[llm]
provider = "anthropic"
model = "claude-haiku-4-5-20251001"
api_key_env = "ANTHROPIC_API_KEY"

[ocr]
backend = "tesseract"   # tesseract / apple_vision
language = "jpn+eng"

[paths]
output_dir = "~/Pictures/Screenshots"
watch_dir  = "~/Desktop"

[[rules.keyword]]
keywords = ["github", "pull request"]
folder   = "work/github"
```

## プラグイン

`screensort.classifier` エントリーポイントを実装すると、カスタム分類ロジックを追加できます:

```python
# my_plugin/classifier.py
def classify(ocr_text: str, cfg) -> dict:
    ...

# pyproject.toml
[project.entry-points."screensort.classifier"]
my_plugin = "my_plugin.classifier:classify"
```

## ライセンス

MIT
