import streamlit as st
import re
from collections import Counter
import pandas as pd

st.set_page_config(page_title="華語文本難度分析與自動出題儀", page_icon="🐍", layout="wide")

st.title("🐍 華語閱讀文本分析與 i+1 自動出題儀")
st.markdown("專為對外華語教師設計的雲端語料分析工具。貼上真實新聞或課文，一鍵評估閱讀難度、提取高頻核心詞，並生成分級改寫與測驗提示詞。")

with st.sidebar:
    st.header("⚙️ 教學參數設定")
    target_level = st.selectbox(
        "目標學生程度 (TBCL)",
        ["TBCL 第 1-2 級 (入門 A1)", "TBCL 第 3 級 (基礎 A2)", "TBCL 第 4 級 (進階 B1)", "TBCL 第 5-6 級 (高階 B2-C1)"]
    )
    question_types = st.multiselect(
        "欲生成的題型",
        ["主旨理解選擇題", "細節判斷是非題", "核心生詞克漏字", "跨文化思辨開放問答"],
        default=["主旨理解選擇題", "核心生詞克漏字"]
    )
    st.info("💡 部署架構：Streamlit Cloud Python Engine")

sample_text = """近年來，臺灣的便利商店不只是買東西的地方，更成為社區生活的核心。除了基本的飲料、便當和咖啡之外，許多超商還提供代收水電費、寄送包裹、列印文件，甚至設有座位區讓民眾休息。對外國學生來說，學會如何在便利商店使用這些服務，是融入臺灣日常生活的重要一步。"""

text_input = st.text_area("請貼上欲分析的華語文章或新聞語料：", value=sample_text, height=180)

if st.button("🚀 執行文本分析與出題提示詞生成", type="primary"):
    if not text_input.strip():
        st.warning("請先輸入文本內容！")
    else:
        # 基礎文本統計
        chinese_chars = re.findall(r'[\u4e00-\u9fff]', text_input)
        sentences = [s for s in re.split(r'[。！？；\n]', text_input) if s.strip()]
        total_chars = len(chinese_chars)
        unique_chars = len(set(chinese_chars))
        avg_sentence_len = round(total_chars / max(len(sentences), 1), 1)
        ttr = round(unique_chars / max(total_chars, 1), 2)

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("總漢字數", f"{total_chars} 字")
        col2.metric("不重複漢字數", f"{unique_chars} 字")
        col3.metric("平均句長", f"{avg_sentence_len} 字/句")
        col4.metric("用字多樣性 (TTR)", f"{ttr}")

        st.divider()
        c_left, c_right = st.columns([1, 1.3])

        with c_left:
            st.subheader("📊 高頻漢字統計（可下載詞表）")
            char_counts = Counter(chinese_chars).most_common(12)
            df = pd.DataFrame(char_counts, columns=["漢字", "出現次數"])
            st.dataframe(df, use_container_width=True, hide_index=True)
            csv = df.to_csv(index=False).encode('utf-8-sig')
            st.download_button("📥 下載高頻字表 (CSV)", data=csv, file_name="tcfl_vocab_stats.csv", mime="text/csv")

        with c_right:
            st.subheader("✨ 一鍵生成 i+1 改寫與出題提示詞")
            prompt_text = f"""你是一位專業的對外華語測驗與教材編寫專家。請根據以下原始文本，為【{target_level}】的學習者完成兩項備課任務：

【原始文本】
{text_input}

【任務一：i+1 分級閱讀改寫】
1. 請將上述文本改寫為適合「{target_level}」程度的版本（保留核心資訊，但調整過長複句，將生僻詞替換為該等級常見詞彙）。
2. 列出改寫後文本中的 5 個核心生詞（附漢語拼音、詞性與英語釋義）。

【任務二：閱讀理解評量題庫】
請依據改寫後的文章，設計以下題型的測驗卷（附標準答案與解析）：
- {', '.join(question_types)}"""
            st.code(prompt_text, language="markdown")
