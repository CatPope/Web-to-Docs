# -*- coding: utf-8 -*-
"""
Converter 모듈 테스트
"""

import pytest
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock

from web_to_docs.converter import (
    markdown_to_word,
    markdown_to_pdf,
    merge_markdown_files,
    _preprocess_markdown,
    _natural_sort_key,
    ConverterError
)


class TestPreprocessMarkdown:
    """_preprocess_markdown 함수 테스트"""
    
    def test_replaces_images(self):
        """이미지를 플레이스홀더로 치환"""
        md = "![alt](image.png)"
        result = _preprocess_markdown(md)
        assert "[image]" in result
        assert "image.png" not in result
    
    def test_replaces_gifs(self):
        """GIF를 플레이스홀더로 치환"""
        md = "![alt](animation.gif)"
        result = _preprocess_markdown(md)
        assert "[gif]" in result
    
    def test_removes_links_preserves_text(self):
        """링크에서 텍스트만 보존"""
        md = "[Click here](https://example.com)"
        result = _preprocess_markdown(md)
        assert "Click here" in result
        assert "example.com" not in result
    
    def test_converts_code_blocks(self):
        """코드 블록을 들여쓰기로 변환"""
        md = "```python\ncode\n```"
        result = _preprocess_markdown(md)
        assert "    code" in result


class TestNaturalSortKey:
    """_natural_sort_key 함수 테스트"""
    
    def test_extracts_number_prefix(self):
        """숫자 접두사 추출"""
        assert _natural_sort_key("1_file.md") == 1
        assert _natural_sort_key("10_file.md") == 10
        assert _natural_sort_key("100_file.md") == 100
    
    def test_returns_infinity_for_no_number(self):
        """숫자가 없으면 무한대 반환"""
        assert _natural_sort_key("file.md") == float('inf')


class TestMarkdownToWord:
    """markdown_to_word 함수 테스트"""
    
    @patch('web_to_docs.converter.pypandoc.convert_text')
    def test_successful_conversion(self, mock_convert):
        """성공적인 변환"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "output.docx"
            
            result = markdown_to_word("# Hello", output_path)
            
            mock_convert.assert_called_once()
            assert result == str(output_path)
    
    def test_raises_error_if_file_exists(self):
        """파일이 존재하면 오류 발생"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "output.docx"
            output_path.touch()  # 파일 생성
            
            with pytest.raises(ConverterError):
                markdown_to_word("# Hello", output_path, overwrite=False)
    
    @patch('web_to_docs.converter.pypandoc.convert_text')
    def test_overwrites_if_flag_set(self, mock_convert):
        """overwrite=True면 덮어쓰기"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "output.docx"
            output_path.touch()  # 파일 생성
            
            result = markdown_to_word("# Hello", output_path, overwrite=True)
            
            mock_convert.assert_called_once()


class TestMergeMarkdownFiles:
    """merge_markdown_files 함수 테스트"""
    
    @patch('web_to_docs.converter.pypandoc.convert_text')
    def test_merges_multiple_files(self, mock_convert):
        """여러 파일 병합"""
        with tempfile.TemporaryDirectory() as tmpdir:
            input_dir = Path(tmpdir) / "input"
            input_dir.mkdir()
            
            # 테스트 파일 생성
            (input_dir / "1_first.md").write_text("# First", encoding="utf-8")
            (input_dir / "2_second.md").write_text("# Second", encoding="utf-8")
            
            output_path = Path(tmpdir) / "output.docx"
            
            result = merge_markdown_files(input_dir, output_path, verbose=False)
            
            mock_convert.assert_called_once()
            # 병합된 콘텐츠에 두 파일 내용이 있는지 확인
            call_args = mock_convert.call_args
            merged_content = call_args[0][0]
            assert "First" in merged_content
            assert "Second" in merged_content
    
    def test_raises_error_if_no_files(self):
        """파일이 없으면 오류 발생"""
        with tempfile.TemporaryDirectory() as tmpdir:
            input_dir = Path(tmpdir) / "empty"
            input_dir.mkdir()
            
            output_path = Path(tmpdir) / "output.docx"
            
            with pytest.raises(ConverterError):
                merge_markdown_files(input_dir, output_path)
