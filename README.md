# django-er-mermaid

**日本語** | [English](README.en.md)

Django のモデル定義から、Mermaid 形式の ER 図とデータ辞書を生成します。

## 特徴

- **Mermaid ER 図**：ER 図を Mermaid 記法で出力します。フィールドの `help_text` は注釈として載せます
- **データ辞書**：モデルごとにフィールドの一覧表を作ります。列は型、主キー（PK）、外部キー（FK）、NULL を許すか、一意制約、説明です
- **非推奨パターンの警告**：`ForeignKey(unique=True)` と `unique_together` の 2 つの書き方を検出します
- **出力先を選べる**：ファイルにも標準出力にも書き出せます

> カラムの型は、接続中のデータベースから取得します。使っているデータベース（SQLite、PostgreSQL など）によって、表示される型が変わります。下の出力例は PostgreSQL の場合です。

## インストール

```bash
pip install django-er-mermaid
```

`INSTALLED_APPS` に `django_er_mermaid` を追加します。

```python
INSTALLED_APPS = [
    'django_er_mermaid',
    # ... その他のアプリ
]
```

## 使い方

### 基本

```bash
# docs/er-diagram.md に ER 図を出力（デフォルト）
python manage.py generate_er

# 出力先のファイルを指定
python manage.py generate_er -o output.md

# 標準出力に表示
python manage.py generate_er --to-stdout
```

### 対象アプリを絞る

```bash
# 1 つのアプリ
python manage.py generate_er -a myapp

# 複数のアプリ（カンマ区切り）
python manage.py generate_er -a app1,app2,app3
```

`-a` を省略すると、Django 標準アプリ（`admin`、`auth`、`contenttypes`、`sessions`、`messages`、`staticfiles`）とこのパッケージ自身を除いた、すべてのアプリが対象になります。

`-a` には、モジュール名（`django.contrib.auth` など）ではなく、アプリラベル（`auth` など）を指定します。存在しないラベルが 1 つでもあると、ファイルを書き出さずに、そのラベルを示すエラーで終わります。

### 非推奨パターンの警告

```bash
# 警告を Markdown にも含める
python manage.py generate_er -w

# 警告を日本語で出力する
python manage.py generate_er -w -j
```

次の非推奨パターンを検出します。

- `ForeignKey(unique=True)` → 代わりに `OneToOneField` を使う
- `unique_together` → 代わりに `UniqueConstraint` を使う

警告は `-w` の有無にかかわらずコンソールに表示されます。`-w` を付けると、出力する Markdown の先頭にも警告の表が入ります。

### 同じ名前のモデル

別のアプリに同じ名前のモデルがあるときは、そのモデルだけエンティティ名を `アプリラベル_モデル名`（例: `catalog_Tag`）にします。リレーションの両端とデータ辞書の見出しにも同じ名前を使います。名前が重なるかどうかは、出力するモデルと、そのリレーションの参照先のモデル（対象アプリの外のモデルも含む）を合わせて判定します。名前が重ならないモデルは、モデル名だけです。

## 出力例

### ER 図（Mermaid）

```mermaid
erDiagram
    User {
        bigint id PK
        varchar username "Username for login"
        varchar email "Email address"
    }
    Profile {
        bigint id PK
        bigint user_id FK
        text bio "User biography"
    }
    Profile ||--|| User : "user"
```

### データ辞書

#### User

| Field | Type | PK | FK | Null | Unique | Description |
|-------|------|----|----|------|--------|-------------|
| id | bigint | ✓ |  |  |  |  |
| username | varchar |  |  |  | ✓ | Username for login |
| email | varchar |  |  |  |  | Email address |

ER 図とデータ辞書の見出しと表の列名（Field、Type など）は、`-j` を付けても英語のままです。

## オプション

| オプション | 短縮形 | 説明 |
|------------|--------|------|
| `--apps` | `-a` | 対象アプリ（カンマ区切り）。省略時は Django 標準アプリとこのパッケージを除くすべてのアプリ |
| `--output` | `-o` | 出力ファイルのパス。省略時は `docs/er-diagram.md` |
| `--to-stdout` |  | ファイルではなく標準出力に表示する |
| `--include-warnings` | `-w` | 非推奨パターンの警告を Markdown に含める |
| `--japanese` | `-j` | 警告を日本語で出力する（コンソール表示と、`-w` 指定時の Markdown） |

## ドキュメント

- [設計書](docs/architecture.md)
- [ADR（アーキテクチャ決定記録）](docs/adr/README.md)
- [開発ガイド](docs/development.md)

## 動作要件

- Python 3.13 以上
- Django 5.0 以上

## ライセンス

MIT ライセンスです。詳しくは [LICENSE](LICENSE) を参照してください。

## クレジット

このプロジェクトは、Andryo Marzuki 氏の [django-erd-generator](https://pypi.org/project/django-erd-generator/) を参考にしています。
