# -*- coding: utf-8 -*-
"""
Web to Docs 라이브러리 사용 예제

이 스크립트는 라이브러리의 다양한 기능을 보여줍니다.
"""

from web_to_docs import (
    # Crawler
    crawl_content,
    crawl_urls,
    # Converter
    save_as_word,
    markdown_to_word,
    merge_markdown_files,
    # Translator
    translate_text,
    translate_markdown_file,
    # Main API
    convert_from_urls
)


def example_single_crawl():
    """예제 1: 단일 URL 크롤링"""
    print("=" * 60)
    print("예제 1: 단일 URL 크롤링 (crawl_content)")
    print("=" * 60)
    
    url = "https://docs.langchain.com/"
    markdown = crawl_content(url)
    
    print(f"URL: {url}")
    print(f"결과 길이: {len(markdown)} 문자")
    print(f"미리보기:\n{markdown[:300]}...")
    print()


def example_multiple_crawl():
    """예제 2: 여러 URL 크롤링 및 파일 저장"""
    print("=" * 60)
    print("예제 2: 여러 URL 크롤링 (crawl_urls)")
    print("=" * 60)
    
    urls = [
        'https://www.tensorflow.org/guide?hl=ko',
        'https://docs.langchain.com/oss/python/langgraph/overview',
        'https://docs.langchain.com/'
    ]
    
    markdowns = crawl_urls(urls, output_dir="./examples/example_output/markdown")
    
    print(f"크롤링된 페이지 수: {len(markdowns)}")
    print()


def example_markdown_to_word():
    """예제 3: Markdown 텍스트를 Word로 변환"""
    print("=" * 60)
    print("예제 3: Markdown → Word (save_as_word)")
    print("=" * 60)
    
    markdown_text = """
# 테스트 문서

이것은 **Markdown**에서 변환된 Word 문서입니다.

## 기능 목록

- 웹 크롤링
- 문서 변환
- 다국어 번역

## 코드 예제

```python
from web_to_docs import convert_from_urls
convert_from_urls(urls, "output.docx")
```
"""
    
    try:
        result = save_as_word(markdown_text, "./examples/example_output/docx/markdown_test.docx", overwrite=True)
        print(f"Word 저장 완료: {result}")
    except Exception as e:
        print(f"변환 실패: {e}")
    print()


def example_merge_markdown():
    """예제 4: 여러 Markdown 파일 병합"""
    print("=" * 60)
    print("예제 4: 여러 MD 파일 병합 (merge_markdown_files)")
    print("=" * 60)
    
    try:
        result = merge_markdown_files(
            "./examples/example_output/markdown",
            "./examples/example_output/docx/merged_output.docx",
            output_format="docx",
            overwrite=True,
            add_page_breaks=True
        )
        print(f"병합 문서 저장 완료: {result}")
    except Exception as e:
        print(f"병합 실패: {e}")
    print()


def example_translate():
    """예제 5: 텍스트 번역"""
    print("=" * 60)
    print("예제 5: 텍스트 번역 (translate_text)")
    print("=" * 60)
    
    text = "Hello, World! This is a test."
    
    try:
        translated = translate_text(text, target_lang="ko")
        print(f"원문: {text}")
        print(f"번역: {translated}")
    except Exception as e:
        print(f"번역 실패: {e}")
    print()


def example_convert_from_urls():
    """예제 6: URL → Word 전체 워크플로우 (메인 API)"""
    print("=" * 60)
    print("예제 6: 전체 워크플로우 (convert_from_urls)")
    print("=" * 60)
    
    urls = ["https://docs.langchain.com/"]
    
    try:
        result = convert_from_urls(
            urls,
            "./examples/example_output/docx/full_workflow.docx",
            output_format="docx",
            overwrite=True
        )
        print(f"Word 문서 저장 완료: {result}")
    except Exception as e:
        print(f"변환 실패: {e}")
    print()


def example_convert_with_translation():
    """예제 7: URL → 번역 → Word (번역 포함 워크플로우)"""
    print("=" * 60)
    print("예제 7: 번역 포함 워크플로우")
    print("=" * 60)
    
    urls = ["https://docs.langchain.com/"]
    
    try:
        result = convert_from_urls(
            urls,
            "./examples/example_output/docx/translated_output.docx",
            output_format="docx",
            translate=True,
            target_lang="ko",
            translator_provider="google",  # 또는 "openai"
            overwrite=True
        )
        print(f"번역된 Word 문서 저장 완료: {result}")
    except Exception as e:
        print(f"변환 실패: {e}")
    print()


if __name__ == "__main__":
    print("=" * 60)
    print("Web to Docs 라이브러리 예제")
    print("=" * 60)
    print()
    
    # 예제 1: 단일 크롤링
    example_single_crawl()
    
    # 예제 2: 여러 URL 크롤링
    example_multiple_crawl()
    
    # 예제 3: Markdown → Word
    example_markdown_to_word()
    
    # 예제 4: 여러 MD 파일 병합
    example_merge_markdown()
    
    # 예제 5: 텍스트 번역
    example_translate()
    
    # 예제 6: 전체 워크플로우
    example_convert_from_urls()
    
    # 예제 7: 번역 포함 워크플로우 (시간이 오래 걸릴 수 있음)
    # example_convert_with_translation()
    
    print("=" * 60)
    print("모든 예제 완료!")
    print("=" * 60)
