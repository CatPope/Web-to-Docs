##### 시작하기

* [설치](/oss/python/langgraph/install)
* [빠른 시작](/oss/python/langgraph/quickstart)
* [로컬 서버](/oss/python/langgraph/local-server)
* [변경 로그](https://docs.langchain.com/oss/python/releases/changelog)
* [LangGraph로 생각하기](/oss/python/langgraph/thinking-in-langgraph)
* [워크플로 + 에이전트](/oss/python/langgraph/workflows-agents)### 기능

* [지속성](/oss/python/langgraph/지속성)
* [지속적 실행](/oss/python/langgraph/durable-execution)
* [스트리밍](/oss/python/langgraph/streaming)
* [인터럽트](/oss/python/langgraph/인터럽트)
* [시간 여행](/oss/python/langgraph/use-time-travel)
* [메모리](/oss/python/langgraph/add-memory)
* [하위 그래프](/oss/python/langgraph/use-subgraphs)



### 생산

* [애플리케이션 구조](/oss/python/langgraph/application-structure)
* [테스트](/oss/python/langgraph/test)
* [랭스미스 스튜디오](/oss/python/langgraph/studio)
* [에이전트 채팅 UI](/oss/python/langgraph/ui)
* [LangSmith 배포](/oss/python/langgraph/deploy)
* [LangSmith 관찰 가능성](/oss/python/langgraph/observability)



##### 랭그래프 API

* 그래프 API

* 기능적 API

* [런타임](/oss/python/langgraph/pregel)



이 페이지에서

* 설치
* 핵심 혜택
* LangGraph 생태계
* 감사의 말씀



# 랭그래프 개요

페이지 복사

페이지 복사

Klarna, Replit, Elastic 등을 포함하여 에이전트의 미래를 형성하는 기업의 신뢰를 받는 LangGraph는 장기 실행 상태 저장 에이전트를 구축, 관리 및 배포하기 위한 하위 수준 오케스트레이션 프레임워크이자 런타임입니다.LangGraph는 매우 낮은 수준이며 전적으로 에이전트 **조정**에 중점을 둡니다.LangGraph를 사용하기 전에 [모델](/oss/python/langchain/models) 및 [도구](/oss/python/langchain/tools)부터 시작하여 에이전트를 구축하는 데 사용되는 일부 구성 요소에 익숙해지는 것이 좋습니다.모델과 도구를 통합하기 위해 문서 전체에서 일반적으로 [LangChain](/oss/python/langchain/overview) 구성 요소를 사용하지만 LangGraph를 사용하기 위해 LangChain을 사용할 필요는 없습니다.방금 에이전트를 시작했거나 더 높은 수준의 추상화를 원하는 경우 일반적인 LLM 및 도구 호출 루프를 위해 사전 구축된 아키텍처를 제공하는 LangChain의 [에이전트](/oss/python/langchain/agents)를 사용하는 것이 좋습니다.LangGraph는 에이전트 오케스트레이션에 중요한 기본 기능인 내구성 있는 실행, 스트리밍, 인간 참여 루프(Human-In-The-Loop) 등에 중점을 둡니다.​

설치

핍

자외선

복사


pip 설치 -U langgraph


그런 다음 간단한 Hello World 예제를 만듭니다.

복사


langgraph.graph에서 StateGraph, MessagesState, START, END를 가져옵니다.

def mock_llm(상태: 메시지상태):
return {"messages": [{"role": "ai", "content": "hello world"}]}

그래프 = StateGraph(MessagesState)
graph.add_node(mock_llm)
graph.add_edge(START, "mock_llm")
graph.add_edge("mock_llm", END)
그래프 = 그래프.컴파일()

graph.invoke({"messages": [{"role": "user", "content": "안녕!"}]})


##

​

핵심 혜택

LangGraph는 _모든_ 장기 실행, 상태 저장 워크플로 또는 에이전트에 대한 낮은 수준의 지원 인프라를 제공합니다.LangGraph는 프롬프트나 아키텍처를 추상화하지 않으며 다음과 같은 주요 이점을 제공합니다.

* [지속적 실행](/oss/python/langgraph/durable-execution): 오류가 발생해도 지속되고 장기간 실행되어 중단된 지점부터 다시 시작할 수 있는 빌드 에이전트입니다.
* [Human-in-the-loop](/oss/python/langgraph/interrupts): 언제든지 에이전트 상태를 검사하고 수정하여 사람의 감독을 통합합니다.
* [종합 메모리](/oss/python/concepts/memory): 지속적인 추론을 위한 단기 작업 메모리와 세션 전반의 장기 메모리를 모두 갖춘 상태 저장 에이전트를 만듭니다.
* [LangSmith를 사용한 디버깅](/langsmith/home): 실행 경로를 추적하고, 상태 전환을 캡처하고, 자세한 런타임 측정항목을 제공하는 시각화 도구를 사용하여 복잡한 에이전트 동작에 대한 심층적인 가시성을 확보합니다.
* [프로덕션 즉시 배포](/langsmith/deployments): 상태 저장, 장기 실행 워크플로의 고유한 과제를 처리하도록 설계된 확장 가능한 인프라를 통해 정교한 에이전트 시스템을 자신있게 배포하세요.



##

​

LangGraph 생태계

LangGraph는 독립형으로 사용할 수 있지만 모든 LangChain 제품과 원활하게 통합되어 개발자에게 에이전트 구축을 위한 전체 도구 모음을 제공합니다.LLM 애플리케이션 개발을 개선하려면 LangGraph를 다음과 연결하세요.[LangSmithTrace는 한 곳에서 요청하고, 출력을 평가하고, 배포를 모니터링합니다.LangGraph를 사용하여 로컬로 프로토타입을 만든 다음 통합된 관찰 및 평가를 통해 프로덕션으로 전환하여 더욱 안정적인 에이전트 시스템을 구축하세요.자세히 알아보기](http://www.langchain.com/langsmith)## [LangGraphDeploy 및 장기간 실행되는 상태 저장 워크플로를 위해 특별히 제작된 배포 플랫폼을 사용하여 에이전트를 쉽게 확장하세요.팀 전체에서 에이전트를 검색, 재사용, 구성 및 공유하고 Studio에서 시각적 프로토타입을 통해 빠르게 반복합니다.자세히 알아보기](/langsmith/agent-server)## [LangChain은 LLM 애플리케이션 개발을 간소화하기 위해 통합 및 구성 가능한 구성 요소를 제공합니다.LangGraph를 기반으로 구축된 에이전트 추상화가 포함되어 있습니다.자세히 알아보기](/oss/python/langchain/overview)​

감사의 말

LangGraph는 [Pregel](https://research.google/pubs/pub37252/) 및 [Apache Beam](https://beam.apache.org/)에서 영감을 받았습니다.공개 인터페이스는 [NetworkX](https://networkx.org/documentation/latest/)에서 영감을 얻었습니다.LangGraph는 LangChain을 만든 LangChain Inc에 의해 제작되었지만 LangChain 없이도 사용할 수 있습니다.

* * *

[이 페이지의 소스를 GitHub에서 편집하세요.](https://github.com/langchain-ai/docs/edit/main/src/oss/langgraph/overview.mdx)

실시간 답변을 얻으려면 MCP를 통해 Claude, VSCode 등에 [이러한 문서를 프로그래밍 방식으로 연결](/use-these-docs)하세요.

이 페이지가 도움이 되었나요?

예아니요

[LangGraphNext 설치](/oss/python/langgraph/install)

⌘나는

[Docs by LangChain 홈페이지![light로고](https://mintcdn.com/langchain-5e9cc07a/Xbr8HuVd9jPi6qTU/images/brand/langchain-docs-teal.svg?fit=max&auto=format&n=Xbr8HuVd9jPi6qTU&q=85&s=16111530672bf976cb54ef2143478342)![다크로고](https://mintcdn.com/langchain-5e9cc07a/Xbr8HuVd9jPi6qTU/images/brand/langchain-docs-lilac.svg?fit=max&auto=format&n=Xbr8HuVd9jPi6qTU&q=85&s=b70fb1a2208670492ef94aef14b680be)](/)

[github](https://github.com/langchain-ai)[x](https://x.com/LangChainAI)[linkedin](https://www.linkedin.com/company/langchain/)[youtube](https://www.youtube.com/@LangChain)

자원

[포럼](https://forum.langchain.com/)[변경 로그](https://changelog.langchain.com/)[LangChain 아카데미](https://academy.langchain.com/)[신뢰 센터](https://trust.langchain.com/)

회사

[정보](https://langchain.com/about)[채용](https://langchain.com/careers)[블로그](https://blog.langchain.com/)

[github](https://github.com/langchain-ai)[x](https://x.com/LangChainAI)[linkedin](https://www.linkedin.com/company/langchain/)[youtube](https://www.youtube.com/@LangChain)

[Mintlify 제공](https://www.mintlify.com?utm_campaign=poweredBy&utm_medium=referral&utm_source=langchain-5e9cc07a)