import streamlit as st
import pandas as pd
from database import init_db, save_message, get_messages

init_db()

def classify_category(text):
    if "料金" in text or "価格" in text or "費用" in text:
        return "料金"

    elif "導入" in text or "初期設定" in text or "使い始め" in text:
        return "導入支援"

    elif "エラー" in text or "不具合" in text or "動かない" in text:
        return "不具合"

    elif "機能" in text or "追加" in text or "改善" in text:
        return "機能要望"

    else:
        return "その他"

def analyze_sentiment(text):
    positive_words = ["ありがとう", "助かる", "良い", "便利", "満足"]
    negative_words = ["困る", "困って", "不満", "最悪", "動かない", "エラー"]

    for word in negative_words:
        if word in text:
            return "Negative"

    for word in positive_words:
        if word in text:
            return "Positive"

    return "Neutral"

st.title("Customer Insight Bot")

page = st.sidebar.selectbox(
    "ページ選択",
    ["チャット", "会話履歴", "分析ダッシュボード"]
)

if page == "チャット":
    st.header("チャット画面")
    st.write("ここでユーザーとAIが会話します。")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    user_input = st.text_input("質問を入力してください")

    if st.button("送信") and user_input:
        st.session_state.messages.append(
            {"role": "user", "content": user_input}
        )
        save_message("user", user_input)

        ai_response = "ご質問ありがとうございます。"

        st.session_state.messages.append(
            {"role": "assistant", "content": ai_response}
        )
        save_message("assistant", ai_response)

    for message in st.session_state.messages:
        if message["role"] == "user":
            st.write(f"🙋 あなた: {message['content']}")
        else:
            st.write(f"🤖 AI: {message['content']}")

elif page == "会話履歴":
    st.header("会話履歴")

    messages = get_messages()

    for role, content, created_at in messages:
        if role == "user":
            st.write(f"🙋 {created_at}：{content}")
        else:
            st.write(f"🤖 {created_at}：{content}")

elif page == "分析ダッシュボード":
    st.header("分析ダッシュボード")

    messages = get_messages()

    user_messages = [
        row for row in messages
        if row[0] == "user"
    ]

    st.metric("問い合わせ件数", len(user_messages))

    # カテゴリ分析
    st.subheader("カテゴリ別問い合わせ件数")

    category_counts = {}

    for role, content, created_at in user_messages:
        category = classify_category(content)

        if category not in category_counts:
            category_counts[category] = 0

        category_counts[category] += 1

    category_df = pd.DataFrame(
        list(category_counts.items()),
        columns=["カテゴリ", "件数"]
    )

    st.dataframe(category_df)

    st.bar_chart(
        category_df.set_index("カテゴリ")
    )

    # 感情分析
    st.subheader("感情分析")

    sentiment_counts = {}

    for role, content, created_at in user_messages:
        sentiment = analyze_sentiment(content)

        if sentiment not in sentiment_counts:
            sentiment_counts[sentiment] = 0

        sentiment_counts[sentiment] += 1

    sentiment_df = pd.DataFrame(
        list(sentiment_counts.items()),
        columns=["感情", "件数"]
    )

    st.dataframe(sentiment_df)

    st.bar_chart(
        sentiment_df.set_index("感情")
    )
    st.subheader("問い合わせランキング")

    question_counts = {}

    for role, content, created_at in user_messages:
        if content not in question_counts:
            question_counts[content] = 0
        question_counts[content] += 1
    ranking_df = pd.DataFrame(
        sorted(
            question_counts.items(),
            key=lambda x: x[1],
            reverse=True
            ),
            columns=["問い合わせ内容", "件数"]
            )
    st.dataframe(ranking_df.head(5))
    