# -*- coding: utf-8 -*-
"""
LLM 관통 테스트 스크립트

크롤링 → LLM 번역(OpenAI) → DOCX 변환 전체 파이프라인 테스트
"""

import os
import time
from datetime import datetime
from pathlib import Path

# .env 파일을 먼저 로드 (web_to_docs import 전에!)
from dotenv import load_dotenv
load_dotenv()

# 이제 web_to_docs 패키지 import (환경변수가 이미 설정됨)
from web_to_docs import crawl_urls
from web_to_docs.translator import translate_markdown_file
from web_to_docs.converter import merge_markdown_files

# 테스트 URL (간단한 페이지로 테스트)
TEST_URL = 'https://ai.pydantic.dev/'

# 출력 디렉토리 설정
BASE_DIR = Path('tests/result/llm_e2e_test')
CRAWL_DIR = BASE_DIR / '1_crawled'
TRANSLATED_DIR = BASE_DIR / '2_translated'
DOCX_DIR = BASE_DIR / '3_docx'

# 디렉토리 생성
for d in [CRAWL_DIR, TRANSLATED_DIR, DOCX_DIR]:
    d.mkdir(parents=True, exist_ok=True)

print('=' * 60)
print('LLM 관통 테스트 (E2E Test)')
print(f'테스트 일시: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
print('=' * 60)
print()

# Step 1: 크롤링
print('=' * 60)
print('Step 1: 웹 크롤링')
print('=' * 60)
print(f'URL: {TEST_URL}')
markdowns = crawl_urls([TEST_URL], output_dir=str(CRAWL_DIR))
print(f'저장 완료: {CRAWL_DIR}/')
print()

# Step 2: LLM 번역 (OpenAI)
print('=' * 60)
print('Step 2: LLM 번역 (OpenAI gpt-4o-mini)')
print('=' * 60)
md_files = sorted([f for f in os.listdir(CRAWL_DIR) if f.endswith('.md')])
translated_files = []
for md_file in md_files:
    input_path = CRAWL_DIR / md_file
    output_path = TRANSLATED_DIR / md_file.replace('.md', '_ko.md')
    try:
        translate_markdown_file(
            input_path, 
            output_path, 
            target_lang='ko', 
            provider='openai',  # LLM 사용
            overwrite=True, 
            verbose=True
        )
        translated_files.append(output_path)
    except Exception as e:
        print(f'번역 오류 ({md_file}): {e}')
# 파일 저장 완료 대기 (폴링 방식)
print('번역된 파일 저장 대기 중...')
max_wait = 60  # 최대 60초 대기
wait_interval = 0.5  # 0.5초 간격 체크
waited = 0

for output_path in translated_files:
    while not output_path.exists() and waited < max_wait:
        time.sleep(wait_interval)
        waited += wait_interval
    
    if output_path.exists():
        # 파일 크기가 안정될 때까지 대기 (쓰기 완료 확인)
        prev_size = -1
        while prev_size != output_path.stat().st_size and waited < max_wait:
            prev_size = output_path.stat().st_size
            time.sleep(0.5)
            waited += 0.5

# 번역된 파일 존재 확인
print(f'번역된 파일 수: {len(translated_files)}')
for f in translated_files:
    if f.exists():
        print(f'  ✓ {f} ({f.stat().st_size} bytes)')
    else:
        print(f'  ✗ {f} (파일 없음)')
print()

# Step 3: DOCX 변환
print('=' * 60)
print('Step 3: DOCX 변환')
print('=' * 60)
# 번역 전 원본 → Word
merge_markdown_files(str(CRAWL_DIR), str(DOCX_DIR / 'output_original.docx'), overwrite=True)

# 번역 후 파일이 있는 경우에만 변환
translated_md_files = list(TRANSLATED_DIR.glob('*.md'))
if translated_md_files:
    merge_markdown_files(str(TRANSLATED_DIR), str(DOCX_DIR / 'output_korean.docx'), overwrite=True)
else:
    print('번역된 파일이 없어 한국어 Word 문서 생성을 건너뜁니다.')
print()

# 결과 요약
print('=' * 60)
print('✅ LLM 관통 테스트 완료!')
print('=' * 60)
print(f'{CRAWL_DIR}/       : 크롤링된 원본 마크다운')
print(f'{TRANSLATED_DIR}/  : LLM 번역된 마크다운')
print(f'{DOCX_DIR}/        : Word 문서')
print()

# 결과 파일 목록 출력
print('생성된 파일:')
for d in [CRAWL_DIR, TRANSLATED_DIR, DOCX_DIR]:
    for f in os.listdir(d):
        print(f'  - {d}/{f}')
