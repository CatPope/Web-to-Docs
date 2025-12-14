# -*- coding: utf-8 -*-
"""
Main API 모듈 - 통합 인터페이스

웹 크롤링, 변환, 번역 기능을 하나의 API로 통합합니다.
"""

import os
from typing import List, Optional, Union, Literal
from pathlib import Path

from web_to_docs.crawler import crawl_urls, CrawlerError
from web_to_docs.converter import (
    markdown_to_word,
    markdown_to_pdf,
    merge_markdown_files,
    ConverterError
)
from web_to_docs.translator import (
    translate_markdown_file,
    TranslatorError
)


class WebToDocsError(Exception):
    """Web to Docs 통합 API 예외"""
    pass


def convert_from_urls(
    urls: List[str],
    output_path: Union[str, Path],
    output_format: Literal["docx", "pdf", "md"] = "docx",
    translate: bool = False,
    target_lang: str = "ko",
    translator_provider: Literal["google", "openai"] = "google",
    api_key: Optional[str] = None,
    model: str = "gpt-4o-mini",
    custom_prompt: Optional[str] = None,
    temp_dir: Optional[Union[str, Path]] = None,
    keep_markdown: bool = False,
    overwrite: bool = False,
    verbose: bool = True
) -> str:
    """
    URL 목록에서 웹 콘텐츠를 수집하고 문서로 변환합니다.
    
    이 함수는 라이브러리의 핵심 메인 API로, 크롤링 → 변환 → 번역의
    전체 워크플로우를 하나의 함수로 제공합니다.
    
    Args:
        urls: 크롤링할 URL 리스트
        output_path: 출력 파일 경로
        output_format: 출력 형식 ("docx", "pdf", "md")
        translate: 번역 수행 여부 (기본값: False)
        target_lang: 번역 대상 언어 (기본값: "ko")
        translator_provider: 번역 제공자 ("google", "openai")
        api_key: API 키 (OpenAI 사용 시 필수)
        model: 사용할 모델 (OpenAI 사용 시)
        custom_prompt: LLM 사용 시 커스텀 프롬프트
        temp_dir: 임시 Markdown 파일 저장 디렉토리
        keep_markdown: 임시 Markdown 파일 유지 여부 (기본값: False)
        overwrite: 기존 파일 덮어쓰기 여부 (기본값: False)
        verbose: 진행 상황 출력 여부 (기본값: True)
        
    Returns:
        저장된 파일 경로
        
    Raises:
        WebToDocsError: 처리 실패 시
        
    Example:
        >>> from web_to_docs import convert_from_urls
        >>> 
        >>> # 기본 사용법: URL → Word 문서
        >>> urls = ["https://example.com/doc1", "https://example.com/doc2"]
        >>> convert_from_urls(urls, "output.docx")
        
        >>> # 번역 포함: URL → 한국어 번역 → Word 문서
        >>> convert_from_urls(
        ...     urls,
        ...     "output_ko.docx",
        ...     translate=True,
        ...     target_lang="ko"
        ... )
        
        >>> # OpenAI 사용: 고품질 번역
        >>> convert_from_urls(
        ...     urls,
        ...     "output_ko.docx",
        ...     translate=True,
        ...     translator_provider="openai",
        ...     api_key="your-api-key"
        ... )
    """
    output_path = Path(output_path)
    
    # 파일 존재 확인
    if output_path.exists() and not overwrite:
        raise WebToDocsError(
            f"파일이 이미 존재합니다: {output_path}. overwrite=True로 설정하세요."
        )
    
    # 임시 디렉토리 설정
    if temp_dir is None:
        temp_dir = output_path.parent / ".web_to_docs_temp"
    temp_dir = Path(temp_dir)
    
    if verbose:
        print("=" * 60)
        print("Web to Docs - 웹 콘텐츠 자동 문서화")
        print("=" * 60)
        print(f"URL 수: {len(urls)}")
        print(f"출력 형식: {output_format}")
        print(f"번역: {'예' if translate else '아니오'}")
        if translate:
            print(f"대상 언어: {target_lang}")
            print(f"번역 제공자: {translator_provider}")
        print("=" * 60)
        print()
    
    try:
        # Step 1: 웹 크롤링
        if verbose:
            print("[Step 1] 웹 콘텐츠 수집 중...")
        
        markdown_list = crawl_urls(
            urls,
            output_dir=temp_dir,
            verbose=verbose
        )
        
        if not markdown_list:
            raise WebToDocsError("크롤링된 콘텐츠가 없습니다.")
        
        if verbose:
            print(f"\n✓ {len(markdown_list)}개 페이지 수집 완료\n")
        
        # Step 2: 번역 (선택사항)
        if translate:
            if verbose:
                print("[Step 2] 콘텐츠 번역 중...")
            
            translated_dir = temp_dir / f"translated_{target_lang}"
            translated_dir.mkdir(parents=True, exist_ok=True)
            
            md_files = sorted([f for f in os.listdir(temp_dir) if f.endswith(".md")])
            
            for md_file in md_files:
                input_path = temp_dir / md_file
                output_file = translated_dir / md_file.replace(".md", f"_{target_lang}.md")
                
                try:
                    translate_markdown_file(
                        input_path,
                        output_file,
                        target_lang=target_lang,
                        provider=translator_provider,
                        api_key=api_key,
                        model=model,
                        custom_prompt=custom_prompt,
                        overwrite=True,
                        verbose=verbose
                    )
                except TranslatorError as e:
                    if verbose:
                        print(f"[WARN] 번역 실패: {md_file} - {e}")
            
            # 번역된 디렉토리를 사용
            source_dir = translated_dir
            
            if verbose:
                print(f"\n✓ 번역 완료\n")
        else:
            source_dir = temp_dir
        
        # Step 3: 문서 변환
        if verbose:
            step_num = 3 if translate else 2
            print(f"[Step {step_num}] 문서 변환 중...")
        
        if output_format == "md":
            # Markdown은 단순히 병합
            md_files = sorted([f for f in os.listdir(source_dir) if f.endswith(".md")])
            merged_content = ""
            
            for md_file in md_files:
                with open(source_dir / md_file, 'r', encoding='utf-8') as f:
                    merged_content += f.read() + "\n\n---\n\n"
            
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(merged_content)
            
            result_path = str(output_path)
        else:
            # Word 또는 PDF로 변환
            result_path = merge_markdown_files(
                source_dir,
                output_path,
                output_format=output_format,
                overwrite=overwrite,
                verbose=verbose
            )
        
        if verbose:
            print(f"\n✓ 문서 저장 완료: {result_path}")
        
        # 임시 파일 정리
        if not keep_markdown:
            import shutil
            if temp_dir.exists():
                shutil.rmtree(temp_dir)
                if verbose:
                    print("✓ 임시 파일 정리 완료")
        
        if verbose:
            print("\n" + "=" * 60)
            print("완료!")
            print("=" * 60)
        
        return result_path
        
    except CrawlerError as e:
        raise WebToDocsError(f"크롤링 오류: {e}")
    except ConverterError as e:
        raise WebToDocsError(f"변환 오류: {e}")
    except TranslatorError as e:
        raise WebToDocsError(f"번역 오류: {e}")
    except Exception as e:
        raise WebToDocsError(f"처리 중 오류 발생: {e}")
