# -*- coding: utf-8 -*-
"""
Converter 모듈 - 문서 형식 변환

Markdown을 MS Word(.docx), PDF(.pdf) 등으로 변환합니다.
"""

import os
import re
from typing import List, Optional, Union, Literal
from pathlib import Path

import pypandoc


class ConverterError(Exception):
    """변환 관련 예외"""
    pass


def _preprocess_markdown(content: str) -> str:
    """
    Markdown 콘텐츠를 변환에 적합하도록 전처리합니다.
    
    - 이미지/GIF/SVG를 플레이스홀더로 치환
    - 코드 블록을 들여쓰기 4칸으로 통일
    - 링크에서 텍스트만 추출
    - 푸터/네비게이션 제거
    
    Args:
        content: 원본 Markdown 콘텐츠
        
    Returns:
        전처리된 Markdown 콘텐츠
    """
    # 이미지/gif/svg 치환 (다양한 형식 지원)
    content = re.sub(r'!\[[^\]]*\]\([^)]*\.(?:png|jpg|jpeg|webp|svg)\)', '[image]', content, flags=re.IGNORECASE)
    content = re.sub(r'!\[[^\]]*\]\([^)]*\.gif\)', '[gif]', content, flags=re.IGNORECASE)
    
    # 이미지 마크다운 중 URL만 있는 경우 (확장자 없음)
    content = re.sub(r'!\[[^\]]*\]\([^)]+\)', '[image]', content)
    
    # 링크에서 텍스트만 추출 (URL 제거)
    content = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', content, flags=re.IGNORECASE)
    
    # 푸터/네비게이션 패턴 제거
    footer_patterns = [
        r'^\* \* \*\s*$',  # 구분선
        r'^---\s*$',  # 구분선
        r'^\[github\].*$',  # 소셜 링크
        r'^Powered by.*$',  # Powered by
        r'^Resources\s*$',  # 리소스 섹션
        r'^Company\s*$',  # 회사 섹션
        r'^Was this page helpful\?.*$',  # 피드백
        r'^이 페이지가 도움이 되었나요\?.*$',  # 피드백 (한국어)
        r'^YesNo\s*$',  # Yes/No
        r'^예아니요\s*$',  # 예/아니요
        r'^⌘.*$',  # 단축키
    ]
    
    lines = content.split('\n')
    filtered_lines = []
    skip_footer = False
    
    for line in lines:
        # 푸터 시작 감지
        if re.match(r'^(\* \* \*|---)\s*$', line.strip()):
            skip_footer = True
        
        # 푸터 패턴 스킵
        if skip_footer:
            continue
            
        # 개별 패턴 체크
        skip_line = False
        for pattern in footer_patterns:
            if re.match(pattern, line.strip(), re.IGNORECASE):
                skip_line = True
                break
        
        if not skip_line:
            filtered_lines.append(line)
    
    content = '\n'.join(filtered_lines)
    
    # 백틱 3개 코드블록 → 들여쓰기 4칸
    def replace_triple_backtick(match):
        code = match.group(1)
        indented = "\n".join("    " + line for line in code.splitlines())
        return indented
    
    content = re.sub(r'```(?:\w*\n)?(.*?)```', replace_triple_backtick, content, flags=re.DOTALL)
    
    # 기존 들여쓰기 코드블록 정규화 (2칸 이상 들여쓰기 → 4칸)
    def normalize_indented_block(match):
        block = match.group(0)
        normalized = "\n".join("    " + line.lstrip() for line in block.splitlines())
        return normalized
    
    content = re.sub(r'((?: {2,}.*\n?)+)', normalize_indented_block, content)
    
    # 연속된 빈 줄 정리 (3줄 이상 → 2줄)
    content = re.sub(r'\n{3,}', '\n\n', content)
    
    return content


def _natural_sort_key(filename: str) -> int:
    """
    파일 이름에서 숫자 접두사를 추출하여 자연스러운 정렬을 위한 키를 반환합니다.
    
    Args:
        filename: 파일 이름
        
    Returns:
        정렬 키 (정수)
    """
    try:
        return int(filename.split('_')[0])
    except (ValueError, IndexError):
        return float('inf')


def markdown_to_word(
    markdown_text: str,
    output_path: Union[str, Path],
    overwrite: bool = False
) -> str:
    """
    Markdown 텍스트를 Word 문서로 변환합니다.
    
    Args:
        markdown_text: 변환할 Markdown 텍스트
        output_path: 출력 파일 경로 (.docx)
        overwrite: 기존 파일 덮어쓰기 여부 (기본값: False)
        
    Returns:
        저장된 파일 경로
        
    Raises:
        ConverterError: 변환 실패 또는 파일 존재 시
        
    Example:
        >>> from web_to_docs import markdown_to_word
        >>> markdown_to_word("# Hello\\nWorld", "output.docx")
    """
    output_path = Path(output_path)
    
    # 파일 존재 확인
    if output_path.exists() and not overwrite:
        raise ConverterError(f"파일이 이미 존재합니다: {output_path}. overwrite=True로 설정하세요.")
    
    # 디렉토리 생성
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # 전처리
    processed_content = _preprocess_markdown(markdown_text)
    
    try:
        pypandoc.convert_text(
            processed_content,
            'docx',
            format='md',
            outputfile=str(output_path)
        )
        return str(output_path)
        
    except Exception as e:
        raise ConverterError(f"Word 변환 실패: {e}")


