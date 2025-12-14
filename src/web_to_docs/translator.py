# -*- coding: utf-8 -*-
"""
Translator 모듈 - 콘텐츠 번역

LLM 또는 Google Translate를 활용하여 Markdown 콘텐츠를 번역합니다.
"""

import os
import re
import time
from typing import Optional, Union, Literal, Callable
from pathlib import Path

# .env 파일 로드
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv 없으면 환경변수만 사용

# Google Translate (무료, 비공식)
try:
    from googletrans import Translator as GoogleTranslator
    GOOGLETRANS_AVAILABLE = True
except (ImportError, AttributeError):
    # AttributeError: httpcore 버전 호환성 문제
    GOOGLETRANS_AVAILABLE = False
    GoogleTranslator = None

# OpenAI (유료)
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False


def _get_api_key(provider: str, api_key: Optional[str] = None) -> Optional[str]:
    """
    API Key를 가져옵니다. 우선순위: 직접 전달 > 환경변수
    """
    if api_key:
        return api_key
    
    if provider == "openai":
        return os.getenv("OPENAI_API_KEY")
    
    return None


class TranslatorError(Exception):
    """번역 관련 예외"""
    pass


class Translator:
    """
    번역 기능을 제공하는 클래스
    
    Args:
        provider: 번역 제공자 ("google", "openai", "custom")
        api_key: API 키 (OpenAI 사용 시 필수)
        model: 사용할 모델 (OpenAI: "gpt-4", "gpt-3.5-turbo" 등)
        custom_translator: 커스텀 번역 함수 (provider="custom" 시 필수)
    """
    
    def __init__(
        self,
        provider: Literal["google", "openai", "custom"] = "google",
        api_key: Optional[str] = None,
        model: str = "gpt-4o-mini",
        custom_translator: Optional[Callable[[str, str], str]] = None
    ):
        self.provider = provider
        # API Key: 직접 전달 > 환경변수
        self.api_key = _get_api_key(provider, api_key)
        self.model = model
        self.custom_translator = custom_translator
        
        # 초기화 검증
        if provider == "google" and not GOOGLETRANS_AVAILABLE:
            raise TranslatorError("googletrans 패키지가 설치되어 있지 않습니다. pip install googletrans==4.0.0-rc1")
        
        if provider == "openai":
            if not OPENAI_AVAILABLE:
                raise TranslatorError("openai 패키지가 설치되어 있지 않습니다. pip install openai")
            if not self.api_key:
                raise TranslatorError("OpenAI 사용 시 api_key가 필요합니다. .env 파일에 OPENAI_API_KEY를 설정하세요.")
            openai.api_key = api_key
        
        if provider == "custom" and not custom_translator:
            raise TranslatorError("custom provider 사용 시 custom_translator 함수가 필요합니다.")
        
        # Google Translator 인스턴스 생성
        if provider == "google":
            self._google_translator = GoogleTranslator()
    
    def translate(
        self,
        text: str,
        target_lang: str = "ko",
        source_lang: str = "auto",
        custom_prompt: Optional[str] = None,
        retries: int = 2
    ) -> str:
        """
        텍스트를 번역합니다.
        
        Args:
            text: 번역할 텍스트
            target_lang: 대상 언어 (기본값: "ko")
            source_lang: 소스 언어 (기본값: "auto", 자동 감지)
            custom_prompt: LLM 사용 시 커스텀 프롬프트
            retries: 재시도 횟수
            
        Returns:
            번역된 텍스트
        """
        if not text.strip():
            return text
        
        if self.provider == "google":
            return self._translate_google(text, target_lang, retries)
        elif self.provider == "openai":
            return self._translate_openai(text, target_lang, custom_prompt, retries)
        elif self.provider == "custom":
            return self.custom_translator(text, target_lang)
        else:
            raise TranslatorError(f"알 수 없는 provider: {self.provider}")
    
    def _translate_google(self, text: str, target_lang: str, retries: int) -> str:
        """Google Translate를 사용한 번역"""
        for attempt in range(retries + 1):
            try:
                result = self._google_translator.translate(text, dest=target_lang)
                return result.text
            except Exception as e:
                if attempt < retries:
                    print(f"[WARN] 번역 시도 {attempt+1} 실패: {e}")
                    time.sleep(1)
                else:
                    print(f"[ERROR] 번역 최종 실패: {e}")
                    return text  # 실패 시 원문 반환
    
    def _translate_openai(
        self,
        text: str,
        target_lang: str,
        custom_prompt: Optional[str],
        retries: int
    ) -> str:
        """OpenAI API를 사용한 번역"""
        # 프롬프트 구성
        if custom_prompt:
            system_prompt = custom_prompt
        else:
            lang_names = {
                "ko": "한국어",
                "en": "영어",
                "ja": "일본어",
                "zh": "중국어",
                "es": "스페인어",
                "fr": "프랑스어",
                "de": "독일어",
            }
            target_name = lang_names.get(target_lang, target_lang)
            system_prompt = f"""당신은 전문 기술 문서 번역가입니다. 다음 웹 페이지 콘텐츠를 {target_name}로 번역하세요.

## 번역 규칙:
1. 기술 용어는 적절히 번역하되, 코드/명령어/함수명/변수명은 그대로 유지하세요.
2. Markdown 형식(#, *, -, ```, 등)은 그대로 유지하세요.
3. URL 링크는 그대로 유지하세요.

## 제거해야 할 불필요한 요소 (출력에서 완전히 제외):
- 네비게이션 메뉴 (사이드바, 상단 메뉴, 목차 링크 목록)
- 푸터 (소셜 링크, 저작권, 회사 정보, Resources, Company 등)
- UI 버튼 텍스트 ("Copy", "Copy page", "pip", "uv" 탭 버튼 등)
- 피드백 요소 ("Was this page helpful?", "YesNo", "예아니요")
- 빈 섹션 헤더 ("## ​", "##" 만 있는 줄)
- 페이지 편집 링크 ("Edit the source", "Edit on GitHub")
- 다음/이전 페이지 링크 ("Next", "Previous")
- 언어 선택 (English, 日本語, 한국어 등 언어 목록)
- 단축키 표시 (⌘I, Ctrl+C 등)
- 이미지 링크가 깨진 마크다운
- "Powered by" 문구

## 출력 형식:
- 본문 콘텐츠만 깔끔하게 번역하여 출력하세요.
- 제목(#)으로 시작하세요.
- 불필요한 빈 줄은 최소화하세요."""
        
        for attempt in range(retries + 1):
            try:
                client = openai.OpenAI(api_key=self.api_key)
                response = client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": text}
                    ],
                    temperature=0.3
                )
                return response.choices[0].message.content
                
            except Exception as e:
                if attempt < retries:
                    print(f"[WARN] OpenAI 호출 시도 {attempt+1} 실패: {e}")
                    time.sleep(1)
                else:
                    raise TranslatorError(f"OpenAI 번역 실패: {e}")


