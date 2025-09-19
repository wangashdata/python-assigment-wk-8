import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud
import re
from collections import Counter
import io

# Function to load and clean data
@st.cache_data
def load_data():
    try:
        df = pd.read_csv('metadata.csv')
        df.dropna(subset=['title', 'abstract', 'publish_time', 'authors'], inplace=True)
        df['publish_time'] = pd.to_datetime(df['publish_time'], errors='coerce')
        df['publication_year'] = df['publish_time'].dt.year
        return df
    except FileNotFoundError:
        st.error("Error: 'metadata.csv' not found. Please ensure the file is in the same directory.")
        return pd.DataFrame()

# Load the data
df_cleaned = load_data()

# Check if data was loaded successfully
if not df_cleaned.empty:
    st.title("CORD-19 Data Explorer 🔬")
    st.write("A simple exploration of COVID-19 research papers using the CORD-19 dataset.")

    st.sidebar.header("Filter Options")

    # Interactive widget: Select year range
    min_year = int(df_cleaned['publication_year'].min())
    max_year = int(df_cleaned['publication_year'].max())
    year_range = st.sidebar.slider(
        "Select Year Range",
        min_value=min_year,
        max_value=max_year,
        value=(min_year, max_year)
    )

    # Filter data based on the selected year range
    filtered_df = df_cleaned[(df_cleaned['publication_year'] >= year_range[0]) & (df_cleaned['publication_year'] <= year_range[1])]

    # Display a sample of the filtered data
    st.header("Sample of Filtered Data")
    st.dataframe(filtered_df[['title', 'authors', 'journal', 'publication_year']].head(10))

    st.markdown("---")

    # Add visualizations
    st.header("Key Visualizations")

    # 1. Publications by Year
    st.subheader("Number of Publications by Year")
    papers_by_year = filtered_df['publication_year'].value_counts().sort_index()
    fig1, ax1 = plt.subplots(figsize=(10, 6))
    papers_by_year.plot(kind='bar', color='skyblue', ax=ax1)
    ax1.set_title('Number of Publications by Year')
    ax1.set_xlabel('Publication Year')
    ax1.set_ylabel('Number of Papers')
    st.pyplot(fig1)

    # 2. Top Publishing Journals
    st.subheader("Top 10 Publishing Journals")
    top_journals = filtered_df['journal'].value_counts().head(10)
    fig2, ax2 = plt.subplots(figsize=(12, 8))
    sns.barplot(x=top_journals.values, y=top_journals.index, palette='viridis', ax=ax2)
    ax2.set_title('Top 10 Publishing Journals')
    ax2.set_xlabel('Number of Papers')
    ax2.set_ylabel('Journal')
    st.pyplot(fig2)

    # 3. Word Cloud
    st.subheader("Word Cloud of Paper Titles")
    all_titles = ' '.join(filtered_df['title']).lower()
    words = re.findall(r'\b\w+\b', all_titles)
    stopwords = set(['a', 'an', 'the', 'of', 'in', 'and', 'for', 'with', 'on', 'is', 'as', 'by', 'are', 'covid', '19', 'from', 'disease', 'sars', 'cov', 'can'])
    filtered_words = [word for word in words if word not in stopwords and len(word) > 2]
    
    if filtered_words:
        wordcloud = WordCloud(width=800, height=400, background_color='white').generate(' '.join(filtered_words))
        fig3, ax3 = plt.subplots(figsize=(10, 5))
        ax3.imshow(wordcloud, interpolation='bilinear')
        ax3.axis('off')
        st.pyplot(fig3)
    else:
        st.write("Not enough data to generate a word cloud for the selected year range.")