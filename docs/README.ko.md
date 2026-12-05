# Paper Fetch: Codex에서 DOI로 논문 전문 PDF 및 XML 다운로드

[English](../README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · **한국어**

Codex에 DOI를 보내면 구독 또는 오픈 액세스로 열람할 수 있는 Elsevier, Wiley, Springer Nature 논문을 내려받을 수 있습니다. Zotero Desktop 및 Zotero 플러그인과 함께 사용하면 지정한 컬렉션에서 본문 PDF가 없는 항목만 찾아 검증한 파일을 원래 서지 항목에 첨부합니다.

Springer Nature 서지 정보는 `--format metadata`로 조회합니다. 별도로 설정한 Metadata API 키를 사용해 DOI가 일치하는 JSON 레코드를 저장합니다. 전문은 아닙니다.

Zotero 개인 라이브러리에서 DOI가 일치하는 기존 학술지 논문의 빈 서지 필드만 채울 수 있습니다.

## 대화로 설치하기

> GitHub 저장소 KevinZhangYY/paper-fetch-codex에서 paper-fetch@paper-tools 플러그인을 설치해 줘.

설치한 뒤 Codex에서 새 대화를 여세요. 명령줄로도 설치할 수 있습니다.

```sh
codex plugin marketplace add KevinZhangYY/paper-fetch-codex
codex plugin add paper-fetch@paper-tools
```

## AI 읽기를 위한 구조화 XML

Codex에 “DOI <논문 DOI>의 전문 XML을 다운로드해 줘”라고 요청하세요. 기본 형식은 PDF이며 두 형식을 요청하면 각각 저장합니다. XML은 원본에 포함된 절, 문단, 참고문헌, 표 구조를 유지하므로 AI로 읽을 구절을 추출하기 쉽습니다.

Elsevier 논문은 등록한 키로 Article Retrieval API에 전문 XML을 요청합니다. Springer Nature는 설정된 Open Access 키와 계약된 TDM 키를 차례로 시도한 뒤 Europe PMC를 조회합니다. `--format xml --springer-api oa` 또는 `tdm`을 지정하면 해당 공식 API만 사용하며 키가 없을 때 입력 창이 열립니다. Wiley를 비롯한 다른 출판사의 경우 Europe PMC에서 DOI에 해당하는 공개 JATS 전문을 찾습니다. 제공 여부와 버전은 논문마다 다릅니다. DOI와 구조화된 본문을 확인하며 메타데이터, 초록 또는 PDF 변환본을 원본 XML로 대체하지 않습니다. XML만 다운로드할 때는 Poppler가 필요하지 않습니다. Europe PMC의 기본 한도는 분당 12회입니다.

## 사용 예시

- **논문 한 편:** “DOI <논문 DOI>의 전문 PDF를 다운로드 폴더에 저장해 줘.”
- **컬렉션 채우기:** “Zotero의 <컬렉션 이름>에서 본문 PDF가 없는 항목에만 전문을 첨부하고, 받지 못한 논문은 목록으로 정리해 줘.”

Crossref에서 출판사를 확인한 뒤 Elsevier Article Retrieval API, Wiley TDM API 또는 Springer Nature 공식 PDF 링크를 사용합니다. 전문 제공 여부는 출판사의 이용 허가, 구독 또는 공개 여부에 따라 달라집니다. 저장하기 전에 PDF 구조, 첫 페이지의 DOI 또는 제목, 서지 정보에 기재된 페이지 범위, 문서 끝부분을 확인합니다. 한 페이지짜리 논문이나 스캔본은 직접 확인해야 할 수 있습니다.

## 키 설정과 실행 환경

설치할 때는 설정 창이 열리지 않습니다. 논문을 받을 때 해당 Elsevier 또는 Wiley 키가 없으면 로컬 입력 창이 열립니다. **保存并继续下载**(저장 후 다운로드 계속)를 누르면 같은 논문의 다운로드가 이어집니다. Springer Nature PDF에는 별도 키가 필요하지 않습니다. 키를 바꾸려면 Codex에 “Paper Fetch 키 설정을 열어 줘”라고 요청하세요. 키를 채팅에 붙여 넣지 마세요.

Tkinter가 포함된 데스크톱 Python 3.9 이상, PATH에서 실행할 수 있는 Poppler(`pdfinfo`, `pdftotext`), 하드 링크를 지원하는 저장 경로가 필요합니다. macOS는 로그인 키체인을 사용합니다. Windows와 Linux에는 Python `keyring`과 호환되는 시스템 자격 증명 저장소가 필요합니다. 환경 변수가 우선하며, 플러그인을 삭제해도 저장한 키는 남습니다.

## 일괄 다운로드와 요청 제한

분당 기본 요청 한도는 Wiley 5회, Elsevier 12회, Springer Nature 6회, Crossref 20회입니다. 같은 OS 사용자가 실행한 프로세스는 한도를 공유합니다. HTTP 429 응답을 받으면 해당 서비스 요청을 최소 10분간 중단합니다. 서버가 더 늦은 재시도 시각이나 할당량 초기화 시각을 안내하면 그때까지 기다리며, 재시작해도 이 제한은 유지됩니다. `PAPER_FETCH_<SERVICE>_RPM`을 더 작은 양의 정수로 설정하면 한도를 낮출 수 있습니다(예: `PAPER_FETCH_WILEY_RPM=2`). 다른 사용자나 도구, 기기에서 보낸 요청은 합산하지 않습니다.