def translate_text(
    text: str,
    target_lang: str = "ko",
    provider: Literal["google", "openai"] = "google",
    api_key: Optional[str] = None,
    model: str = "gpt-4o-mini",
    custom_prompt: Optional[str] = None
) -> str:
    """
    텍스트를 번역합니다.
    
    Args:
        text: 번역할 텍스트
        target_lang: 대상 언어 (기본값: "ko")
        provider: 번역 제공자 ("google", "openai")
        api_key: API 키 (OpenAI 사용 시 필수)
        model: 사용할 모델 (OpenAI 사용 시)
        custom_prompt: LLM 사용 시 커스텀 프롬프트
        
    Returns:
        번역된 텍스트
        
    Example:
        >>> from web_to_docs import translate_text
        >>> translated = translate_text("Hello, World!", target_lang="ko")
        >>> print(translated)
        안녕하세요, 세계!
    """
    translator = Translator(provider=provider, api_key=api_key, model=model)
    return translator.translate(text, target_lang=target_lang, custom_prompt=custom_prompt)


def _preserve_code_blocks(content: str) -> tuple:
    """
    코드 블록을 플레이스홀더로 치환하고, 나중에 복원할 수 있도록 저장합니다.
    
    Returns:
        (치환된 콘텐츠, 코드 블록 리스트)
    """
    code_blocks = []
    
    # 백틱 3개 코드블록 추출
    def replace_backtick(match):
        code_blocks.append(match.group(0))
        return f"__CODE_BLOCK_{len(code_blocks)-1}__"
    
    content = re.sub(r'```(?:\w+)?\n.*?```', replace_backtick, content, flags=re.DOTALL)
    
    # 인라인 코드 추출
    def replace_inline(match):
        code_blocks.append(match.group(0))
        return f"__INLINE_CODE_{len(code_blocks)-1}__"
    
    content = re.sub(r'`[^`]+`', replace_inline, content)
    
    return content, code_blocks


