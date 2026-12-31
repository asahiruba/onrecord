# onrecord

**AIとの作業を、記録に残す。** AIエージェントのための追記専用の作業記録です。あなた自身の発言が引用されるまで、何も「承認済み」になりません。それを検査スクリプトが確かめます。

[English README](README.md)

![onrecord check が、書き換えられた記録、原文にない引用、誰も承認していない予定を検出している](assets/check.svg)

## 何が問題か

AIエージェントは、次のセッションのためにメモを残します（引継ぎファイル、メモリ、要約）。そのメモは、次の3つの形で実際とずれていきます。

- **「ユーザーが承認した」。** 「検討する」やレビューの提案が、決定として書かれます。
- **「確認済み」。** コードを書いただけで、動くはずだと書かれます。誰も実行していません。
- **履歴が整えられる。** 前の記録が今の話に合うように書き換えられ、過去にそう決めた理由が消えます。

次のエージェントや別のAIツールは、そのメモを事実として読みます。メモリのツールは、これを速くはしますが、正しくはしません。

onrecord は、そのための小さな記録形式と検査です。中身はリポジトリの中のMarkdownで、エージェントが書き、スクリプトが検査します。

## 検査すること

| | ルール | 検査の方法 |
|---|---|---|
| 1 | **追記専用。** 記録は編集も削除もしません。訂正は新しい記録で行い、どれを置き換えたかを書きます。 | git の履歴（`E07`） |
| 2 | **決めるのは人だけ。** decision には人の発言をそのまま引用します。 | 引用があること。原文を保存していれば、その中に引用があること（`E03`、`E04`）。ほかのエージェントから頼まれたエージェントは書けません（`E10`） |
| 3 | **「確認済み」は確かめたことだけ。** 作業の記録では、実行や観察で確かめたことと、主張しているだけのことを分けます。 | 2つの見出しがあり、どちらも書かれていること（`E02`） |
| 4 | **予定には承認が必要。** 予定の項目には、根拠の decision を書きます。 | id が decision を指していること（`E05`） |
| 5 | **レビューは意見。** レビューは、decision で取り上げられるまで「判断待ち」です。 | `STATUS.md` に表示 |
| 6 | **秘密情報を書かない。** | 鍵やトークンを検出（`E08`） |

同じスクリプトが `STATUS.md` も作ります。人の判断が必要なもの、まだ確認されていないこと、各トピックの現状が載ります。エージェントがセッションの最初に読むのは、このファイル1つです。

## 始め方

必要なのは Python 3.9 以上と git だけです。ほかに何もインストールしません。

```sh
git clone https://github.com/asahiruba/onrecord
python3 onrecord/onrecord.py init path/to/your/project --lang ja
```

`init` はプロジェクトに次のものを加えます。ほかは変更しません。

```text
AGENTS.md                      短いルール（約1,900字）。すでにあれば、そのファイルに追加します
CLAUDE.md, GEMINI.md           AGENTS.md への案内。ないときだけ作ります
.onrecord/onrecord.py          ツールのコピー。エージェントもCIも、インストールなしで実行できます
.onrecord/FORMAT.md            記録形式の全体。必要なときだけ読みます
.onrecord/config.json
.github/workflows/onrecord.yml プッシュのたびに検査し、STATUS.md を更新します
record/STATUS.md
```

Windows では、`python3` の代わりに `python` か `py` を使い、`init` に `--cmd "python .onrecord/onrecord.py"` を付けます。

これらをコミットし、あとは普段どおりに作業します。`AGENTS.md` を読むエージェントが、記録を付け始めます。あとで新しい版にするときは、このリポジトリを更新して `init` をもう一度実行します。

## 記録の例

