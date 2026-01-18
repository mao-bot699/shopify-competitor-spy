import streamlit as st
import requests
from openai import OpenAI
import google.generativeai as genai
import json

# ================= 🔧 配置区域 =================
st.set_page_config(page_title="Shopify 竞品间谍 (Pro版)", page_icon="🕵️‍♂️", layout="wide")

def scrape_shopify_data(target_url):
    """
    负责抓取数据 (Requests 稳定版)
    """
    # 智能处理网址
    if not target_url.endswith(".json"):
        if target_url.endswith("/"):
            target_url = target_url[:-1]
        target_url += "/products.json"
    
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        response = requests.get(target_url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            products_list = data['products']
            # 提取标题
            titles = [p['title'] for p in products_list]
            return titles
        else:
            return f"访问失败，状态码: {response.status_code}"
            
    except Exception as e:
        return f"Error: {str(e)}"

def analyze_with_ai(product_titles, provider, api_key, base_url=None):
    """
    全能分析函数：Prompt 全面升级
    """
    # 截取更多标题以获得更全面的分析 (前 50 个)
    preview_titles = "\n".join(product_titles[:50])
    
    # 🔥 核心修改：这里是价值百万的超级提示词
    my_prompt = f"""
    你是一位拥有 15 年经验的跨境电商运营总监 & SEO 专家。
    请根据以下竞争对手的产品标题列表，撰写一份**深度市场分析报告**。
    
    【竞品数据】：
    {preview_titles}

    请严格按照以下 Markdown 格式输出（分析部分用中文，特定部分用英文）：

    ## 1. 🔍 关键词深度挖掘 (Keyword Strategy)
    * **核心高频词**：列出出现频率最高的 5 个词（排除 Kit, DIY 等通用词）。
    * **长尾机会 (Long-tail)**：分析标题中出现的具体场景词（如 Christmas, Beginner, Kids 等），指出哪些细分市场最有潜力？
    * **被忽略的词**：作为专家，你认为哪些相关的 SEO 热词是竞品没有用到，但我应该用的？

    ## 2. 👤 用户画像与痛点 (Customer Persona)
    * **目标人群**：详细描述 2 类核心买家（例如：寻找礼物的祖母、想要解压的白领）。
    * **深层购买动机**：他们真正买的不是产品，是什么？（是“宁静的时间”？还是“孩子的笑容”？）
    * **痛点反推**：竞品的产品解决了什么具体问题？

    ## 3. 💡 内容营销策略 (Content Strategy)
    * 如果我要写博客来通过谷歌 SEO 引流，请根据这些产品给我 **3 个具体的博客文章选题**（请直接写出**英文**标题）。
      * *Topic 1:* ...
      * *Topic 2:* ...
      * *Topic 3:* ...

    ## 4. 🚀 爆款 Listing 标题推荐 (Top 5 Titles)
    请结合以上分析，为我写 **5 个** 极具点击率（CTR）的 SEO 标题。
    * **要求**：必须包含情绪价值词（如 Relaxing, Unique, Best Gift），必须是**纯英文**。
    1. ...
    2. ...
    3. ...
    4. ...
    5. ...
    """

    try:
        # === 分支 A: 使用 Google Gemini ===
        if provider == "Google Gemini (官方)":
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-pro')
            response = model.generate_content(my_prompt)
            return response.text

        # === 分支 B: 使用 OpenAI / OhMyGPT ===
        else:
            client = OpenAI(api_key=api_key, base_url=base_url)
            response = client.chat.completions.create(
                model="gpt-3.5-turbo", 
                messages=[
                    {"role": "system", "content": "你是一个专业的电商分析师。"},
                    {"role": "user", "content": my_prompt}
                ]
            )
            return response.choices[0].message.content

    except Exception as e:
        return f"❌ AI 分析出错了: {str(e)}\n(请检查 Key 是否正确，或者余额是否充足)"

# ================= 🎨 网页界面设计 =================

st.title("🕵️‍♂️ Shopify 竞品分析神器 (Pro版)")
st.caption("支持 OpenAI / OhMyGPT / Google Gemini | 深度报告生成中...")
st.markdown("---")

# --- 侧边栏：核心配置 ---
with st.sidebar:
    st.header("🔐 配置中心")
    
    # 1. 选择厂商
    provider = st.radio(
        "选择 AI 大脑：",
        ("OpenAI / OhMyGPT", "Google Gemini (官方)")
    )
    
    st.markdown("---")
    
    user_api_key = ""
    user_base_url = ""
    
    if provider == "OpenAI / OhMyGPT":
        st.info("💡 推荐：适用于 OhMyGPT 或 ChatGPT 官方 Key")
        user_api_key = st.text_input("请输入 API Key (sk-开头)", type="password")
        user_base_url = st.text_input("接口地址 (Base URL)", value="https://api.ohmygpt.com/v1")
        
    else:
        st.info("💡 推荐：适用于 Google AI Studio 免费 Key")
        user_api_key = st.text_input("请输入 Google API Key", type="password")

    st.markdown("---")
    st.success("✅ 状态：就绪")

# --- 主界面 ---
col1, col2 = st.columns([3, 1])
with col1:
    url = st.text_input("请输入竞品网址 (例如 https://funacrylic.com)", "https://funacrylic.com")
with col2:
    st.write("") # 占位
    st.write("") 
    start_btn = st.button("🚀 生成深度报告", type="primary", use_container_width=True)

if start_btn:
    # 安全检查
    if not user_api_key:
        st.warning(f"⚠️ 请先在左侧侧边栏填入 {provider} 的 API Key！")
        st.stop()

    progress_bar = st.progress(0)
    status_text = st.empty() 

    # --- 第一步：抓取 ---
    status_text.text("⚡ 正在极速下载竞品数据...")
    titles = scrape_shopify_data(url)
    progress_bar.progress(40)
    
    if isinstance(titles, list):
        # --- 第二步：分析 ---
        status_text.text(f"🧠 正在调用 {provider} 进行深度思考 (可能需要 10-20 秒)...")
        
        # 调用全能函数
        result = analyze_with_ai(titles, provider, user_api_key, user_base_url)
        
        progress_bar.progress(100)
        status_text.text("🎉 分析完成！报告已生成。")
        
        # --- 第三步：展示结果 ---
        st.markdown("---")
        st.subheader("📊 竞品深度剖析报告")
        st.markdown(result)
        
        # 增加一个下载按钮
        st.download_button(
            label="💾 下载报告 (TXT)",
            data=result,
            file_name="Competitor_Analysis_Report.md",
            mime="text/markdown"
        )
        
    else:
        st.error(f"抓取失败: {titles}")