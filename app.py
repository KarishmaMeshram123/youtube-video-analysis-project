import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from PIL import Image

# Page Config
st.set_page_config(page_title="YouTube Analytics Dashboard", layout="wide")

# --------------------------
# Custom CSS Styling
st.markdown("""
<style>
body {
    background-color: #121212;
    color: white;
}

h1, h2, h3 {
    color: #FF0000;
    font-family: 'Roboto Slab', serif;
}

.sidebar .sidebar-content {
    background-color: #222;
}

.metric-label {
    color: #F9F9F9;
}
</style>
""", unsafe_allow_html=True)

# --------------------------
# Title and Upload
st.title("📊 YouTube Video Analytics ")
st.markdown("Upload a cleaned YouTube dataset (CSV format) and explore insights country-wise and overall.")

uploaded_file = st.sidebar.file_uploader("Upload Your Cleaned CSV", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file, encoding='latin1')

    # Ensure datetime columns
    df['publish_time'] = pd.to_datetime(df['publish_time'], errors='coerce')
    df['trending_date'] = pd.to_datetime(df['trending_date'], errors='coerce')
    df['days_to_trend'] = (df['trending_date'] - df['publish_time']).dt.days

    # Create Tabs
    tab1, tab2 = st.tabs(["🌍 Overview", "🏳️ Country-Wise Data"])

    # ==========================
    # 🌍 Global Overview Tab
    # ==========================
    with tab1:
        st.header("🌐 Global Video Trends Overview")

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Videos", f"{len(df):,}")
        col2.metric("Most Viewed Video", df.loc[df['views'].idxmax(), 'title'])
        col3.metric("Top Channel", df['channel_title'].value_counts().idxmax())

        st.subheader("📊 Like/Dislike/Comment Ratios")
        fig, ax = plt.subplots(figsize=(12, 6))
        sns.histplot(df['like_ratio'], bins=50, color="green", label="Like Ratio", kde=True)
        sns.histplot(df['dislike_ratio'], bins=50, color="red", label="Dislike Ratio", kde=True)
        sns.histplot(df['comment_ratio'], bins=50, color="orange", label="Comment Ratio", kde=True)
        ax.legend()
        st.pyplot(fig)

        st.subheader("📈 Views vs Likes Correlation")
        fig2, ax2 = plt.subplots()
        sns.scatterplot(data=df, x="views", y="likes", alpha=0.6, color='#1E90FF', ax=ax2)
        st.pyplot(fig2)

    # ==========================
    # 🏳️ Country-Wise Tab
    # ==========================
    with tab2:
        country_list = df['country'].unique().tolist()
        country = st.selectbox("🌍 Select a Country", country_list)
        cdf = df[df['country'] == country]

        st.image(f"https://flagcdn.com/w320/{country.lower()}.png", width=100)
        st.markdown(f"## 🔎 Analysis for {country}")

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Videos", len(cdf))
        col2.metric("Avg. Views", f"{cdf['views'].mean():,.0f}")
        col3.metric("Top Category ID", cdf['category_id'].value_counts().idxmax())

        # Dropdown for Category and Title filter
        with st.expander("🔍 Filters"):
            category_id = st.selectbox("Category ID", sorted(cdf['category_id'].unique()))
            title_kw = st.text_input("Search Keyword in Title")
            if title_kw:
                cdf = cdf[cdf['title'].str.contains(title_kw, case=False, na=False)]
            cdf = cdf[cdf['category_id'] == category_id]

        # Charts
        st.subheader("📅 Days to Trend Distribution")
        fig3, ax3 = plt.subplots()
        sns.histplot(cdf['days_to_trend'], bins=30, color="#9B59B6", kde=True, ax=ax3)
        st.pyplot(fig3)

        st.subheader("📊 Top 10 Most Viewed Videos")
        top10 = cdf.sort_values(by='views', ascending=False).head(10)[['title', 'views']]
        st.dataframe(top10)

        st.subheader("🎥 Slideshow: Top Trending Videos")
        if 'thumbnail_link' in cdf.columns:
            for i, row in cdf.head(5).iterrows():
                st.image(row['thumbnail_link'], caption=row['title'], width=320)
        else:
            st.warning("Thumbnail link column not found in dataset.")

        st.markdown("---")

        st.markdown("👩‍💻 Built by Karishma Meshram for Internship Project - TinkerStream")

else:
    st.warning("⚠️ Please upload a CSV file to continue.")