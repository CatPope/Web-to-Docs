# Web to Docs 📄

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![PyPI version](https://badge.fury.io/py/web-to-docs.svg)](https://badge.fury.io/py/web-to-docs)

**웹 콘텐츠 자동 문서화를 위한 Python 라이브러리**

웹 페이지를 수집, 변환, 번역하여 Word, PDF 등의 문서로 변환합니다.

---

## ✨ 주요 기능

- 🌐 **웹 크롤링**: URL 목록에서 웹 콘텐츠를 자동으로 수집
- 📝 **문서 변환**: Markdown → Word(.docx), PDF(.pdf) 변환
- 🌍 **다국어 번역**: Google Translate 또는 OpenAI GPT를 활용한 번역
- 🔧 **유연한 API**: 개별 모듈 사용 또는 통합 API 활용 가능
- 💻 **CLI 지원**: 명령줄에서 간편하게 사용

---

## 🚀 빠른 시작

### 설치

```bash
# 기본 설치
pip install web-to-docs

# Google Translate 번역 기능 포함
pip install web-to-docs[google]

# OpenAI 번역 기능 포함
pip install web-to-docs[openai]

# 모든 기능 포함
pip install web-to-docs[all]
```

### 기본 사용법

```python
from web_to_docs import convert_from_urls

# URL 목록에서 Word 문서 생성
urls = [
    "https://docs.python.org/3/tutorial/introduction.html",
    "https://docs.python.org/3/tutorial/controlflow.html",
]

convert_from_urls(urls, "python_tutorial.docx")
```

### 번역과 함께 사용

```python
from web_to_docs import convert_from_urls

urls = ["https://example.com/docs"]

# Google Translate로 한국어 번역
convert_from_urls(
    urls,
    "docs_ko.docx",
    translate=True,
    target_lang="ko"
)

# OpenAI GPT로 고품질 번역
convert_from_urls(
    urls,
    "docs_ko.docx",
    translate=True,
    target_lang="ko",
    translator_provider="openai",
    api_key="your-openai-api-key"
)
```

---

## 📖 상세 사용법

### 1. Crawler 모듈 - 웹 콘텐츠 수집

```python
from web_to_docs import crawl_content, crawl_urls

# 단일 URL 크롤링
markdown = crawl_content("https://example.com/page")
print(markdown)

# 여러 URL 크롤링 및 파일 저장
urls = ["https://example.com/1", "https://example.com/2"]
markdowns = crawl_urls(urls, output_dir="./markdown")
```

### 2. Converter 모듈 - 문서 변환

```python
from web_to_docs import markdown_to_word, markdown_to_pdf, merge_markdown_files

# Markdown → Word
markdown_text = "# Hello\n\nThis is a test."
markdown_to_word(markdown_text, "output.docx")

# Markdown → PDF
markdown_to_pdf(markdown_text, "output.pdf")

# 여러 Markdown 파일 병합
merge_markdown_files("./markdown", "merged.docx")
```

### 3. Translator 모듈 - 번역

```python
from web_to_docs import translate_text, translate_markdown_file

# 텍스트 번역 (Google Translate)
translated = translate_text("Hello, World!", target_lang="ko")
print(translated)  # 안녕하세요, 세계!

# OpenAI로 번역
translated = translate_text(
    "Hello, World!",
    target_lang="ko",
    provider="openai",
    api_key="your-key"
)

# Markdown 파일 번역
translate_markdown_file(
    "input.md",
    "output_ko.md",
    target_lang="ko"
)
```

### 4. CLI 사용

```bash
# 기본 사용
web-to-docs https://example.com/doc -o output.docx

# 여러 URL
web-to-docs url1 url2 url3 -o output.docx

# URL 파일에서 읽기
web-to-docs urls.txt -o output.docx

# 번역 포함
web-to-docs https://example.com -o output.docx --translate --lang ko

# PDF로 출력
web-to-docs https://example.com -o output.pdf -f pdf

# OpenAI 사용
web-to-docs https://example.com -o output.docx --translate --provider openai --api-key YOUR_KEY
```

---

## 🔧 API 레퍼런스

### `convert_from_urls()`

통합 메인 API - 크롤링, 변환, 번역을 하나의 함수로 제공

| 파라미터 | 타입 | 기본값 | 설명 |
|---------|------|--------|------|
| `urls` | `List[str]` | 필수 | 크롤링할 URL 리스트 |
| `output_path` | `str \| Path` | 필수 | 출력 파일 경로 |
| `output_format` | `"docx" \| "pdf" \| "md"` | `"docx"` | 출력 형식 |
| `translate` | `bool` | `False` | 번역 수행 여부 |
| `target_lang` | `str` | `"ko"` | 번역 대상 언어 |
| `translator_provider` | `"google" \| "openai"` | `"google"` | 번역 제공자 |
| `api_key` | `str \| None` | `None` | API 키 (OpenAI 사용 시) |
| `overwrite` | `bool` | `False` | 기존 파일 덮어쓰기 |

### `crawl_content()`

단일 URL에서 콘텐츠 수집

| 파라미터 | 타입 | 기본값 | 설명 |
|---------|------|--------|------|
| `url` | `str` | 필수 | 크롤링할 URL |
| `ignore_links` | `bool` | `False` | 링크 무시 여부 |
| `ignore_images` | `bool` | `False` | 이미지 무시 여부 |

### `crawl_urls()`

여러 URL에서 콘텐츠 수집

| 파라미터 | 타입 | 기본값 | 설명 |
|---------|------|--------|------|
| `urls` | `List[str]` | 필수 | URL 리스트 |
| `output_dir` | `str \| Path \| None` | `None` | 저장 디렉토리 |

### `markdown_to_word()` / `markdown_to_pdf()`

Markdown을 Word/PDF로 변환

| 파라미터 | 타입 | 기본값 | 설명 |
|---------|------|--------|------|
| `markdown_text` | `str` | 필수 | Markdown 텍스트 |
| `output_path` | `str \| Path` | 필수 | 출력 파일 경로 |
| `overwrite` | `bool` | `False` | 기존 파일 덮어쓰기 |

### `translate_text()`

텍스트 번역

| 파라미터 | 타입 | 기본값 | 설명 |
|---------|------|--------|------|
| `text` | `str` | 필수 | 번역할 텍스트 |
| `target_lang` | `str` | `"ko"` | 대상 언어 |
| `provider` | `"google" \| "openai"` | `"google"` | 번역 제공자 |
| `api_key` | `str \| None` | `None` | API 키 |

### `translate_markdown_file()`

Markdown 파일 번역

| 파라미터 | 타입 | 기본값 | 설명 |
|---------|------|--------|------|
| `input_path` | `str \| Path` | 필수 | 입력 파일 경로 |
| `output_path` | `str \| Path` | 필수 | 출력 파일 경로 |
| `target_lang` | `str` | `"ko"` | 대상 언어 |
| `provider` | `"google" \| "openai"` | `"google"` | 번역 제공자 |
| `overwrite` | `bool` | `False` | 기존 파일 덮어쓰기 |

### `merge_markdown_files()`

여러 Markdown 파일을 병합하여 하나의 문서로 변환

| 파라미터 | 타입 | 기본값 | 설명 |
|---------|------|--------|------|
| `input_dir` | `str \| Path` | 필수 | Markdown 파일 디렉토리 |
| `output_path` | `str \| Path` | 필수 | 출력 파일 경로 |
| `output_format` | `"docx" \| "pdf"` | `"docx"` | 출력 형식 |
| `add_page_breaks` | `bool` | `True` | 파일 사이 페이지 나누기 |
| `overwrite` | `bool` | `False` | 기존 파일 덮어쓰기 |

---

## 📦 의존성

### 필수
- Python 3.10+
- requests
- html2text
- pypandoc_binary (Pandoc 포함)
- beautifulsoup4

### 선택 (번역 기능)
- googletrans==4.0.0-rc1 (Google Translate)
- openai>=1.0.0 (OpenAI GPT)

> 💡 **참고**: `pypandoc_binary`를 사용하므로 별도로 Pandoc을 설치할 필요가 없습니다.

---

## 🛠️ 개발

### 개발 환경 설정

```bash
# 저장소 클론
git clone https://github.com/timesoft/web-to-docs.git
cd web-to-docs

# Conda 환경 생성
conda create -n web_to_docs python=3.12 -y
conda activate web_to_docs

# 개발 의존성 설치
pip install -e ".[dev,all]"
```

### 테스트 실행

```bash
# 단위 테스트
pytest

# 커버리지 포함
pytest --cov=web_to_docs
```

### 코드 스타일

```bash
# 포맷팅
black src tests

# 린팅
flake8 src tests

# 타입 체크
mypy src
```

---

## 📄 라이선스

MIT License - 자세한 내용은 [LICENSE](LICENSE) 파일을 참조하세요.

---

## 👥 기여

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📮 문의

- **개발자**: 정다우
- **기업**: ㈜타임소프트
- **이메일**: contact@timesoft.co.kr
- **GitHub Issues**: [버그 리포트 및 기능 요청](https://github.com/timesoft/web-to-docs/issues)

---

Made with ❤️ by ㈜타임소프트
