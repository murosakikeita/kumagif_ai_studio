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

# ========= カスタムCSS（クリエイティブテーマ） =========
st.markdown(
    """
    <style>
    /* 🎨 全体テーマ（ダークラグジュアリー） */
    .stApp {
        background: linear-gradient(145deg, #0d0f11, #181a1f);
        color: #f5f5f5;
        font-family: "Hiragino Sans", "Noto Sans JP", "Inter", sans-serif;
        letter-spacing: 0.02em;
    }

    /* 🌈 ヘッダー */
    header[data-testid="stHeader"] {
        background: linear-gradient(90deg, #0d0f11, #181a1f);
        color: #fff !important;
        border-bottom: 1px solid rgba(255,255,255,0.1);
        box-shadow: 0 2px 10px rgba(0,0,0,0.5);
    }

    /* 🧠 タイトル */
    h1 {
        font-family: "Inter", "Hiragino Sans", sans-serif;
        font-weight: 700;
        color: #ffb347;
        text-shadow: 0 0 10px rgba(255,179,71,0.4);
    }

    /* 💬 中央の余白削除 */
    div[data-testid="stVerticalBlock"] > div:nth-child(2) {
        display: none;
    }

    /* 💭 チャットの吹き出し */
    .bubble {
        padding: 1rem 1.2rem;
        margin: 0.5rem 0;
        border-radius: 14px;
        max-width: 90%;
        line-height: 1.6;
        font-size: 0.95rem;
        animation: fadeIn 0.5s ease;
    }

    .bubble.user {
        background: linear-gradient(135deg, #2b2b2b, #3b3b3b);
        color: #eaeaea;
        align-self: flex-end;
        border: 1px solid rgba(255,255,255,0.1);
    }

    .bubble.assist {
        background: linear-gradient(135deg, #1f1f1f, #292929);
        color: #f5f5f5;
        border-left: 3px solid #ffb347;
        box-shadow: 0 0 10px rgba(255,179,71,0.2);
    }

    /* ✨ メタ情報（名前） */
    .meta {
        font-size: 0.8rem;
        color: rgba(255,255,255,0.6);
        margin-top: 0.8rem;
        margin-bottom: 0.1rem;
    }

    /* 💌 チャット入力欄 */
    textarea {
        color: #111 !important;
        background-color: #fafafa !important;
        border: 1.5px solid #ffb347 !important;
        border-radius: 8px !important;
        font-size: 0.95rem !important;
        padding: 0.8rem !important;
    }
    textarea:focus {
        outline: none !important;
        box-shadow: 0 0 6px #ffb347 !important;
    }

    /* 🧼 サイドバー */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #101114, #1a1b1f);
        border-right: 1px solid rgba(255,255,255,0.05);
    }

    /* 🔘 サイドバーのボタン */
    button[kind="secondary"] {
        background: linear-gradient(90deg, #ffb347, #ffcc33) !important;
        color: #111 !important;
        font-weight: 600 !important;
        border-radius: 10px !important;
        border: none !important;
        box-shadow: 0 3px 8px rgba(255,179,71,0.3) !important;
    }
    button[kind="secondary"]:hover {
        background: linear-gradient(90deg, #ffcc33, #ffe36e) !important;
        box-shadow: 0 4px 12px rgba(255,200,80,0.4) !important;
    }

    /* 🌟 アニメーション */
    @keyframes fadeIn {
        from {opacity: 0; transform: translateY(8px);}
        to {opacity: 1; transform: translateY(0);}
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ========= 環境変数 =========
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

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
    st.caption("熊とAIがつくる、あなたのクリエイティブ・スペース。")

    st.subheader("⚙️ 設定")
    model = st.selectbox(
        "モデル",
        options=[DEFAULT_MODEL, "gpt-4o-mini", "gpt-4o", "gpt-4o-mini-translate"],
        index=0 if DEFAULT_MODEL in ["gpt-4o-mini", "gpt-4o"] else 1,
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
                    mime="text/markdown",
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
st.caption("kumagif♂とAIがつくる、あなたのクリエイティブ・スペース。")

# ========= チャットログ表示 =========
st.markdown('<div class="chat-wrap">', unsafe_allow_html=True)
for m in st.session_state.messages:
    who = "あなた" if m["role"] == "user" else "kumagif♂AI"
    css_class = "user" if m["role"] == "user" else "assist"
    st.markdown(f'<div class="meta">{who}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="bubble {css_class}">{m["content"]}</div>', unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)

# ========= 入力と応答 =========
prompt = st.chat_input("メッセージを入力してね（Shift+Enterで改行）")

def chat_complete(messages: List[Dict[str, str]]) -> str:
    """OpenAI Chat Completions APIで応答を生成"""
    if not api_ok or client is None:
        return (
            "（システム）OpenAI APIキーが設定されていません。\n\n"
            "Streamlit Cloudでは『Edit secrets』にて `OPENAI_API_KEY` を登録、"
            "ローカルでは .env に `OPENAI_API_KEY=...` を記入してください。"
        )
    try:
        resp = client.chat.completions.create(
            model=model, messages=messages, temperature=temperature
        )
        return resp.choices[0].message.content
    except Exception as e:
        return f"（システム）エラーが発生しました：{e}"

if prompt is not None and prompt.strip():
    st.session_state.messages.append({"role": "user", "content": prompt.strip()})
    api_messages = [{"role": "system", "content": system_prompt}]
    api_messages.extend(st.session_state.messages)
    reply = chat_complete(api_messages)
    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.rerun()

# ========= フッター =========
st.markdown(
    '<div style="text-align:center; margin-top:2rem; color:rgba(255,255,255,0.4);">'
    '© 2025 kumagif♂AI Studio | Built with ❤️ in Streamlit'
    '</div>',
    unsafe_allow_html=True,
)
