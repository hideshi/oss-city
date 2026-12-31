# OSSの街

[English](README.en.md)

[![OSSの街の紹介動画を見る](docs/git.png)](docs/oss-city-promo.mp4)

[▶ 紹介動画を見る（MP4）](docs/oss-city-promo.mp4)

**街を開く：** [Git](https://hideshi.github.io/oss-city/git.html) ・ [SQLite](https://hideshi.github.io/oss-city/sqlite.html) ・ [Zeptun](https://hideshi.github.io/oss-city/zeptun.html)

OSSの内部構造を3Dの街として見せる仕組みです。領域は街区、部品は建物、つながりは道路になります。見て回る、代表的な操作を荷物の動きで追う、解説を読みながら1棟ずつ建てる、の3通りで使えます。

- `skills/oss-map/` リポジトリを解析して地図を作るスキル
- `skills/oss-tour/` 地図に沿って1つずつ案内するスキル
- `.claude/skills/` Claude Codeが自動検出するためのスキル入口
- `.agents/skills/` Codex、Cursor、Antigravityが自動検出するためのスキル入口
- `scripts/build.py` 地図を検証し、行番号を引き、1枚のHTMLにまとめる（Python標準ライブラリのみ）
- `viewer/city.html` 3Dの街のひな形（three.js 0.180.0をCDNから読む）
- `viewer/puzzle.html` 前の版。`--view puzzle` で平面のパズルになる
- `docs/` 作成済みの街（`git.html`、`sqlite.html`、`zeptun.html`。ブラウザで開くだけで動く）。英語版は `docs/en/`
- `maps/sqlite/` SQLiteの地図（129か所、操作3つ）
- `maps/git/` Gitの地図（177か所、操作5つ、v2.98.0）
- `maps/zeptun/` [Zeptun](https://github.com/Noisemux/zeptun)の地図（99か所、操作5つ）。コメントが1行もない、公開されたばかりのZigのコードで試したもの
- `maps/<名前>/en/` 各地図の英語の訳文

## AIコーディングツールで別のOSSを街にする

このリポジトリをクローンし、そのフォルダをClaude Code、Codex、Cursor、Antigravityで開きます。対象OSSのリポジトリURLを渡して「このOSSを街にして」と頼むと、`oss-map` が自動選択の候補になります。確実に指定したい場合は、Claude Code、Cursor、Antigravityでは `/oss-map`、Codexでは `$oss-map` を指定してください。URLを会話に貼るだけでは、このリポジトリのスキルは読み込まれません。

```
git clone https://github.com/sqlite/sqlite
git -C sqlite checkout ad7e236b4ce94f315ffb04037a70b5d533b3656a
python3 scripts/build.py maps/sqlite sqlite -o docs/sqlite.html --alt en/sqlite.html

git clone https://github.com/git/git
git -C git checkout v2.98.0
python3 scripts/build.py maps/git git -o docs/git.html --alt en/git.html

git clone https://github.com/Noisemux/zeptun
git -C zeptun checkout ec93fcc
python3 scripts/build.py maps/zeptun zeptun -o docs/zeptun.html --alt en/zeptun.html
```

検証プログラムが確かめるのは、出典のファイルとシンボルが実在すること、つながり先があること、盤面に穴や重なりがないこと、どのピースも先に置いたピースにつながること、操作の行き先が実在する建物であることです。解説文の正しさは確かめません。

## 言語

地図は日本語で書いてあります。訳文は `maps/<名前>/<言語>/` に置き、同じidをキーにして文章だけ（名前、役割、解説、つながりの説明、操作の手順）を持たせます。場所、出典、つながり先は元の地図を使うので、訳文と元の地図で構造がずれることはありません。`--lang en` を付けると訳文に差し替わり、訳のないピースや、つながり先が合わないピースがあれば止まります。`--alt` は、別の言語のページへのリンクを付けます。

```
python3 scripts/build.py maps/git git -o docs/en/git.html --lang en --alt ../git.html
```

英語の訳文は、日本語からAIが訳したものです。用語は各OSSで使われている言い方に合わせましたが、英語話者の確認は受けていません。

## 推奨モデル

地図作り（`oss-map`）は、Claude Opus 5.6 か Claude Fable 5.2 を推奨します。コメントのないZeptunの地図を、両方のモデルに別々に一から作らせ、どちらも検証を通り、抜き取りで確かめた範囲では同等の正しさでした。他のモデルは試していません。

## 限界

- 決まった道順を再生するもので、対象のOSSの内部状態は計算しない。
- 解説と道順はAIが書いた。要点はソースと見比べたが、全文は確認していない。
- Zeptunの地図は、作者の確認を受けていない。主なLinux向けの経路だけを読んでおり、macOSとWindows向けのコードは載せていない。

## ライセンス

MIT License。[LICENSE](LICENSE)を参照。地図が解説している各OSS（SQLite、Git、Zeptun）は、それぞれのライセンスに従います。このリポジトリには、それらのコードは含まれていません。
