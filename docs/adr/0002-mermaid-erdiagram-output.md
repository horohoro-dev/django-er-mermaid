# ADR-0002: ER 図を Mermaid の erDiagram で出力する

- ステータス: 承認（既存実装から記録）
- 日付: 2026-12-15

## 背景

参考にした [django-erd-generator](https://pypi.org/project/django-erd-generator/) を含め、ER 図の出力形式には Graphviz（DOT）、PlantUML、画像ファイルなどの選択肢があります。利用者は生成した ER 図をリポジトリに置き、仕様書として読むことを想定しています。

## 決定

ER 図は Mermaid の `erDiagram` 記法で出力し、データ辞書と合わせて 1 つの Markdown ファイルにまとめます。

- フィールドの `help_text` を属性のコメントとして載せます。
- 多対一の子側は、データベースで最小件数を強制できないため常に `}o`（0 件以上）とし、親側は `null=False` なら `||`、`null=True` なら `o|` にします。

## 結果

- GitHub や GitLab では Markdown 内の Mermaid がそのまま図として表示されるため、画像を生成する手順や Graphviz などの外部ツールが要りません。
- テキストなので差分を確認できます。
- 一方で、Mermaid の構文に合わせるため型名の空白を `_` に置き換える必要があり、`help_text` 内の `"` はそのままだと構文を壊します。
- モデル数が多いと、Mermaid の自動レイアウトでは図が読みにくくなります。

## 検討した代替案

- Graphviz（DOT）: 配置の自由度は高い一方、表示するには画像への変換が必要です。
- PlantUML: 表示に Java かサーバーが必要です。
