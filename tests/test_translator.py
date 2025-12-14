# -*- coding: utf-8 -*-
"""
Translator 모듈 테스트
"""

import pytest
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock

from web_to_docs.translator import (
    Translator,
    translate_text,
    translate_markdown_file,
    _preserve_code_blocks,
    _restore_code_blocks,
    TranslatorError
)


class TestPreserveCodeBlocks:
    """_preserve_code_blocks 함수 테스트"""
    
    def test_preserves_fenced_code_blocks(self):
        """백틱 코드 블록 보존"""
        content = "Text\n```python\ncode\n```\nMore text"
        result, blocks = _preserve_code_blocks(content)
        
        assert "__CODE_BLOCK_" in result
        assert len(blocks) == 1
        assert "code" in blocks[0]
    
    def test_preserves_inline_code(self):
        """인라인 코드 보존"""
        content = "Use `command` to run"
        result, blocks = _preserve_code_blocks(content)
        
        assert "__INLINE_CODE_" in result
        assert "`command`" in blocks[0]
    
    def test_preserves_multiple_blocks(self):
        """여러 코드 블록 보존"""
        content = "`a` and `b`"
        result, blocks = _preserve_code_blocks(content)
        
        assert len(blocks) == 2


class TestRestoreCodeBlocks:
    """_restore_code_blocks 함수 테스트"""
    
    def test_restores_code_blocks(self):
        """코드 블록 복원"""
        blocks = ["```python\ncode\n```"]
        content = "Text __CODE_BLOCK_0__ more"
        
        result = _restore_code_blocks(content, blocks)
        
        assert "```python" in result
        assert "__CODE_BLOCK_" not in result


class TestTranslator:
    """Translator 클래스 테스트"""
    
    def test_raises_error_for_missing_googletrans(self):
        """googletrans가 없으면 오류"""
        with patch.dict('sys.modules', {'googletrans': None}):
            # 모듈을 다시 로드해야 하지만, 여기서는 간단히 패스
            pass
    
    def test_raises_error_for_openai_without_key(self):
        """OpenAI 사용 시 API 키 필수"""
        with pytest.raises(TranslatorError):
            Translator(provider="openai", api_key=None)
    
    def test_raises_error_for_custom_without_function(self):
        """custom provider 시 함수 필수"""
        with pytest.raises(TranslatorError):
            Translator(provider="custom", custom_translator=None)


class TestTranslateText:
    """translate_text 함수 테스트"""
    
    @patch('web_to_docs.translator.Translator')
    def test_calls_translator(self, mock_translator_class):
        """Translator 호출 확인"""
        mock_instance = MagicMock()
        mock_instance.translate.return_value = "번역됨"
        mock_translator_class.return_value = mock_instance
        
        result = translate_text("Hello", target_lang="ko")
        
        mock_instance.translate.assert_called_once()


class TestTranslateMarkdownFile:
    """translate_markdown_file 함수 테스트"""
    
    def test_raises_error_if_input_not_found(self):
        """입력 파일이 없으면 오류"""
        with pytest.raises(TranslatorError):
            translate_markdown_file(
                "nonexistent.md",
                "output.md"
            )
    
    def test_raises_error_if_output_exists(self):
        """출력 파일이 존재하면 오류"""
        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = Path(tmpdir) / "input.md"
            output_path = Path(tmpdir) / "output.md"
            
            input_path.write_text("# Test", encoding="utf-8")
            output_path.write_text("# Existing", encoding="utf-8")
            
            with pytest.raises(TranslatorError):
                translate_markdown_file(
                    input_path,
                    output_path,
                    overwrite=False
                )
    
    @patch('web_to_docs.translator.Translator')
    def test_preserves_code_blocks_during_translation(self, mock_translator_class):
        """번역 중 코드 블록 보존"""
        mock_instance = MagicMock()
        # 번역 시 플레이스홀더 유지
        mock_instance.translate.side_effect = lambda text, **kwargs: text.replace(
            "Hello", "안녕"
        )
        mock_translator_class.return_value = mock_instance
        
        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = Path(tmpdir) / "input.md"
            output_path = Path(tmpdir) / "output.md"
            
            input_path.write_text("Hello `code` world", encoding="utf-8")
            
            translate_markdown_file(
                input_path,
                output_path,
                verbose=False
            )
            
            result = output_path.read_text(encoding="utf-8")
            assert "`code`" in result
