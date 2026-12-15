# ADR（アーキテクチャ決定記録）

設計上の判断を、その背景と結果とともに記録します。書き方は [ADR-0001](0001-record-architecture-decisions.md) を参照してください。

0002〜0005 は、既存の実装から読み取った判断を後から記録したものです。

| 番号 | タイトル | ステータス |
|------|----------|------------|
| [0001](0001-record-architecture-decisions.md) | ADR で設計判断を記録する | 承認 |
| [0002](0002-mermaid-erdiagram-output.md) | ER 図を Mermaid の erDiagram で出力する | 承認 |
| [0003](0003-db-type-from-connection.md) | カラムの型を接続中の DB バックエンドから取得する | 承認 |
| [0004](0004-default-scan-all-project-apps.md) | 対象アプリの既定値をプロジェクトの全アプリにする | 承認 |
| [0005](0005-deprecation-warnings-opt-in-bilingual.md) | 非推奨パターンの警告を Markdown へは任意で含め、日英で出す | 承認 |
| [0006](0006-documentation-language.md) | ドキュメントは日本語を既定にし、英語版も用意する | 承認 |
| [0007](0007-many-to-many-as-relation-only.md) | 多対多をリレーションだけで表し、属性とデータ辞書の行には出さない | 承認 |
| [0008](0008-entity-name-for-duplicate-models.md) | 同じ名前のモデルはアプリラベルを付けたエンティティ名にする | 承認 |
| [0009](0009-sdist-contents.md) | sdist に配布に要るものだけを入れる | 承認 |

## 新しい ADR の追加

1. [template.md](template.md) をコピーし、`連番-短い説明.md` という名前で保存します。
2. 上の表に行を追加します。
3. 過去の判断を覆すときは、古い ADR を消さずに、そのステータスを `ADR-YYYY により置き換え` に変えます。`YYYY` は新しい ADR の番号です。