```markdown
---
id: 20260210T0915-k3p9
type: work
title: 前処理スクリプトに外れ値の除外を追加
by: {tool: Claude Code, model: claude-opus}
date: 2026-02-10T09:15+09:00
---
## 依頼
平均を取る前に、温度ログの明らかな外れ値を除く。
## 実施内容
`src/preprocess.py` に `filter_outliers()` を追加した。
## 確認済み
- `sample_100.csv` で実行：100行のうち1行を除外。03:12 の 85 °C の値。
- `pytest tests/test_preprocess.py`：6件成功。
## 未確認
- 全40ファイルでの動作。
## 未解決
- 全データではまだ実行していない。
```

種類は `work`（作業）、`decision`（判断）、`review`（レビュー）、`note`（メモ）、`checkpoint`（まとめ）の5つです。decision は次のように書きます。

```markdown
## 判断
指摘1（チャンネルごとのしきい値）を採用する。指摘2は採用しない。
## 発言
> しきい値はチャンネルごとにして。dropped.csv はそのままでいい、最新の実行しか見ないから。
```

## コマンド

```sh
python3 .onrecord/onrecord.py new work --topic sensor-filter --title "外れ値の除外を追加" --by "Claude Code/claude-opus"
python3 .onrecord/onrecord.py check      # エラーがあれば終了コード 1。--json も使えます
python3 .onrecord/onrecord.py status     # record/STATUS.md と時系列を作り直す
python3 .onrecord/onrecord.py report     # 記録から「AI利用の記録」を作る
```

`report` は、使ったツール、すべての判断と人の発言、未確認のまま残っていることを一覧にします。AIをどう使ったかの開示を求められる場面（卒業論文、論文、納品物）で使えます。

`onrecord` というコマンドで使いたいときは、`pip install git+https://github.com/asahiruba/onrecord` でも入ります。

## 対応するエージェント

シェルを使えるエージェント（Claude Code、Codex、Gemini CLI など、`AGENTS.md` を読むもの）は、`new` と `check` を自分で実行できます。

GitHub のリポジトリに書き込めるチャットアプリでも記録できます。`.onrecord/FORMAT.md` を見てファイルを直接書き、検査は GitHub Actions が行います。安全上の注意を含め、[docs/chat-apps.md](docs/chat-apps.md) を読んでください。

[Paseo](https://paseo.sh) や git worktree で複数のエージェントを同時に使うときは、準備・引き継ぎ・合流の方法を [docs/paseo.ja.md](docs/paseo.ja.md) にまとめています。

これまでに試したこと：この形式の前の版を、実際の研究プロジェクトで2週間使い、ChatGPT と Claude が117件の記録を書きました。今の版は、テストで確かめてあり、このリポジトリ自身の記録（[`record/`](record/STATUS.md)）にも使っています。上に挙げたすべてのエージェントで試したわけではありません。

## できないこと

- **検査するのは形式と整合性で、内容の正しさではありません。** 「確認済み」の一覧があることは分かりますが、テストが本当に通ったかは分かりません。
- **原文もエージェントが書きます。** 引用の検査は、言い換えやずれを見つけます。2つのファイルを両方でっち上げるエージェントは止められません。
- **追記専用は git に頼っています。** 履歴を書き換えられる人は回避できます。main ブランチを保護してください。
- **エージェントは指示を無視することがあります。** 検査は、書かれた後にCIで見つけるもので、書き込み自体は止めません。

設計の理由は [docs/design.md](docs/design.md)（英語）、各ルールの例と直し方は [docs/rules.md](docs/rules.md)（英語）にあります。

## メモリのツールとの違い

メモリのツールは、セッションを自動で取り込み、エージェントが思い出すのを助けます。onrecord はそれをしません。記録するのは区切りだけで量はずっと少なく、その代わりにルールを守らせて、書いてあることを信頼できるようにします。両方を一緒に使えます（思い出すためのメモリと、何が決まり何が証明されたかの onrecord）。

## 開発とセキュリティ

[CONTRIBUTING.md](CONTRIBUTING.md) と [SECURITY.md](SECURITY.md) を見てください。ツールは依存なしの1ファイルで、テストは `python3 -m unittest discover -s tests` で動きます。

## ライセンス

[MIT](LICENSE)
