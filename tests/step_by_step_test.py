# -*- coding: utf-8 -*-
"""
단계별 테스트 스크립트

번역 전/후 마크다운과 최종 문서를 각각 저장합니다.
"""

import os
from web_to_docs import crawl_urls
from web_to_docs.translator import translate_markdown_file
from web_to_docs.converter import merge_markdown_files

# 테스트 URL
urls = [
    'https://www.tensorflow.org/guide?hl=ko',
    'https://docs.langchain.com/oss/python/langgraph/overview',
    'https://docs.langchain.com/'
]

# 출력 디렉토리 생성
os.makedirs('tests/result/1_before_translation', exist_ok=True)
os.makedirs('tests/result/2_after_translation', exist_ok=True)
os.makedirs('tests/result/3_final_document', exist_ok=True)

print('=' * 60)
print('Step 1: 크롤링 (번역 전 마크다운)')
print('=' * 60)
markdowns = crawl_urls(urls, output_dir='tests/result/1_before_translation')
print(f'저장 완료: tests/result/1_before_translation/')
print()

print('=' * 60)
print('Step 2: 번역 (번역 후 마크다운)')
print('=' * 60)
md_files = sorted([f for f in os.listdir('tests/result/1_before_translation') if f.endswith('.md')])
for md_file in md_files:
    input_path = f'tests/result/1_before_translation/{md_file}'
    output_path = f'tests/result/2_after_translation/{md_file.replace(".md", "_ko.md")}'
    try:
        translate_markdown_file(input_path, output_path, target_lang='ko', overwrite=True, verbose=True)
    except Exception as e:
        print(f'번역 오류 ({md_file}): {e}')
print()

print('=' * 60)
print('Step 3: 문서 변환 (Word)')
print('=' * 60)
# 번역 전 → Word
merge_markdown_files('tests/result/1_before_translation', 'tests/result/3_final_document/output_original.docx', overwrite=True)
# 번역 후 → Word (다른 파일명으로 충돌 방지)
merge_markdown_files('tests/result/2_after_translation', 'tests/result/3_final_document/output_korean.docx', overwrite=True)
print()

print('=' * 60)
print('완료!')
print('=' * 60)
print('tests/result/1_before_translation/ : 번역 전 마크다운')
print('tests/result/2_after_translation/  : 번역 후 마크다운')
print('tests/result/3_final_document/     : Word 문서')
