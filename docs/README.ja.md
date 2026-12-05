# Paper Fetch：Codex で DOI から論文の全文 PDF と XML を取得

[English](../README.md) · [简体中文](README.zh-CN.md) · **日本語** · [한국어](README.ko.md)

Codex に DOI を送ると、契約やオープンアクセスの範囲で Elsevier、Wiley、Springer Nature の論文をダウンロードできます。Zotero Desktop と Zotero プラグインを併用すれば、指定したコレクションのうち本文 PDF がない文献だけを対象に、確認済みの PDF を元のアイテムに添付できます。

Springer Nature の書誌情報を取得するには `--format metadata` を指定します。専用の Metadata API キーで DOI が一致する JSON レコードを保存します。全文ではありません。

Zotero の個人ライブラリにある雑誌論文について、DOI が一致する Springer の書誌情報で空欄のみを補完できます。

## チャットからインストール

> GitHub リポジトリ KevinZhangYY/paper-fetch-codex から paper-fetch@paper-tools をインストールしてください。

インストール後は Codex で新しいチャットを開いてください。コマンドラインからもインストールできます。

```sh
codex plugin marketplace add KevinZhangYY/paper-fetch-codex
codex plugin add paper-fetch@paper-tools
```

## AI で読むための構造化 XML

Codex に「DOI <論文の DOI> の全文 XML をダウンロードして」と伝えてください。既定は PDF です。両方を指定すれば別々に保存できます。XML には配布元が提供する節、段落、参考文献、表が保持され、AI で読みたい箇所を抽出しやすくなります。

Elsevier は登録済みのキーで Article Retrieval API に全文 XML を要求します。Springer Nature は設定済みの Open Access キーと契約済みの TDM キーを順に試し、次に Europe PMC を検索します。`--format xml --springer-api oa` または `tdm` を指定すると公式 API のみを使い、キーがない場合は入力画面が開きます。Wiley など他の出版社については、Europe PMC で DOI に一致する公開 JATS 全文を検索します。収録状況と版は論文によって異なります。DOI と構造化された本文を照合し、メタデータや抄録、PDF からの変換結果は代用しません。XML のみなら Poppler は不要です。Europe PMC は既定で毎分12リクエストまでです。

## 使い方

- **論文を1件取得する：**「DOI <論文の DOI> の全文 PDF をダウンロードフォルダに保存して」
- **コレクションを補完する：**「Zotero の <コレクション名> で本文 PDF がない文献にだけ全文を添付して。取得できなかった文献は一覧にして」

Crossref で出版社を特定し、Elsevier Article Retrieval API、Wiley TDM API、または Springer Nature の公式 PDF リンクから取得します。全文へのアクセス可否は出版社の許諾、購読契約、公開状況によります。保存前に PDF の構造、最初のページの DOI またはタイトル、書誌情報のページ範囲（記載がある場合）、末尾まで収録されているかを確認します。1ページの論文やスキャン資料では目視確認が必要な場合があります。

## キーの設定と動作環境

インストール時には設定画面は開きません。Elsevier または Wiley のキーが必要で未設定の場合だけ、ダウンロード中に入力画面が開きます。**保存并继续下载**（保存してダウンロードを続行）を押すと、同じ論文の取得が再開します。Springer Nature の PDF にキーは不要です。変更するには Codex に「Paper Fetch のキー設定を開いて」と伝えてください。キーはチャットに貼り付けないでください。

Tkinter を含むデスクトップ版 Python 3.9 以降、PATH 上の Poppler（`pdfinfo`、`pdftotext`）、ハードリンクを使える保存先が必要です。macOS ではログインキーチェーンを使用します。Windows と Linux では Python の `keyring` と対応するシステムの資格情報ストアが必要です。環境変数が優先され、アンインストール後も保存したキーは残ります。

## 一括取得とリクエスト制限

1分あたりの既定の上限は Wiley 5件、Elsevier 12件、Springer Nature 6件、Crossref 20件です。同じ OS ユーザーのプロセス間で制限を共有します。HTTP 429 を受けた場合はそのサービスへのリクエストを最低10分停止し、指定された再試行時刻や割り当てのリセット時刻がそれより遅ければ、その時刻を優先します。再起動しても待機期間は維持されます。`PAPER_FETCH_<SERVICE>_RPM` に小さい正の整数を設定すると上限を下げられます（例：`PAPER_FETCH_WILEY_RPM=2`）。他のユーザー、ツール、端末からの通信は集計対象外です。
