# ADR-0009: sdist に配布に要るものだけを入れる

- ステータス: 承認
- 日付: 2026-12-15

## 背景

wheel は `pyproject.toml` の `tool.hatch.build.targets.wheel` で `django_er_mermaid/` だけに絞っていますが、sdist には設定がありませんでした。hatch の既定では、git で管理しているほぼすべてのファイルが sdist に入ります。そのため、`docs/`、`CLAUDE.md`、`.claude/`、`.github/`、`uv.lock` などの開発用の設定や文書と、動作確認用の `config/`、`data/`、`manage.py` まで配布していました。

## 決定

- `pyproject.toml` に `tool.hatch.build.targets.sdist` を足し、`include` に `django_er_mermaid/`、`README.md`、`README.en.md`、`LICENSE`、`pyproject.toml` を並べます。
- `README.en.md` はメタデータから参照されていないため、明示して入れます。
- wheel の設定は変えません。

## 結果

- sdist には、上の 5 つと、自動で作られる `PKG-INFO` が入ります。hatch は `.gitignore` を必ず sdist に入れるため、`.gitignore` も入ります。設定では外せません。
- sdist からはサンプルプロジェクトの起動やテストができません。これらは GitHub のリポジトリで扱います。
- インストール時に要るファイルを足すときは、`include` も直します。

## 検討した代替案

- hatch の既定のままにする: 利用者に要らない開発用の設定、AI ツールの設定、文書まで配布してしまいます。
- `docs/` だけを除外する: サンプルプロジェクトと開発用の設定が残ります。
