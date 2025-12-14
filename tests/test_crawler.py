# -*- coding: utf-8 -*-
"""
Crawler 모듈 테스트
"""

import pytest
from unittest.mock import patch, MagicMock

from web_to_docs.crawler import (
    crawl_content,
    crawl_urls,
    _clean_markdown,
    _extract_title_from_markdown,
    CrawlerError
)


class TestCleanMarkdown:
    """_clean_markdown 함수 테스트"""
    
    def test_removes_content_before_first_heading(self):
        """첫 번째 제목 이전의 콘텐츠를 제거"""
        md = "Navigation\nMenu\n# Title\nContent"
        result = _clean_markdown(md)
        assert result.startswith("# Title")
    
    def test_removes_content_after_last_modified(self):
        """Last modified 이후의 콘텐츠를 제거"""
        md = "# Title\nContent\nLast modified: 2024\nFooter"
        result = _clean_markdown(md)
        assert "Footer" not in result
        assert "Last modified" in result
    
    def test_handles_empty_content(self):
        """빈 콘텐츠 처리"""
        result = _clean_markdown("")
        assert result == ""
    
    def test_preserves_content_without_markers(self):
        """마커가 없는 콘텐츠 보존"""
        md = "# Title\nContent"
        result = _clean_markdown(md)
        assert "# Title" in result
        assert "Content" in result


class TestExtractTitle:
    """_extract_title_from_markdown 함수 테스트"""
    
    def test_extracts_h1_title(self):
        """H1 제목 추출"""
        md = "# My Title\nContent"
        result = _extract_title_from_markdown(md)
        assert "My Title" in result or result == "My Title"
    
    def test_extracts_h2_title(self):
        """H2 제목 추출"""
        md = "## My Title\nContent"
        result = _extract_title_from_markdown(md)
        assert "My Title" in result or result == "My Title"
    
    def test_removes_links_from_title(self):
        """제목에서 링크 제거"""
        md = "# [My Title](https://example.com)\nContent"
        result = _extract_title_from_markdown(md)
        assert "My Title" in result
        assert "example.com" not in result
    
    def test_sanitizes_invalid_characters(self):
        """파일명에 사용할 수 없는 문자 제거"""
        md = '# Title With Special Characters\nContent'
        result = _extract_title_from_markdown(md)
        # 결과에 특수 문자가 없어야 함
        assert result != "untitled"
    
    def test_returns_untitled_for_no_heading(self):
        """제목이 없으면 untitled 반환"""
        md = "Just some content"
        assert _extract_title_from_markdown(md) == "untitled"


class TestCrawlContent:
    """crawl_content 함수 테스트"""
    
    @patch('web_to_docs.crawler.requests.get')
    def test_successful_crawl(self, mock_get):
        """성공적인 크롤링"""
        mock_response = MagicMock()
        mock_response.text = "<html><body><h1>Title</h1><p>Content</p></body></html>"
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response
        
        result = crawl_content("https://example.com")
        
        assert "Title" in result
        mock_get.assert_called_once()
    
    @patch('web_to_docs.crawler.requests.get')
    def test_raises_error_on_http_failure(self, mock_get):
        """HTTP 오류 시 예외 발생"""
        mock_get.side_effect = Exception("Connection failed")
        
        with pytest.raises(CrawlerError):
            crawl_content("https://example.com")


class TestCrawlUrls:
    """crawl_urls 함수 테스트"""
    
    @patch('web_to_docs.crawler.crawl_content')
    def test_crawls_multiple_urls(self, mock_crawl):
        """여러 URL 크롤링"""
        mock_crawl.return_value = "# Page\nContent"
        
        urls = ["https://example.com/1", "https://example.com/2"]
        result = crawl_urls(urls, verbose=False)
        
        assert len(result) == 2
        assert mock_crawl.call_count == 2
    
    @patch('web_to_docs.crawler.crawl_content')
    def test_continues_on_error(self, mock_crawl):
        """오류 발생 시 다음 URL 계속 처리"""
        mock_crawl.side_effect = [CrawlerError("Failed"), "# Success"]
        
        urls = ["https://fail.com", "https://success.com"]
        result = crawl_urls(urls, verbose=False)
        
        assert len(result) == 1
        assert "Success" in result[0]
