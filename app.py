import streamlit as st
import os
import feedparser
import csv
import requests
import time
from bs4 import BeautifulSoup
from datetime import datetime
from openai import OpenAI
from dotenv import load_dotenv

# [F01] 환경 변수 로드
load_dotenv()

# [GMS 설정]
client = OpenAI(
    base_url='https://gms.ssafy.io/gmsapi/api.openai.com/v1',
    api_key=os.environ.get("OPENAI_API_KEY")
)

# ----------------------------------------------------------------
# 1. 공통 기능 (로그 저장)
# ----------------------------------------------------------------
def save_log_to_csv(role, content):
    if not os.path.exists("data"): os.makedirs("data")
    date_str = datetime.now().strftime("%Y-%m-%d")
    file_path = f"data/chat_log_{date_str}.csv"
    try:
        with open(file_path, mode='a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([datetime.now().strftime("%H:%M:%S"), role, content])
    except: pass

# ----------------------------------------------------------------
# 2. [F06] 데이터 수집 - 크롤링 기능 추가
# ----------------------------------------------------------------
def crawl_news_content(url):
    """
    [F06] 뉴스 기사 크롤링: 링크에 직접 접속하여 본문 텍스트 수집
    """
    try:
        headers = {'User-Agent': 'Mozilla/5.0'} # 봇 차단 방지용 헤더
        response = requests.get(url, headers=headers, timeout=5)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 기사 본문 추출 (대부분의 뉴스 사이트가 p 태그를 사용함)
        paragraphs = soup.find_all('p')
        content = " ".join([p.get_text() for p in paragraphs])
        
        # 너무 길면 500자까지만 자름 (토큰 절약)
        return content[:500] + "..." if content else "본문 내용을 가져올 수 없습니다."
    except Exception as e:
        return f"크롤링 실패: {e}"

def get_google_news_rss(keyword):
    """
    [F03] RSS 수집 + [F06] 크롤링 연동
    """
    url = f"https://news.google.com/rss/search?q={keyword}&hl=ko&gl=KR&ceid=KR:ko"
    feed = feedparser.parse(url)
    items = []
    
    # 속도를 위해 상위 3개만 크롤링
    for entry in feed.entries[:3]:
        # 여기서 크롤링 함수 호출 (F06)
        full_content = crawl_news_content(entry.link)
        items.append({
            'title': entry.title,
            'link': entry.link,
            'content': full_content # 본문 내용 추가됨
        })
    return items

# ----------------------------------------------------------------
# 3. 뉴스 요약 및 대화 함수
# ----------------------------------------------------------------
def summarize_news(items, keyword):
    """
    [F04] 뉴스 요약 (이제 본문 내용을 바탕으로 요약함)
    """
    if not items: return "뉴스 없음"
    
    # 크롤링된 본문을 포함하여 프롬프트 구성
    news_text = ""
    for idx, item in enumerate(items, 1):
        news_text += f"[{idx}] 제목: {item['title']}\n본문: {item['content']}\n링크: {item['link']}\n\n"

    system_prompt = f"""
    너는 심층 뉴스 분석가야. 
    사용자가 요청한 '{keyword}'에 대한 기사들의 '본문 내용'까지 읽고 요약해줘.
    
    [출력 형식]
    1. 🔍 **종합 분석**: 3개의 기사를 관통하는 핵심 이슈 (2문장)
    2. 📝 **상세 요약**:
       - 기사 제목
       - 본문 핵심 내용 요약 (한 줄)
    """

    response = client.chat.completions.create(
        model='gpt-5-nano',
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": news_text}
        ]
    )
    return response.choices[0].message.content

def generate_chat_response(messages):
    response = client.chat.completions.create(
        model='gpt-5-nano',
        messages=messages
    )
    return response.choices[0].message.content

# ----------------------------------------------------------------
# 4. Streamlit 화면 구현 (F08 스케줄러 UI 포함)
# ----------------------------------------------------------------
st.set_page_config(page_title="AI 뉴스 Pro", page_icon="🤖", layout="wide")

# === [F08] 사이드바 스케줄링 UI ===
with st.sidebar:
    st.header("⏰ 뉴스 수집 스케줄러")
    st.info("자동 수집 기능")
    
    auto_keyword = st.text_input("자동 수집 키워드", "인공지능")
    schedule_time = st.time_input("수집 예정 시간", datetime.now().time())
    
    if st.button("스케줄 등록"):
        st.success(f"매일 {schedule_time.strftime('%H:%M')}에 '{auto_keyword}' 뉴스를 수집합니다.")
        st.caption("(※ 실제 자동화는 배포 환경에서 백그라운드 프로세스가 필요합니다. 현재는 UI 구현 및 로직 시뮬레이션입니다.)")

    st.divider()
    st.header("📂 데이터 관리")
    if st.button("저장된 로그 보기"):
        st.write("data 폴더의 CSV 파일을 확인하세요.")

# === 메인 챗봇 화면 ===
st.title("🤖 AI 뉴스 에이전트 (Pro Ver.)")
st.caption("기능: F03(RSS) + F04(요약) + F05(제어) + F06(크롤링) + F08(스케줄러UI)")

if "messages" not in st.session_state:
    st.session_state["messages"] = [{"role": "assistant", "content": "어떤 뉴스를 심층 분석해 드릴까요?"}]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("질문 또는 뉴스 검색어 입력"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    save_log_to_csv("user", prompt)
    with st.chat_message("user"): st.markdown(prompt)

    # [F05] 제어 로직: 키워드로 강제 분기
    check_text = prompt.replace(" ", "").lower()
    if any(x in check_text for x in ["뉴스", "news", "기사"]):
        # === 뉴스 모드 ===
        with st.chat_message("assistant"):
            keyword = prompt.replace("뉴스","").replace("기사","").replace("찾아줘","").strip()
            if not keyword: keyword = "최신 뉴스"
            
            with st.spinner(f"🔍 '{keyword}' 기사 본문까지 읽는 중입니다 (크롤링)..."):
                # [F06] 크롤링 포함된 함수 호출
                items = get_google_news_rss(keyword)
                
                if items:
                    # [F04] 요약
                    result = summarize_news(items, keyword)
                    final_res = f"### 📰 '{keyword}' 심층 리포트\n\n{result}"
                else:
                    final_res = "검색 결과가 없습니다."
                
                st.markdown(final_res)
            
            st.session_state.messages.append({"role": "assistant", "content": final_res})
            save_log_to_csv("assistant", final_res)

    else:
        # === 일반 대화 모드 ===
        with st.chat_message("assistant"):
            with st.spinner("생각 중..."):
                res = generate_chat_response(st.session_state.messages[-10:])
                st.markdown(res)
            st.session_state.messages.append({"role": "assistant", "content": res})
            save_log_to_csv("assistant", res)