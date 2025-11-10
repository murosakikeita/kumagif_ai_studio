import os
from datetime import datetime
from typing import List, Dict
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

# ========= 基本設定 =========
st.set_page_config(
    page_title="kumagif♂AI Studio",
    page_icon="🧸",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ========= カスタムCSS（ChatGPT風ライトテーマ） =========
st.markdown("""
<style>
/* 🌤 背景を明るいグレーに */
.stApp {
    background-color: #F7F7F8 !important;
    color: #2C2C2C !important;
    font-family: "Helvetica Neue", "Noto Sans JP", sans-serif;
}

/* 💬 チャットバブル（AI） */
.bubble.assist {
    background-color: #FFFFFF;
    color: #2C2C2C;
    padding: 14px 18px;
    border-radius: 10px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    margin: 8px 0;
    max-width: 85%;
}

/* 💭 チャットバブル（ユーザー） */
.bubble.user {
    background-color: #EDEDED;
    color: #2C2C2C;
    padding: 14px 18px;
    border-radius: 10px;
    margin: 8px 0 8px auto;
    max-width: 85%;
}

/* 👤 メッセージ送信者ラベル */
.meta {
    font-size: 0.8rem;
    color: #999999;
    margin-top: 10px;
}

/* 🧠 ヘッダー */
header[data-testid="stHeader"] {
    background-color: #FFFFFF !important;
    color: #2C2C2C !important;
    box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}

/* ✏️ 入力欄（白背景＋黒文字） */
textarea, .stTextInput input {
    background-color: #FFFFFF !important;
    color: #000000 !important;
    border: 1px solid #DDD !important;
    border-radius: 6px;
}

/* 🎨 ボタンをChatGPTグリーンに */
.stButton>button {
    background-color: #10A37F !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 0.5em 1em !important;
    font-weight: 600 !important;
}
.stButton>button:hover {
    background-color: #0E906F !important;
}

/* 📦 サイドバー */
[data-testid="stSidebar"] {
    background-color: #FFFFFF !important;
    border-right: 1px solid #EEE;
}

/* 🌈 スライダー */
[data-testid="stSlider"] .st-ae {
    color: #10A37F !important;
}

/* 💾 ダウンロードボタン */
.stDownloadButton button {
    background-color: #EDEDED !important;
    color: #2C2C2C !important;
    border-radius: 6px !important;
    border: 1px solid #DDD !important;
}

/* ⚙️ ラベル調整 */
h1, h2, h3, h4 {
    color: #2C2C2C !important;
}

/* 🪶 フッター */
.footer {
    text-align: center;
    margin-top: 2rem;
    font-size: 0.85rem;
    color: #777;
}
</style>
""", unsafe_allow_html=True)

# ========= 環境変数 =========
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
DEFAULT_MODEL  = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# ========= OpenAI クライアント =========
client = None
api_ok = True
if not OPENAI_API_KEY:
    api_ok = False
else:
    try:
        client = OpenAI(api_key=OPENAI_API_KEY)
    except Exception:
        api_ok = False

# ========= サイドバー =========
with st.sidebar:
    st.header("🧸 kumagif♂AI Studio")
    st.caption("クマとAIがつくる、あなたのクリエイティブ・スペース。")

    st.subheader("⚙️ 設定")
    model = st.selectbox(
        "モデル",
        options=[DEFAULT_MODEL, "gpt-4o-mini", "gpt-4o", "gpt-4o-mini-translate"],
        index=0 if DEFAULT_MODEL in [DEFAULT_MODEL, "gpt-4o-mini", "gpt-4o", "gpt-4o-mini-translate"] else 1,
    )
    temperature = st.slider("創造性（temperature）", 0.0, 1.0, 0.4, 0.1)
    st.divider()

    st.subheader("🎛 システムプロンプト")
    sys_default = (
        "あなたは『kumagif♂AI Studio』のアシスタントです。"
        "日本語で、簡潔かつ温かい口調で応答してください。"
        "必要なときだけ箇条書きや見出しを使って可読性を高めます。"
    )
    system_prompt = st.text_area("アシスタントの性格づけ", value=sys_default, height=120)

    st.divider()
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🧼 チャットをリセット", use_container_width=True):
            st.session_state.messages = []
            st.success("履歴をクリアしました。")
    with col2:
        if st.button("💾 履歴をMD保存", use_container_width=True):
            if "messages" in st.session_state and st.session_state.messages:
                md = ["# kumagif♂AI Studio - Chat Log\n"]
                for m in st.session_state.messages:
                    who = "You" if m["role"] == "user" else "kumagif♂AI"
                    md.append(f"**{who}:**\n\n{m['content']}\n")
                st.download_button(
                    label="📥 ダウンロード",
                    data="\n\n---\n\n".join(md),
                    file_name=f"kumagifAI_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                    mime="text/markdown"
                )
            else:
                st.info("保存できる履歴がありません。")

# ========= セッション初期化 =========
if "messages" not in st.session_state:
    st.session_state.messages: List[Dict[str, str]] = [
        {"role": "assistant", "content": "ようこそ、**kumagif♂AI Studio** へ！今日は何をつくる？"}
    ]

# ========= メインUI =========
st.title("🎨 kumagif♂AI Studio")
st.caption("クマとAIがつくる、あなたのクリエイティブ・スペース。")

# チャット履歴
for m in st.session_state.messages:
    who = "あなた" if m["role"] == "user" else "kumagif♂AI"
    css_class = "user" if m["role"] == "user" else "assist"
    st.markdown(f'<div class="meta">{who}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="bubble {css_class}">{m["content"]}</div>', unsafe_allow_html=True)

# ========= 入力欄 =========
prompt = st.chat_input("メッセージを入力してね（Shift+Enterで改行）")

def chat_complete(messages: List[Dict[str, str]]) -> str:
    """OpenAI API呼び出し"""
    if not api_ok or client is None:
        return "（システム）APIキーが設定されていません。"
    try:
        resp = client.chat.completions.create(
            model=model, messages=messages, temperature=temperature,
        )
        return resp.choices[0].message.content
    except Exception as e:
        return f"（システム）エラーが発生しました：{e}"

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt.strip()})
    api_messages = [{"role": "system", "content": system_prompt}]
    api_messages.extend(st.session_state.messages)
    reply = chat_complete(api_messages)
    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.rerun()

# ========= フッター =========
st.markdown('<div class="footer">© 2025 kumagif♂AI Studio | Built with ❤️ in Streamlit</div>', unsafe_allow_html=True)