def markdown_to_pdf(
    markdown_text: str,
    output_path: Union[str, Path],
    overwrite: bool = False
) -> str:
    """
    Markdown 텍스트를 PDF 문서로 변환합니다.
    
    Args:
        markdown_text: 변환할 Markdown 텍스트
        output_path: 출력 파일 경로 (.pdf)
        overwrite: 기존 파일 덮어쓰기 여부 (기본값: False)
        
    Returns:
        저장된 파일 경로
        
    Raises:
        ConverterError: 변환 실패 또는 파일 존재 시
        
    Note:
        PDF 변환을 위해 시스템에 Pandoc과 LaTeX가 설치되어 있어야 합니다.
        
    Example:
        >>> from web_to_docs import markdown_to_pdf
        >>> markdown_to_pdf("# Hello\\nWorld", "output.pdf")
    """
    output_path = Path(output_path)
    
    # 파일 존재 확인
    if output_path.exists() and not overwrite:
        raise ConverterError(f"파일이 이미 존재합니다: {output_path}. overwrite=True로 설정하세요.")
    
    # 디렉토리 생성
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # 전처리
    processed_content = _preprocess_markdown(markdown_text)
    
    try:
        pypandoc.convert_text(
            processed_content,
            'pdf',
            format='md',
            outputfile=str(output_path)
        )
        return str(output_path)
        
    except Exception as e:
        raise ConverterError(f"PDF 변환 실패: {e}")


def save_as_word(
    markdown_text: str,
    output_path: Union[str, Path],
    overwrite: bool = False
) -> str:
    """
    Markdown 텍스트를 Word 문서로 저장합니다.
    markdown_to_word의 별칭 함수입니다.
    """
    return markdown_to_word(markdown_text, output_path, overwrite)


def save_as_pdf(
    markdown_text: str,
    output_path: Union[str, Path],
    overwrite: bool = False
) -> str:
    """
    Markdown 텍스트를 PDF 문서로 저장합니다.
    markdown_to_pdf의 별칭 함수입니다.
    """
    return markdown_to_pdf(markdown_text, output_path, overwrite)


def merge_markdown_files(
    input_dir: Union[str, Path],
    output_path: Union[str, Path],
    output_format: Literal["docx", "pdf"] = "docx",
    overwrite: bool = False,
    add_page_breaks: bool = True,
    verbose: bool = True
) -> str:
    """
    여러 Markdown 파일을 병합하여 하나의 문서로 변환합니다.
    
    Args:
        input_dir: Markdown 파일들이 있는 디렉토리
        output_path: 출력 파일 경로
        output_format: 출력 형식 ("docx" 또는 "pdf")
        overwrite: 기존 파일 덮어쓰기 여부
        add_page_breaks: 파일 사이에 페이지 나누기 추가 여부
        verbose: 진행 상황 출력 여부
        
    Returns:
        저장된 파일 경로
        
    Raises:
        ConverterError: 변환 실패 시
        
    Example:
        >>> from web_to_docs import merge_markdown_files
        >>> merge_markdown_files("./markdown", "output.docx")
    """
    input_dir = Path(input_dir)
    output_path = Path(output_path)
    
    # 파일 존재 확인
    if output_path.exists() and not overwrite:
        raise ConverterError(f"파일이 이미 존재합니다: {output_path}. overwrite=True로 설정하세요.")
    
    # 디렉토리 생성
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Markdown 파일 목록
    md_files = [f for f in os.listdir(input_dir) if f.endswith(".md")]
    md_files.sort(key=_natural_sort_key)
    
    if not md_files:
        raise ConverterError(f"Markdown 파일을 찾을 수 없습니다: {input_dir}")
    
    merged_content = ""
    
    for idx, md_file in enumerate(md_files):
        file_path = input_dir / md_file
        
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        # 전처리 적용
        content = _preprocess_markdown(content)
        
        # 추가 이미지/gif/svg 치환 (전처리에서 놓친 패턴 처리)
        content = re.sub(r'!\[.*?\]\(.*?\.(png|jpg|jpeg|webp|svg)\)', '[image]', content, flags=re.IGNORECASE)
        content = re.sub(r'!\[.*?\]\(.*?\.gif\)', '[gif]', content, flags=re.IGNORECASE)
        
        # 파일 구분 시 페이지 나누기 추가 (첫 파일 제외)
        if add_page_breaks and idx > 0:
            if output_format == "docx":
                merged_content += (
                    "\n```{=openxml}\n"
                    "<w:p><w:r><w:br w:type=\"page\"/></w:r></w:p>\n"
                    "```\n\n"
                )
            else:
                merged_content += "\n\\newpage\n\n"
        
        merged_content += content
        
        if verbose:
            print(f"[{idx+1}/{len(md_files)}] 병합: {md_file}")
    
    # 변환
    try:
        pypandoc.convert_text(
            merged_content,
            output_format,
            format='md',
            outputfile=str(output_path)
        )
        
        if verbose:
            print(f"\n문서 저장 완료: {output_path}")
        
        return str(output_path)
        
    except Exception as e:
        raise ConverterError(f"문서 변환 실패: {e}")
