# -*- coding: utf-8 -*-
"""
Crawler 모듈 - 웹 콘텐츠 수집 및 정제

URL 리스트를 입력받아 웹 페이지의 HTML을 수집하고,
불필요한 요소를 제거한 후 Markdown으로 변환합니다.
"""

import os
import re
from typing import List, Optional, Union
from pathlib import Path

import requests
import html2text


class CrawlerError(Exception):
    """크롤링 관련 예외"""
    pass


def _clean_markdown(md_text: str) -> str:
    """
    Markdown 텍스트에서 불필요한 부분을 제거합니다.
    
    Args:
        md_text: 정제할 Markdown 텍스트
        
    Returns:
        정제된 Markdown 텍스트
    """
    lines = md_text.splitlines()
    
    # 첫 번째 제목(#)을 찾아 시작점으로 설정
    start_index = 0
    for i, line in enumerate(lines):
        if line.strip().startswith("#"):
            start_index = i
            break
    
    cleaned_lines = lines[start_index:]
    
    # "Last modified" 이후의 내용 제거
    end_index = len(cleaned_lines)
    for i, line in enumerate(cleaned_lines):
        if "Last modified" in line:
            end_index = i + 1
            break
    
    cleaned_lines = cleaned_lines[:end_index]
    return "\n".join(cleaned_lines).strip()


def _extract_title_from_markdown(md_content: str) -> str:
    """
    Markdown 콘텐츠에서 제목을 추출합니다.
    
    Args:
        md_content: Markdown 콘텐츠
        
    Returns:
        추출된 제목 또는 기본값
    """
    # 링크를 제거한 후 제목 추출
    title_without_links = re.sub(r'\[(.*?)\]\(.*?\)', r'\1', md_content)
    match = re.search(r'^\s*#\s*(.*)|^##\s*(.*)', title_without_links, re.MULTILINE)
    
    if match:
        title = match.group(1) or match.group(2)
        # 파일명에 사용할 수 없는 문자 제거
        sanitized_title = re.sub(r'[\\/:*?"<>|]', '', title).strip()
        if sanitized_title:
            return sanitized_title
    
    return "untitled"


def crawl_content(url: str, ignore_links: bool = False, ignore_images: bool = False) -> str:
    """
    단일 URL에서 웹 콘텐츠를 수집하여 Markdown으로 변환합니다.
    
    Args:
        url: 크롤링할 웹 페이지 URL
        ignore_links: 링크를 무시할지 여부 (기본값: False)
        ignore_images: 이미지를 무시할지 여부 (기본값: False)
        
    Returns:
        변환된 Markdown 텍스트
        
    Raises:
        CrawlerError: URL 접속 실패 또는 변환 오류 시
        
    Example:
        >>> from web_to_docs import crawl_content
        >>> markdown = crawl_content("https://example.com/docs")
        >>> print(markdown[:100])
    """
    try:
        # HTTP GET 요청
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        html_content = response.text
        
        # HTML to Markdown 변환
        h = html2text.HTML2Text()
        h.ignore_links = ignore_links
        h.ignore_images = ignore_images
        h.body_width = 0  # 줄바꿈 없이 변환
        
        markdown_text = h.handle(html_content)
        markdown_text = _clean_markdown(markdown_text)
        
        return markdown_text
        
    except requests.RequestException as e:
        raise CrawlerError(f"URL 접속 실패: {url} - {e}")
    except Exception as e:
        raise CrawlerError(f"콘텐츠 변환 실패: {url} - {e}")


def crawl_urls(
    urls: List[str],
    output_dir: Optional[Union[str, Path]] = None,
    ignore_links: bool = False,
    ignore_images: bool = False,
    verbose: bool = True
) -> List[str]:
    """
    여러 URL에서 웹 콘텐츠를 수집하여 Markdown으로 변환합니다.
    
    Args:
        urls: 크롤링할 URL 리스트
        output_dir: Markdown 파일을 저장할 디렉토리 (None이면 저장하지 않음)
        ignore_links: 링크를 무시할지 여부 (기본값: False)
        ignore_images: 이미지를 무시할지 여부 (기본값: False)
        verbose: 진행 상황 출력 여부 (기본값: True)
        
    Returns:
        변환된 Markdown 텍스트 리스트
        
    Example:
        >>> from web_to_docs import crawl_urls
        >>> urls = ["https://example.com/page1", "https://example.com/page2"]
        >>> markdowns = crawl_urls(urls, output_dir="./output")
    """
    markdown_list = []
    
    for i, url in enumerate(urls):
        try:
            markdown = crawl_content(url, ignore_links, ignore_images)
            markdown_list.append(markdown)
            
            if verbose:
                print(f"[{i+1}/{len(urls)}] 크롤링 성공: {url}")
                
        except CrawlerError as e:
            if verbose:
                print(f"[{i+1}/{len(urls)}] 크롤링 실패: {e}")
            continue
    
    # 파일로 저장
    if output_dir and markdown_list:
        _save_markdown_files(output_dir, markdown_list, verbose)
    
    return markdown_list


def _save_markdown_files(
    dir_name: Union[str, Path],
    markdown_list: List[str],
    verbose: bool = True
) -> List[str]:
    """
    Markdown 콘텐츠 리스트를 파일로 저장합니다.
    
    Args:
        dir_name: 저장할 디렉토리 경로
        markdown_list: Markdown 콘텐츠 리스트
        verbose: 진행 상황 출력 여부
        
    Returns:
        저장된 파일 경로 리스트
    """
    dir_path = Path(dir_name)
    dir_path.mkdir(parents=True, exist_ok=True)
    
    saved_files = []
    
    for i, md_content in enumerate(markdown_list):
        title = _extract_title_from_markdown(md_content)
        if title == "untitled":
            title = f"untitled_{i}"
        
        filename = dir_path / f"{i+1}_{title}.md"
        
        try:
            with open(filename, "w", encoding="utf-8") as f:
                f.write(md_content)
            
            saved_files.append(str(filename))
            
            if verbose:
                print(f"파일 저장 완료: {filename}")
                
        except IOError as e:
            if verbose:
                print(f"파일 저장 실패: {filename} - {e}")
    
    return saved_files