def _restore_code_blocks(content: str, code_blocks: list) -> str:
    """
    플레이스홀더를 원래 코드 블록으로 복원합니다.
    """
    def restore(match):
        idx = int(re.search(r'\d+', match.group(0)).group())
        return code_blocks[idx]
    
    content = re.sub(r'__CODE_BLOCK_\d+__|__INLINE_CODE_\d+__', restore, content, flags=re.IGNORECASE)
    return content


def translate_markdown_file(
    input_path: Union[str, Path],
    output_path: Union[str, Path],
    target_lang: str = "ko",
    provider: Literal["google", "openai"] = "google",
    api_key: Optional[str] = None,
    model: str = "gpt-4o-mini",
    custom_prompt: Optional[str] = None,
    paragraphs_per_batch: int = 3,
    overwrite: bool = False,
    verbose: bool = True
) -> str:
    """
    Markdown 파일을 번역합니다.
    
    코드 블록은 번역하지 않고 원본을 유지합니다.
    
    Args:
        input_path: 입력 Markdown 파일 경로
        output_path: 출력 Markdown 파일 경로
        target_lang: 대상 언어 (기본값: "ko")
        provider: 번역 제공자 ("google", "openai")
        api_key: API 키 (OpenAI 사용 시 필수)
        model: 사용할 모델 (OpenAI 사용 시)
        custom_prompt: LLM 사용 시 커스텀 프롬프트
        paragraphs_per_batch: 배치당 번역할 문단 수 (Google 사용 시)
        overwrite: 기존 파일 덮어쓰기 여부
        verbose: 진행 상황 출력 여부
        
    Returns:
        저장된 파일 경로
        
    Example:
        >>> from web_to_docs import translate_markdown_file
        >>> translate_markdown_file("input.md", "output_ko.md", target_lang="ko")
    """
    input_path = Path(input_path)
    output_path = Path(output_path)
    
    # 파일 존재 확인
    if not input_path.exists():
        raise TranslatorError(f"입력 파일을 찾을 수 없습니다: {input_path}")
    
    if output_path.exists() and not overwrite:
        raise TranslatorError(f"출력 파일이 이미 존재합니다: {output_path}. overwrite=True로 설정하세요.")
    
    # 디렉토리 생성
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # 파일 읽기
    with open(input_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 코드 블록 보존
    content, code_blocks = _preserve_code_blocks(content)
    
    # 번역기 생성
    translator = Translator(provider=provider, api_key=api_key, model=model)
    
    # 문단 단위 번역 (Google의 경우 길이 제한 때문)
    if provider == "google":
        paragraphs = content.split("##")
        translated_content = ""
        
        i = 0
        while i < len(paragraphs):
            batch = "##".join(paragraphs[i:i+paragraphs_per_batch])
            translated_batch = translator.translate(batch, target_lang=target_lang)
            translated_content += translated_batch
            i += paragraphs_per_batch
            
            if verbose and i % 10 == 0:
                print(f"번역 진행 중... {min(i, len(paragraphs))}/{len(paragraphs)}")
    else:
        # OpenAI는 전체 번역
        translated_content = translator.translate(
            content,
            target_lang=target_lang,
            custom_prompt=custom_prompt
        )
    
    # 코드 블록 복원
    translated_content = _restore_code_blocks(translated_content, code_blocks)
    
    # 파일 저장
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(translated_content)
    
    if verbose:
        print(f"번역 완료: {input_path} → {output_path}")
    
    return str(output_path)
