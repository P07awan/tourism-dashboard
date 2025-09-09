import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px

# 🔥 MUST be the first Streamlit command
st.set_page_config(
    page_title="Jharkhand Tourism Sentiment Dashboard",
    layout="wide"
)

# Connect to SQLite database
conn = sqlite3.connect(r"C:\Users\DELL\SIH\tourism_sentimental\tourism_reviews.db")
cursor = conn.cursor()

# Check if the table exists
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='reviews';")
if not cursor.fetchone():
    st.warning("⚠️ No reviews found in database. Please insert reviews first.")
else:
    # Load all reviews into DataFrame
    df = pd.read_sql_query("SELECT * FROM reviews", conn)

   

    st.title("🌏 Jharkhand Tourism Sentiment Dashboard")
    st.markdown("#### Explore tourist reviews and sentiment insights across locations.")

    # -------------------
    # Clean sentiment labels
    # -------------------
    df['sentiment_label'] = df['sentiment_label'].str.lower().str.strip()

    # -------------------
    # Summary metrics
    # -------------------
    total_reviews = len(df)
    positive = df[df['sentiment_label'] == 'positive'].shape[0]
    negative = df[df['sentiment_label'] == 'negative'].shape[0]
    neutral = df[df['sentiment_label'] == 'neutral'].shape[0]

    def pct(count):
        return f"{(count / total_reviews * 100):.1f}%" if total_reviews > 0 else "0%"

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("📊 Total Reviews", total_reviews)
    col2.metric("😊 Positive", f"{positive} ({pct(positive)})")
    col3.metric("😐 Neutral", f"{neutral} ({pct(neutral)})")
    col4.metric("☹️ Negative", f"{negative} ({pct(negative)})")

    # -------------------
    # Location filter
    # -------------------
    location_options = ["All"] + list(df['location_id'].unique())
    selected_location = st.selectbox("📍 Select Location", location_options)

    if selected_location != "All":
        df = df[df['location_id'] == selected_location]

    # -------------------
    # All reviews table
    # -------------------
    st.subheader("📝 All Reviews")
    st.dataframe(df[['review_text', 'sentiment_label', 'location_id', 'timestamp']])

    # -------------------
    # Sentiment counts by location
    # -------------------
    sentiment_counts = df.groupby(['location_id', 'sentiment_label']).size().unstack(fill_value=0)

    st.subheader("📊 Sentiment Counts by Location")
    st.dataframe(sentiment_counts)

    # -------------------
    # Visualization
    # -------------------
    st.subheader("📈 Sentiment Visualization")

    # Bar chart
    st.write("### Sentiment Distribution (Bar Chart)")
    st.bar_chart(sentiment_counts)

    # Pie chart - overall sentiment
    st.write("### Overall Sentiment (Pie Chart)")
    pie_data = df['sentiment_label'].value_counts().reset_index()
    pie_data.columns = ['Sentiment', 'Count']
    fig = px.pie(
        pie_data,
        values='Count',
        names='Sentiment',
        color='Sentiment',
        color_discrete_map={'positive': 'green', 'neutral': 'gray', 'negative': 'red'},
        title="Overall Sentiment Distribution"
    )
    st.plotly_chart(fig, use_container_width=True)

# Close the database connection
conn.close()
