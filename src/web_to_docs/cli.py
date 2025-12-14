# -*- coding: utf-8 -*-
"""
CLI 모듈 - 명령줄 인터페이스

커맨드라인에서 web-to-docs 기능을 사용할 수 있습니다.
"""

import argparse
import sys
from typing import List

from web_to_docs.api import convert_from_urls, WebToDocsError


def main(args: List[str] = None) -> int:
    """
    Web to Docs CLI 진입점
    """
    parser = argparse.ArgumentParser(
        prog="web-to-docs",
        description="웹 콘텐츠 자동 문서화 도구 - URL에서 Word/PDF 문서 생성",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
예제:
  # 단일 URL을 Word로 변환
  web-to-docs https://example.com/doc -o output.docx

  # 여러 URL을 번역하여 PDF로 변환
  web-to-docs url1 url2 url3 -o output.pdf -f pdf --translate --lang ko

  # OpenAI를 사용한 고품질 번역
  web-to-docs urls.txt -o output.docx --translate --provider openai --api-key YOUR_KEY
        """
    )
    
    parser.add_argument(
        "urls",
        nargs="+",
        help="크롤링할 URL 목록 또는 URL이 포함된 파일 경로"
    )
    
    parser.add_argument(
        "-o", "--output",
        required=True,
        help="출력 파일 경로"
    )
    
    parser.add_argument(
        "-f", "--format",
        choices=["docx", "pdf", "md"],
        default="docx",
        help="출력 형식 (기본값: docx)"
    )
    
    parser.add_argument(
        "--translate",
        action="store_true",
        help="번역 수행"
    )
    
    parser.add_argument(
        "--lang",
        default="ko",
        help="번역 대상 언어 (기본값: ko)"
    )
    
    parser.add_argument(
        "--provider",
        choices=["google", "openai"],
        default="google",
        help="번역 제공자 (기본값: google)"
    )
    
    parser.add_argument(
        "--api-key",
        help="OpenAI API 키"
    )
    
    parser.add_argument(
        "--model",
        default="gpt-4o-mini",
        help="OpenAI 모델 (기본값: gpt-4o-mini)"
    )
    
    parser.add_argument(
        "--keep-temp",
        action="store_true",
        help="임시 Markdown 파일 유지"
    )
    
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="기존 파일 덮어쓰기"
    )
    
    parser.add_argument(
        "-q", "--quiet",
        action="store_true",
        help="출력 최소화"
    )
    
    parser.add_argument(
        "-v", "--version",
        action="version",
        version="%(prog)s 1.0.0"
    )
    
    parsed_args = parser.parse_args(args)
    
    # URL 처리 (파일에서 읽기 지원)
    urls = []
    for url in parsed_args.urls:
        if url.endswith(".txt"):
            try:
                with open(url, "r", encoding="utf-8") as f:
                    urls.extend(line.strip() for line in f if line.strip())
            except FileNotFoundError:
                print(f"오류: 파일을 찾을 수 없습니다: {url}", file=sys.stderr)
                return 1
        else:
            urls.append(url)
    
    if not urls:
        print("오류: URL이 지정되지 않았습니다.", file=sys.stderr)
        return 1
    
    try:
        convert_from_urls(
            urls=urls,
            output_path=parsed_args.output,
            output_format=parsed_args.format,
            translate=parsed_args.translate,
            target_lang=parsed_args.lang,
            translator_provider=parsed_args.provider,
            api_key=parsed_args.api_key,
            model=parsed_args.model,
            keep_markdown=parsed_args.keep_temp,
            overwrite=parsed_args.overwrite,
            verbose=not parsed_args.quiet
        )
        return 0
        
    except WebToDocsError as e:
        print(f"오류: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\n작업이 취소되었습니다.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
