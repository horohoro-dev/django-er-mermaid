# 設計書

django-er-mermaid の構成と処理の流れをまとめます。記載内容は `django_er_mermaid/management/commands/generate_er.py` の現行実装に基づきます。

## 1. 概要

Django の管理コマンド `generate_er` を 1 つ提供するパッケージです。インストール済みアプリのモデル定義を Django のアプリレジストリ（`django.apps.apps`）から読み取り、次の 3 つを Markdown にまとめて出力します。

1. 非推奨パターンの警告（`-w` 指定時のみ）
2. Mermaid の `erDiagram` 記法による ER 図
3. データ辞書（モデルごとのフィールド一覧表）

データベースに対してクエリは発行しません。ただし型名の解決には接続中のデータベースバックエンドを使います（[ADR-0003](adr/0003-db-type-from-connection.md)）。

## 2. リポジトリ構成

| パス | 役割 |
|------|------|
| `django_er_mermaid/` | 配布するパッケージ本体。wheel に含まれるのはこのディレクトリだけです（`pyproject.toml` の `tool.hatch.build.targets.wheel`）。sdist に含まれるのは、このディレクトリと `README.md`、`README.en.md`、`LICENSE`、`pyproject.toml` です。ほかに、hatch が自動で入れる `PKG-INFO` と `.gitignore` も入ります（`tool.hatch.build.targets.sdist`、[ADR-0009](adr/0009-sdist-contents.md)） |
| `django_er_mermaid/management/commands/generate_er.py` | 管理コマンドの実装。ロジックはすべてこのファイルにあります |
| `config/` | 動作確認用の Django プロジェクト設定 |
| `data/` | 動作確認用のサンプルアプリ。フィールド型、リレーション、非推奨パターン、アンチパターンを一通り含むモデルを置いています |
| `catalog/` | 動作確認用の 2 つ目のサンプルアプリ。`data` と同じ名前のモデル `Tag` を置き、名前が重なったときの出力を確かめます |
| `data/management/commands/generate_er.py` | 初期の版のコマンド。パッケージ版と同じ名前です。Django は `INSTALLED_APPS` で先に書かれたアプリのコマンドを優先するので、実際に動くのは `django_er_mermaid` 側です（[開発ガイド](development.md#既知の課題)を参照） |
| `main.py` | `uv init` が生成したひな形。コマンドとは無関係です |
| `manage.py` | 動作確認用プロジェクトの管理スクリプト |

## 3. コマンドの処理フロー

```mermaid
flowchart TD
    A[handle] --> B[_parse_apps<br>対象アプリを決定]
    B --> C[_get_output_path<br>出力先を決定]
    C --> D[_check_deprecations<br>非推奨パターンを検出]
    D --> E{警告あり?}
    E -- はい --> F[コンソールに警告を表示]
    E -- いいえ --> G
    F --> G[_generate_mermaid_with_helptext<br>ER 図を生成]
    G --> H[_generate_data_dictionary<br>データ辞書を生成]
    H --> I{-w かつ警告あり?}
    I -- はい --> J[_generate_warnings_markdown<br>警告表を先頭に追加]
    I -- いいえ --> K
    J --> K{出力先}
    K -- ファイル --> L[親ディレクトリを作成して UTF-8 で書き込み]
    K -- 標準出力 --> M[stdout に書き出し]
```

## 4. 各処理の詳細

### 4.1 対象アプリの決定（`_parse_apps`）

- `-a` 指定時: カンマで分割し、前後の空白を除いたアプリラベルの一覧を使います。空の要素（`data,` の末尾など）は捨てます。
- 省略時（`_get_all_project_apps`）: `apps.get_app_configs()` の全アプリから、`EXCLUDED_APPS`（`admin`、`auth`、`contenttypes`、`sessions`、`messages`、`staticfiles`）と `django_er_mermaid` 自身を除きます。
- `handle` の最初（`Target apps:` を表示する前）に `_validate_app_labels` が、各ラベルを `apps.get_app_config` で確かめます。存在しないラベルが 1 つでもあれば、存在しないラベルをすべて含む `CommandError` を送出して終わります。メッセージには、モジュール名ではなくアプリラベルで指定することも書きます。出力ファイルはこの時点では書き出されません。

除外はアプリラベル（`AppConfig.label`）で判定します。サードパーティアプリ（`rest_framework` など）は除外されません。出力に入れたくなければ `-a` で対象を指定します。

### 4.2 モデルの取得（`_get_models`）

- `app_config.get_models()` で取得します。抽象モデルはここに含まれません。
- プロキシモデル（`Meta.proxy = True`）はテーブルを持たないため除外します。
- 多テーブル継承の子モデルは含まれます。`get_fields()` は親のフィールドも返すため、子エンティティには親のカラムも並びます。

### 4.3 型名の解決（`_get_field_data_type`）

1. `field.cast_db_type(connection)` で、接続中のバックエンドにおける DB 型を取得します。
2. Mermaid の属性型は空白を含められないため、小文字にして空白を `_` に置き換え、`(` 以降（`varchar(255)` の長さ指定など）を取り除きます。
3. 取得できない場合（`None` や例外）は、フィールドクラス名を小文字にしたもの（例: `MyField` なら `myfield`）を使います。

| フィールド | SQLite | PostgreSQL |
|------------|--------|------------|
| `BigAutoField` | `integer` | `bigint` |
| `DateTimeField` | `text`（`datetime` 型を持たないため） | `timestamp_with_time_zone` |
| `PositiveIntegerField` | `integer_unsigned` | `integer` |

### 4.4 ER 図の生成（`_generate_mermaid_with_helptext`）

#### エンティティ名

エンティティ名にはモデルのクラス名を使います。ただし、クラス名が同じモデルが複数あるときは、そのモデルだけ `アプリラベル_モデル名`（例: `data_Tag`、`catalog_Tag`）にします（[ADR-0008](adr/0008-entity-name-for-duplicate-models.md)）。

- 重なりは `_find_duplicate_names` が、出力するモデルと、それらのリレーションの参照先のモデルを合わせた集合で判定します。参照先には対象アプリの外のモデル（`auth.User` など）も含みます。
- 名前は `_entity_name` が決めます。エンティティ、リレーションの両端、データ辞書の見出しと並び順は、すべてこの名前を使います。

同じモデルでも、対象アプリによって名前が変わります。`data.Tag` は `-a data` では `Tag`、`-a data,catalog` では `data_Tag` です。

#### エンティティ

各エンティティには、`get_fields()` が返すフィールドのうち、次のすべてを満たすものを属性として並べます。

- `GenericForeignKey` でも `GenericRelation` でもない
- `attname` を持つ（逆参照のフィールドは `attname` を持たないので、ここで除かれる）
- `ManyToManyField` ではない（対応するカラムがないため。関係は次のリレーションで表し、自動で作られる中間テーブルはエンティティにしない。[ADR-0007](adr/0007-many-to-many-as-relation-only.md)）

属性の書式は `型 カラム名 キー "help_text"` です。キーと `help_text` は、該当しなければ省き、残った要素を空白 1 つでつなぎます。

- カラム名には `attname` を使います。外部キーは `author_id` のように `_id` 付きになります。
- キーは主キーなら `PK`、`related_model` を持てば `FK`、両方なら `PK,FK` です。
- `help_text` があれば二重引用符で囲んでコメントにします。コメントの中の `"` は `'` に、改行（`\r\n`、`\n`、`\r`）は空白 1 つに置き換えます。

#### リレーション

モデル自身が定義しているリレーションのフィールド（`ForeignKey`、`OneToOneField`、`ManyToManyField`）ごとに 1 行出力します。`related_name` などでできる逆参照は出しません。左がフィールドを持つ側、右が参照先です。

| 種類 | 条件 | 記法 | 意味 |
|------|------|------|------|
| 多対一 | `null=False` | `}o--\|\|` | 子は 0 件以上、親は必ず 1 件 |
| 多対一 | `null=True` | `}o--o\|` | 子は 0 件以上、親は 0 または 1 件 |
| 一対一 | | `\|\|--\|\|` | 双方が 1 件 |
| 多対多 | | `}o--o{` | 双方が 0 件以上 |

子の側を常に `}o`（0 件以上）とするのは、子の最小件数をデータベースの制約で強制できないためです。

一対一と多対多では、2 つのエンティティ名を名前順に並べた組とフィールド名が同じ行を、2 回目からは出力しません。

### 4.5 データ辞書の生成（`_generate_data_dictionary`）

- エンティティ名の昇順で並べ、モデルごとに `## エンティティ名` の見出しを付けます。見出しは ER 図のエンティティ名と同じで、名前が重なるモデルは `## アプリラベル_モデル名` になります。並びは大文字と小文字を区別した文字コード順なので、`catalog_Tag` のように小文字で始まる名前は後ろに来ます。
- モデルの docstring を説明文として出します。ただし docstring が `クラス名(` で始まる場合は出しません。Django は docstring のないモデルに `ModelName(id, name, ...)` という docstring を自動で付けます。この自動の docstring を説明文と取り違えないための条件です。`Author model` のようにクラス名で始まっても `(` が続かない docstring は、人が書いた説明文として出します。判定にはエンティティ名ではなくクラス名を使うので、名前が重なるモデルでも同じように判定します。
- 対象フィールドの条件は ER 図と同じです。
- PK、FK、Null、Unique の各列は、該当すれば `✓` を入れます。
- Description の列には `help_text` を入れます。表の列がずれないよう、`|` は `\|` に、改行（`\r\n`、`\n`、`\r`）は `<br>` に置き換えます。

### 4.6 非推奨パターンの検出（`_check_deprecations`）

| キー | 検出条件 | 推奨 |
|------|----------|------|
| `unique_together` | `Meta.unique_together` が空でない | `Meta.constraints` と `UniqueConstraint` |
| `fk_unique` | `OneToOneField` 以外の `ForeignKey` で、`unique=True` | `OneToOneField` |

メッセージは `WARNING_MESSAGES` に英語（`en`）と日本語（`ja`）で持ち、`-j` で日本語を選びます。検出結果はコンソールに常に表示し、`-w` 指定時だけ Markdown にも含めます（[ADR-0005](adr/0005-deprecation-warnings-opt-in-bilingual.md)）。

### 4.7 出力（`handle`）

Markdown は次の順で連結します。

````text
[非推奨パターンの警告]   ← -w かつ警告ありのときだけ
---
# ER Diagram
```mermaid ... ```
---
# Data Dictionary
## エンティティ名 ...
````

ファイル出力では親ディレクトリを自動で作り、UTF-8 で書き込みます。

## 5. 制約と既知の挙動

- 自動で作られる多対多の中間テーブルは、エンティティとして出力されません。`through` で明示した中間モデルは通常のモデルとして出力されます。
- 非推奨パターンの警告では、名前が重なるモデルにもアプリラベルを付けず、クラス名だけを表示します。
- `help_text` が遅延翻訳文字列（`gettext_lazy`）の場合は、コマンド実行時の言語で文字列化されます。
