import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="ILO Survey Analytics Dashboard", layout="wide")
st.title("📊 ILO Survey Analytics Dashboard")

import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

file_path = os.path.join(
    BASE_DIR,
    "API_ILO_country_YU (1).csv"
)

df = pd.read_csv(file_path)

@st.cache_data
def load_data():
    df = pd.read_csv(file_path)
    data = df.copy()
    data.drop_duplicates(inplace=True)
    data.columns = data.columns.astype(str).str.strip()
    data['Country Name'] = data['Country Name'].astype('string').str.strip()
    data['Country Code'] = data['Country Code'].astype('string').str.strip()
    year_cols = [col for col in data.columns if col.isdigit()]
    for col in year_cols:
        data[col] = pd.to_numeric(data[col], errors='coerce')
    data.dropna(subset=['Country Name', 'Country Code'], inplace=True)
    
    long_format = data.melt(
        id_vars=['Country Name', 'Country Code'],
        value_vars=year_cols,
        var_name='Year',
        value_name='Value'
    )
    long_format['Year'] = long_format['Year'].astype(int)
    return data, long_format, year_cols

try:
    data, long_df, year_columns = load_data()
    
    # Sidebar Filters
    st.sidebar.header("Dashboard Filters")
    all_countries = sorted(long_df['Country Name'].unique())
    selected_countries = st.sidebar.multiselect(
        "Select Countries to Compare",
        options=all_countries,
        default=['Bangladesh', 'India', 'Pakistan', 'Nepal']
    )
    
    # Create Tabs for Different Charts
    tab1, tab2, tab3, tab4 = st.tabs([
        "📈 Trend Analysis", 
        "🏆 Top/Bottom Countries", 
        "📦 Distributions", 
        "🔥 Heatmaps"
    ])
    
    with tab1:
        st.subheader("Dynamic Country-wise Trend")
        if selected_countries:
            filtered_df = long_df[long_df['Country Name'].isin(selected_countries)]
            fig_line = px.line(
                filtered_df,
                x='Year',
                y='Value',
                color='Country Name',
                markers=True,
                title='Country-wise Trend Over Years'
            )
            fig_line.update_layout(template='plotly_white')
            st.plotly_chart(fig_line, use_container_width=True)
        else:
            st.warning("Please select countries in the sidebar to view trends.")
            
    with tab2:
        st.subheader("Top 10 vs Bottom 10 Countries")
        selected_year = st.selectbox("Select Year", options=year_columns)
        col1, col2 = st.columns(2)
        
        with col1:
            top_10 = data.nlargest(10, selected_year)
            fig_top = px.bar(
                top_10,
                x=selected_year,
                y='Country Name',
                orientation='h',
                title=f'Top 10 Countries in {selected_year}',
                color=selected_year,
                color_continuous_scale='Viridis'
            )
            fig_top.update_layout(template='plotly_white', yaxis={'categoryorder':'total ascending'})
            st.plotly_chart(fig_top, use_container_width=True)
            
        with col2:
            bottom_10 = data.dropna(subset=[selected_year]).nsmallest(10, selected_year)
            fig_bottom = px.bar(
                bottom_10,
                x=selected_year,
                y='Country Name',
                orientation='h',
                title=f'Bottom 10 Countries in {selected_year}',
                color=selected_year,
                color_continuous_scale='Blues'
            )
            fig_bottom.update_layout(template='plotly_white', yaxis={'categoryorder':'total descending'})
            st.plotly_chart(fig_bottom, use_container_width=True)
            
    with tab3:
        st.subheader("Year-wise Value Distribution")
        fig_box = px.box(
            long_df,
            x='Year',
            y='Value',
            color='Year',
            title='Distribution of Survey Values over the Years'
        )
        fig_box.update_layout(template='plotly_white')
        st.plotly_chart(fig_box, use_container_width=True)
        
    with tab4:
        st.subheader("Year-wise Correlation Matrix")
        corr_matrix = data[year_columns].corr()
        fig_heatmap = px.imshow(
            corr_matrix,
            text_auto='.2f',
            color_continuous_scale='RdBu_r',
            title='Year-wise Correlation'
        )
        st.plotly_chart(fig_heatmap, use_container_width=True)
        
except Exception as e:
    st.error(f"Error setting up dashboard: {e}")
