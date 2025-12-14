# -*- coding: utf-8 -*-
"""
Web to Docs - 웹 콘텐츠 자동 문서화 Python 라이브러리

웹 페이지를 수집, 변환, 번역하여 Word, PDF 등의 문서로 변환합니다.
"""

from web_to_docs.crawler import crawl_content, crawl_urls
from web_to_docs.converter import (
    save_as_word,
    save_as_pdf,
    markdown_to_word,
    markdown_to_pdf,
    merge_markdown_files
)
from web_to_docs.translator import translate_text, translate_markdown_file
from web_to_docs.api import convert_from_urls

__version__ = "1.0.0"
__author__ = "정다우"
__email__ = "contact@timesoft.co.kr"

__all__ = [
    # Crawler
    "crawl_content",
    "crawl_urls",
    # Converter
    "save_as_word",
    "save_as_pdf",
    "markdown_to_word",
    "markdown_to_pdf",
    "merge_markdown_files",
    # Translator
    "translate_text",
    "translate_markdown_file",
    # Main API
    "convert_from_urls",
]
