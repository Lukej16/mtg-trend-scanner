"""
MTG Trend Scanner - Find viral content ideas for Magic: The Gathering.
Run with: streamlit run app.py
"""

import streamlit as st
import pandas as pd
from datetime import datetime

from data.scryfall import (
    get_new_releases,
    get_expensive_cards,
    get_format_staples,
    search_cards,
)
from data.reddit_client import get_trending_posts, get_rising_posts
from data.youtube_client import get_trending_mtg_videos
from ai.idea_checker import check_idea, generate_ideas_from_trends

# ─── Page Config ───────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="MTG Trend Scanner",
    page_icon="🃏",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─── Custom CSS: White & Blue, Minimalistic, Sans-Serif ────────────────────────

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    /* Global font and background */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif !important;
    }
    .stApp {
        background-color: #FAFBFF;
    }

    /* Header styling */
    h1, h2, h3 {
        font-family: 'Inter', sans-serif !important;
        color: #1a1a2e !important;
        font-weight: 600 !important;
    }

    /* Card-like containers */
    .trend-card {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 12px;
        transition: box-shadow 0.2s;
    }
    .trend-card:hover {
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.1);
    }

    /* Blue accent elements */
    .metric-value {
        color: #2563eb;
        font-size: 24px;
        font-weight: 700;
    }
    .metric-label {
        color: #64748b;
        font-size: 12px;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    /* Tag/badge styling */
    .tag {
        display: inline-block;
        background: #eff6ff;
        color: #2563eb;
        padding: 4px 10px;
        border-radius: 100px;
        font-size: 12px;
        font-weight: 500;
        margin-right: 6px;
        margin-bottom: 4px;
    }
    .tag-hot {
        background: #fef2f2;
        color: #dc2626;
    }
    .tag-rising {
        background: #f0fdf4;
        color: #16a34a;
    }

    /* Chat input styling */
    .stChatInput > div {
        border-color: #2563eb !important;
    }

    /* Clean up Streamlit defaults */
    .stMarkdown {
        font-family: 'Inter', sans-serif !important;
    }
    div[data-testid="stMetric"] {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 16px;
    }
    div[data-testid="stMetric"] label {
        color: #64748b !important;
        font-weight: 500 !important;
    }
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        color: #2563eb !important;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: #f8fafc;
        border-right: 1px solid #e2e8f0;
    }

    /* Buttons */
    .stButton > button {
        background: #2563eb !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 500 !important;
        font-family: 'Inter', sans-serif !important;
    }
    .stButton > button:hover {
        background: #1d4ed8 !important;
    }

    /* Links */
    a {
        color: #2563eb !important;
        text-decoration: none !important;
    }
    a:hover {
        text-decoration: underline !important;
    }

    /* Header bar */
    .header-bar {
        background: linear-gradient(135deg, #1e40af 0%, #3b82f6 100%);
        padding: 24px 32px;
        border-radius: 16px;
        margin-bottom: 24px;
        color: white;
    }
    .header-bar h1 {
        color: white !important;
        margin: 0 !important;
        font-size: 28px !important;
    }
    .header-bar p {
        color: #bfdbfe;
        margin: 4px 0 0 0;
        font-size: 14px;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        font-family: 'Inter', sans-serif !important;
        font-weight: 500;
    }
    .stTabs [aria-selected="true"] {
        background: #2563eb !important;
        color: white !important;
        border-color: #2563eb !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ─── Header ───────────────────────────────────────────────────────────────────

st.markdown(
    """
    <div class="header-bar">
        <h1>MTG Trend Scanner</h1>
        <p>Find viral content ideas for Magic: The Gathering</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ─── Initialize session state for chat ─────────────────────────────────────────

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# ─── Main Layout: Left (Trends) | Right (Top Content + AI Chat) ───────────────

left_col, right_col = st.columns([3, 2], gap="large")

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# LEFT COLUMN: TRENDS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

with left_col:
    st.markdown("### Trends")

    trend_tab1, trend_tab2, trend_tab3 = st.tabs(
        ["Reddit Buzz", "New Cards", "Price Watch"]
    )

    # ── Reddit Buzz Tab ────────────────────────────────────────────────────────
    with trend_tab1:
        with st.spinner("Scanning MTG subreddits..."):
            reddit_posts = get_trending_posts(limit_per_sub=8)

        if reddit_posts:
            for post in reddit_posts[:15]:
                subreddit = post["subreddit"]
                score = post["score"]
                comments = post["num_comments"]

                tag_class = "tag-hot" if score > 500 else "tag"

                st.markdown(
                    f"""
                    <div class="trend-card">
                        <div style="display:flex; justify-content:space-between; align-items:start;">
                            <div style="flex:1;">
                                <a href="{post['url']}" target="_blank"
                                   style="font-weight:500; font-size:14px; color:#1a1a2e !important;">
                                    {post['title']}
                                </a>
                                <div style="margin-top:8px;">
                                    <span class="tag">r/{subreddit}</span>
                                    {f'<span class="tag {tag_class}">{post["flair"]}</span>' if post.get("flair") else ""}
                                </div>
                            </div>
                            <div style="text-align:right; min-width:80px;">
                                <div class="metric-value" style="font-size:18px;">{score:,}</div>
                                <div class="metric-label">upvotes</div>
                                <div style="color:#64748b; font-size:12px; margin-top:4px;">
                                    {comments} comments
                                </div>
                            </div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.info("No Reddit data. Add your Reddit API keys in config.py.")

    # ── New Cards Tab ──────────────────────────────────────────────────────────
    with trend_tab2:
        with st.spinner("Fetching new releases from Scryfall..."):
            new_cards = get_new_releases(days=14, limit=20)

        if new_cards:
            for card in new_cards:
                price_display = f"${card['price_usd']}" if card["price_usd"] else "N/A"
                st.markdown(
                    f"""
                    <div class="trend-card">
                        <div style="display:flex; justify-content:space-between; align-items:center;">
                            <div>
                                <div style="font-weight:500; font-size:14px;">{card['name']}</div>
                                <div style="color:#64748b; font-size:12px; margin-top:2px;">
                                    {card['set_name']} &middot; {card['rarity'].title()} &middot; {card['type_line']}
                                </div>
                            </div>
                            <div style="text-align:right;">
                                <div class="metric-value" style="font-size:18px;">{price_display}</div>
                                <div class="metric-label">price</div>
                            </div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.info("No new cards found in the last 14 days.")

    # ── Price Watch Tab ────────────────────────────────────────────────────────
    with trend_tab3:
        format_filter = st.selectbox(
            "Format",
            ["All Formats"] + [f.title() for f in ["standard", "modern", "pioneer", "legacy", "commander", "pauper"]],
            key="price_format",
        )

        fmt = None if format_filter == "All Formats" else format_filter.lower()

        with st.spinner("Loading price data..."):
            expensive = get_expensive_cards(format_name=fmt, limit=20)

        if expensive:
            for card in expensive:
                price = card["price_usd"]
                price_display = f"${price}" if price else "N/A"
                foil_price = card.get("price_usd_foil")
                foil_display = f" (Foil: ${foil_price})" if foil_price else ""

                st.markdown(
                    f"""
                    <div class="trend-card">
                        <div style="display:flex; justify-content:space-between; align-items:center;">
                            <div>
                                <div style="font-weight:500; font-size:14px;">{card['name']}</div>
                                <div style="color:#64748b; font-size:12px; margin-top:2px;">
                                    {card['set_name']} &middot; {card['rarity'].title()}
                                </div>
                            </div>
                            <div style="text-align:right;">
                                <div class="metric-value" style="font-size:18px;">{price_display}</div>
                                <div class="metric-label">USD{foil_display}</div>
                            </div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.info("No price data available for this format.")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# RIGHT COLUMN: TOP CONTENT + AI CHAT
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

with right_col:
    # ── Top Performing Content ─────────────────────────────────────────────────
    st.markdown("### Top Performing Content")

    with st.spinner("Finding trending MTG videos..."):
        videos = get_trending_mtg_videos(days=7, max_results=15)

    if videos:
        for vid in videos[:10]:
            views = vid["views"]
            if views >= 1_000_000:
                views_display = f"{views / 1_000_000:.1f}M"
            elif views >= 1_000:
                views_display = f"{views / 1_000:.1f}K"
            else:
                views_display = str(views)

            st.markdown(
                f"""
                <div class="trend-card">
                    <a href="{vid['url']}" target="_blank"
                       style="font-weight:500; font-size:14px; color:#1a1a2e !important;">
                        {vid['title']}
                    </a>
                    <div style="color:#64748b; font-size:12px; margin-top:4px;">
                        {vid['channel']} &middot; {vid['published']}
                    </div>
                    <div style="display:flex; gap:16px; margin-top:8px;">
                        <div>
                            <span class="metric-value" style="font-size:16px;">{views_display}</span>
                            <span class="metric-label" style="margin-left:4px;">views</span>
                        </div>
                        <div>
                            <span style="color:#64748b; font-size:13px;">
                                {vid['engagement_rate']}% engagement
                            </span>
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.info("No YouTube data. Add your YouTube API key in config.py.")

    # ── AI Idea Checker ────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("### Ask the AI")
    st.caption("Ask if a content idea is good, get video suggestions, or brainstorm topics")

    # Display chat history
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Chat input
    user_input = st.chat_input("Is this a good video idea?", key="idea_chat")

    if user_input:
        # Add user message to history
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        # Build context from current trends
        trend_context_parts = []
        if reddit_posts:
            top_reddit = "\n".join(
                [f"- {p['title']} (r/{p['subreddit']}, {p['score']} upvotes)"
                 for p in reddit_posts[:5]]
            )
            trend_context_parts.append(f"Hot on Reddit:\n{top_reddit}")

        if videos:
            top_vids = "\n".join(
                [f"- {v['title']} by {v['channel']} ({v['views']:,} views)"
                 for v in videos[:5]]
            )
            trend_context_parts.append(f"Top YouTube videos:\n{top_vids}")

        trend_context = "\n\n".join(trend_context_parts)

        # Get AI response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = check_idea(user_input, trending_context=trend_context)
            st.markdown(response)

        st.session_state.chat_history.append(
            {"role": "assistant", "content": response}
        )

# ─── Sidebar: Quick Actions ───────────────────────────────────────────────────

with st.sidebar:
    st.markdown("### Quick Actions")

    if st.button("Generate 5 Video Ideas", use_container_width=True):
        trend_parts = []
        if reddit_posts:
            trend_parts.append(
                "Reddit buzz: "
                + ", ".join([p["title"][:50] for p in reddit_posts[:5]])
            )
        if videos:
            trend_parts.append(
                "Top videos: "
                + ", ".join([v["title"][:50] for v in videos[:5]])
            )

        if trend_parts:
            with st.spinner("Generating ideas..."):
                ideas = generate_ideas_from_trends("\n".join(trend_parts))
            st.markdown(ideas)
        else:
            st.warning("Load some trend data first.")

    st.markdown("---")
    st.markdown("### Search Cards")
    card_query = st.text_input("Card name", placeholder="Black Lotus")
    if card_query:
        with st.spinner("Searching..."):
            results = search_cards(card_query, limit=5)
        for card in results:
            price = f"${card['price_usd']}" if card["price_usd"] else "N/A"
            st.markdown(f"**{card['name']}** - {card['set_name']} ({price})")
            if card["image_small"]:
                st.image(card["image_small"], width=150)

    st.markdown("---")
    st.markdown(
        "<div style='color:#94a3b8; font-size:12px;'>"
        f"Last refreshed: {datetime.now().strftime('%I:%M %p')}"
        "</div>",
        unsafe_allow_html=True,
    )
