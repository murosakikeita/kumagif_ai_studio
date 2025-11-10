import os
from datetime import datetime
from typing import List, Dict

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

# ========= ページ設定 =========
st.set_page_config(
    page_title="kumagif♂AI Studio",
    page_icon="🧸",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ========= カスタムCSS（ChatGPT風） =========
st.markdown(
    """
    <style>
    /* 全体背景 */
    .stApp {
        background-color: #1E1E1E !important;
        color: #FFFFFF !important;
        font-family: "Inter", "Noto Sans JP", sans-serif !important;
    }

    /* ヘッダー削除 */
    header[data-testid="stHeader"] {
        display: none !important;
    }

    /* サイドバー */
    section[data-testid="stSidebar"] {
        background-color: #202123 !important;
        color: #FFFFFF !important;
    }

    /* 入力欄 */
    textarea {
        background-color: #404040 !important;
        color: #FFFFFF !important;
        border-radius: 10px !important;
        border: 1px solid #10A37F !important;
        font-size: 1rem !important;
    }

    /* 吹き出し（AI） */
    .bubble.assist {
        background-color: #2F2F2F;
        color: #FFFFFF;
        padding: 12px 18px;
        border-radius: 12px;
        margin: 8px 0;
        width: fit-content;
        box-shadow: 0 2px 4px rgba(0,0,0,0.3);
        line-height: 1.6;
    }

    /* 吹き出し（ユーザー） */
    .bubble.user {
        background-color: #3C3C3C;
        color: #FFFFFF;
        padding: 12px 18px;
        border-radius: 12px;
        margin: 8px 0 8px auto;
        width: fit-content;
        box-shadow: 0 2px 4px rgba(0,0,0,0.3);
        line-height: 1.6;
    }

    /* 名前ラベル */
    .meta {
        font-size: 0.8rem;
        color: #AAAAAA;
        margin-top: 6px;
    }

    /* ボタン */
    div.stButton > button {
        background-color: #10A37F !important;
        color: white !important;
        border-radius: 8px;
        padding: 8px 16px;
        font-weight: 600;
        border: none;
    }
    div.stButton > button:hover {
        background-color: #14B896 !important;
    }

    /* フッター */
    .footer {
        color: #777777;
        text-align: center;
        padding: 1rem;
        font-size: 0.8rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ========= 環境変数 =========
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# ========= OpenAIクライアント =========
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
    st.caption("熊とAIがつくる、あなたのクリエイティブ・スペース。")

    st.subheader("⚙️ 設定")
    model = st.selectbox(
        "モデル",
        options=[DEFAULT_MODEL, "gpt-4o-mini", "gpt-4o", "gpt-4o-mini-translate"],
        index=0
    )
    temperature = st.slider("創造性（temperature）", 0.0, 1.0, 0.4, 0.1)
    st.divider()

    st.subheader("🎛 システムプロンプト")
    sys_default = (
        "あなたは『kumagif♂AI Studio』のアシスタントです。"
        "日本語で、簡潔かつ温度感のある口調で応答してください。"
        "必要なときだけ箇条書きや見出しを使って可読性を高めます。"
    )
    system_prompt = st.text_area("アシスタントの性格づけ", value=sys_default, height=120)

    st.divider()
    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("🧼 チャットをリセット", use_container_width=True):
            st.session_state.messages = []
            st.success("履歴をクリアしました。")
    with col_b:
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
        {
            "role": "assistant",
            "content": "ようこそ、**kumagif♂AI Studio** へ！今日は何をつくる？"
        }
    ]

# ========= メインチャット画面 =========
st.markdown('<div class="chat-wrap">', unsafe_allow_html=True)
for m in st.session_state.messages:
    who = "あなた" if m["role"] == "user" else "kumagif♂AI"
    css_class = "user" if m["role"] == "user" else "assist"
    st.markdown(f'<div class="meta">{who}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="bubble {css_class}">{m["content"]}</div>', unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)

# ========= OpenAI応答処理 =========
def chat_complete(messages: List[Dict[str, str]]) -> str:
    if not api_ok or client is None:
        return "（システム）OpenAI APIキーが設定されていません。"
    try:
        resp = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
        )
        return resp.choices[0].message.content
    except Exception as e:
        return f"（システム）エラーが発生しました：{e}"

# ========= 入力欄 =========
prompt = st.chat_input("メッセージを入力してね（Shift+Enterで改行）")

if prompt is not None and prompt.strip():
    st.session_state.messages.append({"role": "user", "content": prompt.strip()})
    api_messages = [{"role": "system", "content": system_prompt}]
    api_messages.extend(st.session_state.messages)
    reply = chat_complete(api_messages)
    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.rerun()

# ========= フッター =========
st.markdown('<div class="footer">© 2025 kumagif♂AI Studio | Built with ❤️ in Streamlit</div>', unsafe_allow_html=True)
