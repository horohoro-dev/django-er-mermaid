# 開発ガイド

## セットアップ

[uv](https://docs.astral.sh/uv/) を使います。Python のバージョンは `.python-version`（3.13）で固定しています。

```bash
uv sync --extra dev
```

動作確認用プロジェクト（`config/`）は `SECRET_KEY` を環境変数 `DJANGO_SECRET_KEY` から読みます。

```bash
export DJANGO_SECRET_KEY=dev
```

## 動作確認

サンプルアプリ（`data` と `catalog`）に対してコマンドを実行します。

```bash
uv run python manage.py generate_er --to-stdout
```

```bash
uv run python manage.py generate_er -w -j
```

2 つ目のコマンドは `docs/er-diagram.md` に書き出します。このファイルは生成物なので `.gitignore` で除外しています。

サンプルアプリの `data` と `catalog` には、同じ名前のモデル `Tag` があります。`-a` を付けない実行では両方のアプリが対象になるので、`Tag` は `data_Tag` と `catalog_Tag` の 2 つに分かれて出ます。`-a data` のように片方のアプリだけを指定すると、名前が重ならないので `Tag` のまま出ます。

```bash
uv run python manage.py generate_er --to-stdout -a data,catalog
```

## リント

```bash
uv run ruff check .
```

## テスト

```bash
DJANGO_SECRET_KEY=dev uv run python manage.py test
```

テストは `tests/` に置き、話題ごとに `tests/test_<話題>.py` というファイルに分けます。コマンドの出力は `tests/helpers.py` の `run_generate_er` で取得します。コマンドはデータベースに問い合わせないので、テストクラスは `SimpleTestCase` を使います。

## 変更履歴

利用者から見た変化（出力、オプション、配布物）は、`CHANGELOG.md`（日本語）と `CHANGELOG.en.md`（英語）に書きます。2 つは同じ構成に保ち、片方を直したらもう片方も直します。

- まだ公開していない変更は、次のバージョンの節に足します。出力が変わる変更は「出力が変わる変更」の小見出しに分けます。
- テストや開発用の文書だけの変更は書きません。
- バージョンを上げるときは、`pyproject.toml` の `version` と `django_er_mermaid/__init__.py` の `__version__` をそろえて変え、`uv lock` で `uv.lock` を合わせます。PyPI への公開とタグ付けは人が行います。

CHANGELOG は sdist に入れません（[ADR-0009](adr/0009-sdist-contents.md)）。

## サンプルアプリの内容

### `data`

`data/models.py` は、コマンドの出力を確かめるためのモデル集です。区分ごとに次のモデルがあります。

| 区分 | 主なモデル |
|------|------------|
| 基本的なリレーション | `Tag`、`Category`（自己参照）、`Author`、`Article`、`Profile`（一対一） |
| 多対多 | `ArticleTag`、`Book`、`BookTag`（明示的な中間テーブル）、`UserFollow`（`symmetrical=False`） |
| フィールド型の網羅 | `AllFieldTypes`、`MoreFieldTypes`、`UUIDModel`、`CustomPKModel`、`BigAutoPKModel`、`SmallAutoPKModel`、`GeneratedFieldModel` |
| フィールドのオプションと Meta | `FieldOptionsModel`、`MetaOptionsModel`、`EmptyModel`、`ModelWithLongName` |
| 汎用リレーション | `Attachment`、`ArticleWithAttachments`、`UserActivity` |
| 継承 | `TimestampMixin`（抽象）、`Post`、`Place` と `Restaurant`（多テーブル）、`PublishedArticle`（プロキシ） |
| `on_delete` の種類 | `OnDeleteCascade`、`OnDeleteProtect`、`OnDeleteSetNull`、`OnDeleteSetDefault`、`OnDeleteDoNothing` |
| 非推奨パターン | `DeprecatedForeignKeyUnique`、`DeprecatedUniqueTogether` |
| `help_text` の特殊文字 | `HelpTextSpecialChars`（`"`、`\|`、改行を含む `help_text` を持つ 3 フィールド） |
| アンチパターン | `AntiPattern*`（繰り返しカラム、EAV、巨大テーブル、循環参照、論理削除、文字列による多態、float の金額、カンマ区切りリスト、インデックス不足など） |

アンチパターンのモデルは今のところ検出対象ではなく、出力の見え方を確かめるために置いています。

### `catalog`

`catalog/models.py` は、別のアプリに同じ名前のモデルがあるときの出力を確かめるためのアプリです。

| モデル | 内容 |
|--------|------|
| `Tag` | `data.Tag` と同じ名前のモデル。フィールドは `name` だけです |
| `Product` | `catalog.Tag` への `ForeignKey` を持つモデル |

`-a data,catalog` で実行すると、2 つの `Tag` は `data_Tag` と `catalog_Tag` というエンティティになります。`-a data` だけなら名前は重ならないので、`Tag` のままです。

## 既知の課題

設計上の制約は[設計書の「制約と既知の挙動」](architecture.md#5-制約と既知の挙動)にまとめています。それ以外に、リポジトリ上で気づいた点を挙げます。

- `data/management/commands/generate_er.py` は初期の版のコマンドが残ったものです。同名のパッケージ版が優先されるため使われていません。
- `generate_er.py` のデータクラス `DeprecationWarning` は、Python 組み込みの `DeprecationWarning` と同じ名前です。
- `uv run ruff check .` で、`data/` の未使用 import が 4 件指摘されます。
- `pyproject.toml` の `readme` は `README.md`（日本語）を指しています。PyPI に公開すると説明文は日本語で表示されます（[ADR-0006](adr/0006-documentation-language.md)）。
