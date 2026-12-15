---
name: tasks-to-issues
description: 設計文書、タスクの一覧、見つけた不具合を、1つの PR で終わる大きさの GitHub の issue に分けて登録する。各 issue に要件、完了要件、対象外、依存する issue を書き、issue-loop が着手できる形にする。「タスクを issue にして」「issue に分けて」「/tasks-to-issues」で使う。
---

# タスクを issue に分ける

設計文書、タスクの一覧、見つけた不具合を、issue-loop が1つずつ進められる issue に分けます。タスクの一覧の1行だけでは実装の前提が足りないので、issue には要件と完了要件を細かく書きます。

issue-loop は、issue と設計文書から決められないことに当たると、その issue に `loop:needs-human` を付けて止まります。設計の判断は、issue を登録する前に人と決めておきます。

## 手順

1. **元の文書を読む。** 指定された文書と、次を読む。
   - CLAUDE.md
   - `docs/architecture.md`（構成と処理の流れ、制約と既知の挙動）
   - `docs/adr/` の ADR（これまでの設計の決定）
   - `docs/development.md`（動作確認、テスト、既知の課題）
   - 変える対象のコード（`django_er_mermaid/management/commands/generate_er.py` など）
   - すでにある issue。次のコマンドで一覧を取り、重ならないかを見る。

     ```bash
     gh api "repos/{owner}/{repo}/issues?state=all&per_page=100" \
       --jq '.[] | select(.pull_request | not) | {number, title, state}'
     ```

   不具合を issue にするときは、サンプルアプリに対して `DJANGO_SECRET_KEY=dev uv run python manage.py generate_er --to-stdout` を動かして再現するかを確かめる。

2. **分ける。** 1つの issue は1つの PR で終わる大きさにする。
   - 目的が1つで、レビューで全体を読み切れる量（変えるファイルが20前後まで）にする。
   - テストの土台、サンプルアプリのモデルの追加、コマンドの処理の変更は、互いに依存するなら別の issue に分ける。
   - 先に要るものを依存として書く。依存のない issue は、ループが並列に進める。

3. **決まっていないことを人に尋ねる。** 次のものは、issue に「実装で決める」「ADR を足して決める」と書かず、登録する前に人に選んでもらう。
   - 出力の形が変わる選択（エンティティの名前の付け方、何を図に出すか、など）
   - ADR を足すような設計の決定
   - 選択肢が複数あり、issue と設計文書から1つに決められないもの

   選択肢ごとに、何が変わるか（出力、既存の利用者への影響、手間）を添えて尋ねる。人が決めたことは、本文の「要件」に「メンテナーと相談して次のように決めました」と書く。コードの書き方だけの選択（置き換える文字、判定の条件など）は、理由を添えて自分で決めて書いてよい。

4. **本文を書く。** `.github/ISSUE_TEMPLATE/task.yml` と同じ見出しにする。issue-loop は「### 依存する issue」の見出しの下の `#番号` を読むので、見出しの文字を変えない。

   ```markdown
   ### 背景

   <なぜ要るか。不具合なら、再現の手順と結果。コードを読んで判断しただけで再現していなければ、そう書く>

   ### 要件

   - <作るもの、変えるもの。ファイル、関数、オプションの名前>

   ### 完了要件

   - [ ] <テストかコマンドで確かめられる条件>

   ### 対象外

   - <この issue ではやらないこと>

   ### 依存する issue

   #12, #13（なければ「なし」）

   ### 参照する設計文書

   - docs/architecture.md の 4.4
   ```

   - 完了要件は、テストやコマンドで確かめられる形にする（例：「`DJANGO_SECRET_KEY=dev uv run python manage.py test` が通る」「`run_generate_er("-a", "data")` の出力に `Book }o--o{ Author : "authors"` がある」）。「Mermaid で描画できる」のように目で見ないと分からない条件は、出力に含まれる文字列の条件に言い換える。
   - ruff の検査は、issue-loop の「検査」でどの issue にも行うので、完了要件に書かない。
   - テストは、置くファイルを `tests/test_<話題>.py` のように issue ごとに決めて要件に書く。issue どうしで同じファイルを指定しない。並列に進めたときに衝突するため。置き方は `docs/development.md` の「テスト」の節に従う。
   - 確かめるためにモデルが要るときは、どのアプリ（`data` か、新しいサンプルアプリか）に、どんな名前とフィールドで置くかを要件に書く。
   - 新しい ADR を足す issue には、番号を先に割り振って書く（例：`docs/adr/0007-<短い説明>.md`）。並列に進める issue どうしで番号がぶつからないようにする。今の最大の番号は `docs/adr/README.md` の一覧で確かめる。
   - コマンドのオプションや出力を変える issue には、`README.md`、`README.en.md`、`docs/architecture.md` を合わせて直すことを完了要件に入れる（CLAUDE.md の「ドキュメント」）。
   - 設計文書の内容は、要る部分を要約して書き、章を参照に挙げる。設計にないことを足さない。
   - 公開リポジトリなので、アカウント ID、メールアドレス、秘密の値を書かない。
   - 書いた本文は、`ja-text-communication` と `stop-ai-slop-jp` のスキルで校正する。

5. **人に確かめる。** 登録する前に、題名、依存、完了要件の数、付けるラベルを表にして見せ、了承を得る。issue の作成は公開リポジトリへの書き込みなので、了承なしに作らない。

6. **登録する。** 依存される側から順に作り、作った番号で後の issue の「依存する issue」を埋める。ラベルは、不具合なら `bug`、機能の追加や土台なら `enhancement` を付け、ループに渡すものには `loop:ready` も付ける。

   ```bash
   gh api repos/{owner}/{repo}/issues -f title="<日本語の題名>" -F body=@<本文のファイル> \
     -f 'labels[]=bug' -f 'labels[]=loop:ready' --jq '{number, url: .html_url}'
   ```

   すぐにループへ渡したくない issue には `loop:ready` を付けない。クラウドのセッションでは `gh issue create` が使えないので、`gh api`（REST）で作る。

   作ったあと、ループが依存を読めるかを確かめる。

   ```bash
   gh api "repos/{owner}/{repo}/issues?state=open&labels=loop:ready&per_page=100" \
     --jq '.[] | select(.pull_request | not) | "#\(.number) \(.body | capture("### 依存する issue\\n\\n(?<d>[^\\n]+)").d)"'
   ```

7. **報告する。** 作った issue の番号と題名、依存の関係、`loop:ready` を付けなかったものとその理由、人と決めたことを伝える。
