# 📰 AI 뉴스 어시스턴트 (News Summary Chatbot)

> **SSAFY 15기 바이브 코딩 프로젝트** > Streamlit과 OpenAI(GMS)를 활용한 뉴스 수집 및 요약 챗봇 서비스

---

## 1. 프로젝트 개요
본 프로젝트는 **'바이브 코딩(Vibe Coding)'** 방식을 활용하여, 사용자가 원하는 뉴스를 실시간으로 검색하고 핵심 내용을 요약해 주는 AI 챗봇 애플리케이션입니다.  
단순한 대화형 AI를 넘어, **Google News RSS 연동**과 **웹 크롤링(Crawling)** 기술을 접목하여 최신 정보를 제공하는 것을 목표로 했습니다.

* [cite_start]**개발 기간:** 2026.01.16 (1일) [cite: 1]
* [cite_start]**개발 인원:** 개인 프로젝트 [cite: 48]
* **주요 기능:** 뉴스 검색, 기사 본문 크롤링, AI 요약, 대화 로그 저장(CSV), 스케줄러 UI

---

## 2. 주요 기능 및 요구사항 충족 (Requirements)

| 구분 | 요구사항 ID | 기능명 | 구현 여부 | 상세 내용 |
| :-- | :-- | :-- | :--: | :-- |
| **필수** | **F01** | 환경 설정 | ✅ | `python-dotenv`를 이용한 API Key 보안 관리 |
| **필수** | **F02** | 챗봇 구현 | ✅ | Streamlit 기반의 대화형 인터페이스(UI) 구현 |
| **필수** | **F03** | 뉴스 수집 | ✅ | `feedparser`를 활용한 Google News RSS 연동 |
| **필수** | **F04** | 뉴스 요약 | ✅ | 수집된 기사를 GMS(`gpt-5-nano`)를 통해 3줄 요약 |
| **필수** | **F05** | 의도 판별 | ✅ | 키워드 필터링 및 로직 분기(일반 대화 vs 뉴스 검색) |
| **도전** | **F06** | **크롤링** | ✅ | `BeautifulSoup`으로 기사 링크 본문 텍스트 추출 |
| **도전** | **F07** | **데이터 저장** | ✅ | 대화 내용 및 요약 결과를 `data/` 폴더에 CSV로 자동 저장 |
| **도전** | **F08** | **자동화** | ⚠️ | 뉴스 수집 스케줄러 UI 및 로직 시뮬레이션 구현 (사이드바) |

---

## 3. 기술 스택 (Tech Stack)

* [cite_start]**Language:** Python 3.11+ [cite: 19]
* [cite_start]**Framework:** Streamlit (Web UI) [cite: 21]
* **AI Model:** OpenAI GPT-5-nano (via SSAFY GMS)
* **Data Collection:**
    * [cite_start]`feedparser` (RSS) [cite: 22]
    * `BeautifulSoup4`, `requests` (Crawling)
* [cite_start]**Environment:** `python-dotenv` [cite: 23]

---

## 4. 프로젝트 구조 (Directory Structure)

```text
📦 Project_Root
 ┣ 📂 data/                  # [F07] 대화 로그 저장 폴더 (자동 생성)
 ┃ ┗ 📜 chat_log_2026-01-16.csv
 ┣ 📜 app.py                 # 메인 애플리케이션 코드
 ┣ 📜 requirements.txt       # 의존성 패키지 목록
 ┣ 📜 .env                   # API Key 설정 파일 (비공개)
 ┗ 📜 README.md              # 프로젝트 설명서