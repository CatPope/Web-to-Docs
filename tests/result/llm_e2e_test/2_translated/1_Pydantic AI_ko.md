# Pydantic AI

_GenAI 에이전트 프레임워크, Pydantic 방식_

Pydantic AI는 생산 품질의 애플리케이션과 워크플로우를 생성 AI로 빠르고 자신감 있게, 그리고 손쉽게 구축할 수 있도록 설계된 Python 에이전트 프레임워크입니다.

FastAPI는 [Pydantic Validation](https://docs.pydantic.dev)과 타입 힌트와 같은 현대 Python 기능을 기반으로 한 혁신적이고 인체공학적인 디자인을 제공하여 웹 개발에 혁신을 가져왔습니다.

그러나 사실상 모든 Python 에이전트 프레임워크와 LLM 라이브러리가 Pydantic Validation을 사용하고 있음에도 불구하고, [Pydantic Logfire](https://pydantic.dev/logfire)에서 LLM을 사용하기 시작했을 때, 우리는 같은 느낌을 주는 것을 찾을 수 없었습니다.

우리는 Pydantic AI를 구축하면서 FastAPI의 느낌을 GenAI 앱 및 에이전트 개발에 가져오는 간단한 목표를 세웠습니다.

## Pydantic AI를 사용하는 이유

1. **Pydantic 팀이 구축**: [Pydantic Validation](https://docs.pydantic.dev/latest/)은 OpenAI SDK, Google ADK, Anthropic SDK, LangChain, LlamaIndex, AutoGPT, Transformers, CrewAI, Instructor 등 많은 SDK의 검증 레이어입니다. _파생 제품을 사용할 필요 없이 직접 소스에 접근하세요!_

2. **모델 독립적**: OpenAI, Anthropic, Gemini, DeepSeek, Grok, Cohere, Mistral, Perplexity 등 거의 모든 [모델](models/overview/)과 공급자를 지원합니다; Azure AI Foundry, Amazon Bedrock, Google Vertex AI, Ollama, LiteLLM, Groq, OpenRouter, Together AI, Fireworks AI, Cerebras, Hugging Face, GitHub, Heroku, Vercel, Nebius, OVHcloud, Outlines 등. 좋아하는 모델이나 공급자가 목록에 없다면, [사용자 정의 모델](models/overview/#custom-models)을 쉽게 구현할 수 있습니다.

3. **매끄러운 관찰 가능성**: [Pydantic Logfire](https://pydantic.dev/logfire)와 긴밀하게 [통합](logfire/)되어 실시간 디버깅, 평가 기반 성능 모니터링, 행동 추적 및 비용 추적을 제공합니다. OTel을 지원하는 관찰 가능성 플랫폼이 이미 있다면, [그것을 사용할 수도 있습니다](logfire/#alternative-observability-backends).

4. **완전한 타입 안전성**: IDE나 AI 코딩 에이전트가 자동 완성과 [타입 검사](agents/#static-type-checking)를 위해 가능한 많은 컨텍스트를 제공하도록 설계되어, 전체 오류 클래스가 런타임에서 작성 시간으로 이동하여 Rust의 "컴파일되면 작동한다"는 느낌을 줍니다.

5. **강력한 평가 기능**: 구축한 에이전트 시스템의 성능과 정확성을 체계적으로 테스트하고 [평가](evals/)할 수 있으며, Pydantic Logfire에서 성능을 모니터링할 수 있습니다.

6. **MCP, A2A, UI**: [모델 컨텍스트 프로토콜](mcp/overview/), [에이전트 간](a2a/) 및 다양한 [UI 이벤트 스트림](ui/overview/) 표준을 통합하여 에이전트가 외부 도구와 데이터에 접근하고 다른 에이전트와 상호작용하며 스트리밍 이벤트 기반 통신으로 인터랙티브 애플리케이션을 구축할 수 있게 합니다.

7. **인간-루프 도구 승인**: 특정 도구 호출이 진행되기 전에 [승인이 필요하다고 표시](deferred-tools/#human-in-the-loop-tool-approval)할 수 있어, 도구 호출 인수, 대화 기록 또는 사용자 선호도에 따라 달라질 수 있습니다.

8. **내구성 있는 실행**: [내구성 있는 에이전트](durable_execution/overview/)를 구축할 수 있어, 일시적인 API 실패 및 애플리케이션 오류 또는 재시작 간에 진행 상황을 유지하고, 장기 실행, 비동기 및 인간-루프 워크플로우를 생산 품질의 신뢰성으로 처리할 수 있습니다.

9. **스트리밍 출력**: 구조화된 출력을 지속적으로 [스트리밍](output/#streamed-results)할 수 있는 기능을 제공하여 즉각적인 검증을 통해 생성된 데이터에 실시간으로 접근할 수 있습니다.

10. **그래프 지원**: 타입 힌트를 사용하여 [그래프](graph/)를 정의하는 강력한 방법을 제공하여 표준 제어 흐름이 스파게티 코드로 변질될 수 있는 복잡한 애플리케이션에서 사용할 수 있습니다.

사실, 어떤 목록도 직접 사용해보고 느껴보는 것만큼 설득력 있지는 않을 것입니다!

**Pydantic AI, Logfire 및 Pydantic에 대한 업데이트 및 튜토리얼이 포함된 뉴스레터 _The Pydantic Stack_에 가입하세요:**

구독하기

## Hello World 예제

다음은 Pydantic AI의 최소 예제입니다:

Pydantic AI Gateway를 통해 공급자 API에 직접 연결

[Gateway에 대해 알아보기](../gateway) hello_world.py

```python
from pydantic_ai import Agent

agent = Agent(  # (1)!
    'gateway/anthropic:claude-sonnet-4-0',
    instructions='Be concise, reply with one sentence.',  # (2)!
)

result = agent.run_sync('Where does "hello world" come from?')  # (3)!
print(result.output)
"""
The first known use of "hello, world" was in a 1974 textbook about the C programming language.
"""
```

1. 우리는 [Anthropic의 Claude Sonnet 4.0](api/models/anthropic/) 모델을 사용하도록 에이전트를 구성하지만, 에이전트를 실행할 때 모델을 설정할 수도 있습니다.
2. 에이전트에 키워드 인수를 사용하여 정적 [지침](agents/#instructions)을 등록합니다.
3. [에이전트를](agents/#running-agents) 동기적으로 실행하여 LLM과의 대화를 시작합니다.

_(이 예제는 완전하며, [`pydantic_ai` 패키지를 설치한 경우](install/) "있는 그대로" 실행할 수 있습니다.)_

교환은 매우 짧을 것입니다: Pydantic AI는 지침과 사용자 프롬프트를 LLM에 보내고, 모델은 텍스트 응답을 반환합니다.

아직 흥미롭지 않지만, 우리는 쉽게 [도구](tools/), [동적 지침](agents/#instructions), 및 [구조화된 출력](output/)을 추가하여 더 강력한 에이전트를 구축할 수 있습니다.

## 도구 및 의존성 주입 예제

다음은 Pydantic AI를 사용하여 은행의 지원 에이전트를 구축하는 간결한 예제입니다:

Pydantic AI Gateway를 통해 공급자 API에 직접 연결

[Gateway에 대해 알아보기](../gateway) bank_support.py

```python
from dataclasses import dataclass

from pydantic import BaseModel, Field
from pydantic_ai import Agent, RunContext

from bank_database import DatabaseConn

@dataclass
class SupportDependencies:  # (3)!
    customer_id: int
    db: DatabaseConn  # (12)!

class SupportOutput(BaseModel):  # (13)!
    support_advice: str = Field(description='Advice returned to the customer')
    block_card: bool = Field(description="Whether to block the customer's card")
    risk: int = Field(description='Risk level of query', ge=0, le=10)

support_agent = Agent(  # (1)!
    'gateway/openai:gpt-5',  # (2)!
    deps_type=SupportDependencies,
    output_type=SupportOutput,  # (9)!
    instructions=(  # (4)!
        'You are a support agent in our bank, give the '
        'customer support and judge the risk level of their query.'
    ),
)

@support_agent.instructions  # (5)!
async def add_customer_name(ctx: RunContext[SupportDependencies]) -> str:
    customer_name = await ctx.deps.db.customer_name(id=ctx.deps.customer_id)
    return f"The customer's name is {customer_name!r}"

@support_agent.tool  # (6)!
async def customer_balance(
    ctx: RunContext[SupportDependencies], include_pending: bool
) -> float:
    """Returns the customer's current account balance."""  # (7)!
    return await ctx.deps.db.customer_balance(
        id=ctx.deps.customer_id,
        include_pending=include_pending,
    )

...  # (11)!

async def main():
    deps = SupportDependencies(customer_id=123, db=DatabaseConn())
    result = await support_agent.run('What is my balance?', deps=deps)  # (8)!
    print(result.output)  # (10)!
    """
    support_advice='Hello John, your current account balance, including pending transactions, is $123.45.' block_card=False risk=1
    """

    result = await support_agent.run('I just lost my card!', deps=deps)
    print(result.output)
    """
    support_advice="I'm sorry to hear that, John. We are temporarily blocking your card to prevent unauthorized transactions." block_card=True risk=8
    """
```

1. 이 [에이전트](agents/)는 은행의 1차 지원 역할을 합니다. 에이전트는 수용하는 의존성과 반환하는 출력의 유형이 일반적입니다. 이 경우 지원 에이전트는 `Agent[SupportDependencies, SupportOutput]` 유형입니다.
2. 여기서 우리는 [OpenAI의 GPT-5 모델](api/models/openai/)을 사용하도록 에이전트를 구성하지만, 에이전트를 실행할 때 모델을 설정할 수도 있습니다.
3. `SupportDependencies` 데이터 클래스는 [지침](agents/#instructions) 및 [도구](tools/) 함수를 실행할 때 필요한 데이터, 연결 및 논리를 모델에 전달하는 데 사용됩니다. Pydantic AI의 의존성 주입 시스템은 에이전트의 동작을 사용자 정의하는 [타입 안전](agents/#static-type-checking) 방법을 제공하며, [단위 테스트](testing/) 및 평가를 실행할 때 특히 유용할 수 있습니다.
4. 정적 [지침](agents/#instructions)은 에이전트에 대한 [`instructions` 키워드 인수](api/agent/#pydantic_ai.agent.Agent.__init__)로 등록할 수 있습니다.
5. 동적 [지침](agents/#instructions)은 [`@agent.instructions`](api/agent/#pydantic_ai.agent.Agent.instructions) 데코레이터로 등록할 수 있으며, 의존성 주입을 사용할 수 있습니다. 의존성은 [`RunContext`](api/tools/#pydantic_ai.tools.RunContext) 인수를 통해 전달되며, 위에서 `deps_type`으로 매개변수화됩니다. 여기서 타입 주석이 잘못되면 정적 타입 검사기가 이를 잡아냅니다.
6. [`@agent.tool`](tools/) 데코레이터를 사용하면 LLM이 사용자에게 응답하는 동안 호출할 수 있는 함수를 등록할 수 있습니다. 다시 말해, 의존성은 [`RunContext`](api/tools/#pydantic_ai.tools.RunContext)를 통해 전달되며, 다른 인수는 LLM에 전달될 도구 스키마가 됩니다. Pydantic은 이러한 인수를 검증하는 데 사용되며, 오류는 LLM에 다시 전달되어 재시도할 수 있습니다.
7. 도구의 docstring은 도구의 설명으로 LLM에 전달됩니다. 매개변수 설명은 [추출되어](tools/#function-tools-and-schema) LLM에 전달되는 매개변수 스키마에 추가됩니다.
8. [에이전트를](agents/#running-agents) 비동기적으로 실행하여 LLM과의 대화를 진행하며 최종 응답에 도달할 때까지 진행합니다. 이 비교적 간단한 경우에도 에이전트는 출력을 검색하기 위해 LLM과 여러 메시지를 교환하게 됩니다.
9. 에이전트의 응답은 `SupportOutput`가 보장됩니다. 검증에 실패하면 [반사](agents/#reflection-and-self-correction)를 통해 에이전트가 다시 시도하도록 유도됩니다.
10. 출력은 Pydantic으로 검증되어 `SupportOutput`이 보장됩니다. 에이전트가 일반적이므로, 정적 타입 검사를 지원하기 위해 `SupportOutput`로도 타입이 지정됩니다.
11. 실제 사용 사례에서는 에이전트에 더 많은 도구와 긴 지침을 추가하여 제공할 수 있는 지원과 장비를 확장해야 합니다.
12. 이는 예제를 간결하고 읽기 쉽게 유지하기 위해 사용된 데이터베이스 연결의 간단한 스케치입니다. 실제로는 고객에 대한 정보를 얻기 위해 외부 데이터베이스(예: PostgreSQL)에 연결해야 합니다.
13. 이 [Pydantic](https://docs.pydantic.dev) 모델은 에이전트가 반환하는 구조화된 데이터를 제한하는 데 사용됩니다. 이 간단한 정의에서 Pydantic은 LLM에 데이터를 반환하는 방법을 알려주는 JSON 스키마를 구축하고, 실행이 끝날 때 데이터가 올바른지 검증을 수행합니다.

## Pydantic Logfire로 계측

도구가 몇 개만 있는 간단한 에이전트라도 LLM과의 많은 상호작용이 발생할 수 있어, 코드를 읽는 것만으로는 무슨 일이 일어나고 있는지 확신하기 어려울 수 있습니다. 위의 실행 흐름을 이해하기 위해 Pydantic Logfire를 사용하여 에이전트를 관찰할 수 있습니다.

이를 위해 [Logfire 설정](logfire/#using-logfire)을 하고, 코드에 다음을 추가해야 합니다:

Pydantic AI Gateway를 통해 공급자 API에 직접 연결

[Gateway에 대해 알아보기](../gateway) bank_support_with_logfire.py

```python
...
from pydantic_ai import Agent, RunContext

from bank_database import DatabaseConn

import logfire

logfire.configure()  # (1)!
logfire.instrument_pydantic_ai()  # (2)!
logfire.instrument_sqlite3()  # (3)!

...

support_agent = Agent(
    'gateway/openai:gpt-5',
    deps_type=SupportDependencies,
    output_type=SupportOutput,
    system_prompt=(
        'You are a support agent in our bank, give the '
        'customer support and judge the risk level of their query.'
    ),
)
```

1. Logfire SDK를 구성합니다. 프로젝트가 설정되지 않은 경우 실패합니다.
2. 이후부터 사용되는 모든 Pydantic AI 에이전트를 계측합니다. 특정 에이전트만 계측하려면 [`instrument=True` 키워드 인수](api/agent/#pydantic_ai.agent.Agent.__init__)를 에이전트에 전달할 수 있습니다.
3. 데모에서 `DatabaseConn`은 [`sqlite3`](https://docs.python.org/3/library/sqlite3.html#module-sqlite3)를 사용하여 PostgreSQL 데이터베이스에 연결하므로, [`logfire.instrument_sqlite3()`](https://logfire.pydantic.dev/docs/integrations/databases/sqlite3/)를 사용하여 데이터베이스 쿼리를 기록합니다.

이렇게 하면 에이전트의 작동 모습을 다음과 같이 볼 수 있습니다:

은행 에이전트에 대한 Logfire 계측 — [Logfire에서 보기](https://logfire-eu.pydantic.dev/public-trace/a2957caa-b7b7-4883-a529-777742649004?spanId=31aade41ab896144)

[모니터링 및 성능](logfire/)을 참조하여 자세히 알아보세요.

## `llms.txt`

Pydantic AI 문서는 [llms.txt](https://llmstxt.org/) 형식으로 제공됩니다. 이 형식은 Markdown으로 정의되며 LLM 및 AI 코딩 도우미와 에이전트에 적합합니다.

두 가지 형식이 제공됩니다:

* [`llms.txt`](https://ai.pydantic.dev/llms.txt): 프로젝트에 대한 간략한 설명과 문서의 다양한 섹션에 대한 링크가 포함된 파일입니다. 이 파일의 구조는 [여기](https://llmstxt.org/#format)에서 자세히 설명됩니다.
* [`llms-full.txt`](https://ai.pydantic.dev/llms-full.txt): `llms.txt` 파일과 유사하지만 모든 링크 콘텐츠가 포함됩니다. 이 파일은 일부 LLM에 너무 클 수 있습니다.

오늘날 이러한 파일은 IDE나 코딩 에이전트에 의해 자동으로 활용되지 않지만, 링크나 전체 텍스트를 제공하면 사용할 수 있습니다.

## 다음 단계

Pydantic AI를 직접 사용해 보려면 [설치](install/)하고 [예제](examples/setup/)의 지침을 따르세요.

[Pydantic AI로 애플리케이션을 구축하는 방법에 대한 문서](agents/)를 읽어보세요.

[Pydantic AI의 인터페이스를 이해하기 위한 API 참조](api/agent/)를 읽어보세요.

질문이 있으면 [Slack](https://logfire.pydantic.dev/docs/join-slack/)에 가입하거나 [GitHub](https://github.com/pydantic/pydantic-ai/issues)에서 문제를 제기하세요.