# Paper Fetch for Codex — download research PDFs and full-text XML by DOI

**English** · [简体中文](docs/README.zh-CN.md) · [日本語](docs/README.ja.md) · [한국어](docs/README.ko.md)

Paste a DOI into Codex to download a full-text PDF from Elsevier, Wiley or Springer Nature using your existing access. With Zotero Desktop and the Zotero plugin, you can also fill gaps in a collection: skip papers that already have a PDF and attach verified files to their original records.

For Springer Nature bibliographic metadata, ask “Get the Springer metadata for DOI …” or use `--format metadata`. A separate local Metadata API Key field is used. The result is a DOI-matched JSON record, not full text.

With Zotero Desktop you can also ask to fill missing bibliographic fields on an existing personal-library journal article from a matching Springer DOI. Existing values are preserved.

## Install in one message

> Install paper-fetch@paper-tools from the GitHub repository KevinZhangYY/paper-fetch-codex.

Start a new Codex chat after installation. If you prefer the command line:

```sh
codex plugin marketplace add KevinZhangYY/paper-fetch-codex
codex plugin add paper-fetch@paper-tools
```

## Structured XML for AI reading

Ask Codex: “Download the full-text XML for DOI <your DOI>.” PDF remains the default; request both formats to get separate files. XML preserves the sections, paragraphs, references and tables supplied by the source, making it easier to extract passages for AI-assisted reading.

For Elsevier, the plugin requests full-text XML through the Article Retrieval API using your key. Springer Nature first tries configured Open Access and licensed TDM keys, then Europe PMC. Request the official source with `--format xml --springer-api oa` or `tdm`: a missing key opens local settings, and the source never switches. For other publishers, including Wiley, it looks for open JATS XML in Europe PMC by DOI. Coverage and versions vary. The downloader checks the article DOI and structured body; metadata, abstracts and PDF conversions are not substitutes. XML alone needs no Poppler. Europe PMC is limited to 12 requests/min by default.

## Try it

- **One paper:** “Download the full-text PDF for DOI <your DOI> into my Downloads folder.”
- **One collection:** “In my Zotero collection <collection name>, attach missing full-text PDFs. Skip existing PDFs and list the papers you couldn’t retrieve.”

Crossref identifies the publisher. Paper Fetch uses the Elsevier Article Retrieval API, the Wiley TDM API, or official Springer Nature PDF links. Access depends on the publisher, your subscription or open-access status. Before saving, the plugin checks the PDF structure, first-page DOI or title, page range when available, and evidence of an ending. One-page articles and scans may need manual review.

## Keys and setup

Installation opens no window. If a download needs a missing Elsevier or Wiley key, enter it in the local dialog and choose **保存并继续下载** (Save and continue). The same download resumes. Springer Nature PDF downloads need no plugin key. To rotate a key, ask Codex to open the Paper Fetch key settings. Never paste keys into chat.

Requires desktop Python 3.9+ with Tkinter, Poppler (`pdfinfo` and `pdftotext` on PATH), and a destination that supports hard links. On macOS, keys are stored in the login Keychain; Windows and Linux require Python `keyring` and a supported system vault. Environment variables take precedence. Uninstalling leaves stored keys in place.

## Batch downloads and rate limits

The defaults are 5 requests/min for Wiley, 12 for Elsevier, 6 for Springer Nature and 20 for Crossref. Processes under the same OS user share these limits. HTTP 429 stops requests to that service for at least ten minutes; a later retry or quota-reset time takes precedence, even after restart. To reduce a limit, set `PAPER_FETCH_<SERVICE>_RPM` to a lower positive integer (e.g. `PAPER_FETCH_WILEY_RPM=2`). Other users, tools and devices are counted separately by the plugin.
