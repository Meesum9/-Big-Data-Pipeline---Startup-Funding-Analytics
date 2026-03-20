"""
Streamlit Dashboard for Big Data Pipeline - Startup Funding Analytics
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import seaborn as sns
from datetime import datetime, timedelta
import sys
import os

# Add src directory to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from database import db_manager
from config import Config

# Configure Streamlit page
st.set_page_config(
    page_title="Startup Funding Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #1f77b4;
    }
    .sidebar-section {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

class Dashboard:
    """Main dashboard class for startup funding analytics"""
    
    def __init__(self):
        self.data_cache = {}
        self.refresh_interval = 300  # 5 minutes
    
    def load_data(self, force_refresh=False):
        """Load data from database with caching"""
        cache_key = 'dashboard_data'
        current_time = datetime.now()
        
        if (cache_key in self.data_cache and 
            not force_refresh and 
            (current_time - self.data_cache[cache_key]['timestamp']).seconds < self.refresh_interval):
            return self.data_cache[cache_key]['data']
        
        try:
            # Load all necessary data
            data = {
                'startups': self._safe_query("SELECT * FROM startups"),
                'funding_rounds': self._safe_query("""
                    SELECT fr.*, s.name as startup_name 
                    FROM funding_rounds fr 
                    JOIN startups s ON fr.startup_id = s.id
                """),
                'industries': self._safe_query("SELECT * FROM industries"),
                'summary_stats': self._get_summary_stats()
            }
            
            # Cache the data
            self.data_cache[cache_key] = {
                'data': data,
                'timestamp': current_time
            }
            
            return data
            
        except Exception as e:
            st.error(f"Error loading data: {e}")
            return None
    
    def _safe_query(self, query):
        """Safely execute database query"""
        try:
            return db_manager.execute_query(query)
        except Exception as e:
            st.warning(f"Database query failed: {e}")
            return pd.DataFrame()
    
    def _get_summary_stats(self):
        """Get summary statistics"""
        stats = {}
        
        try:
            # Total startups
            stats['total_startups'] = self._safe_query("SELECT COUNT(*) as count FROM startups").iloc[0]['count']
            
            # Total funding
            funding_stats = self._safe_query("""
                SELECT 
                    COUNT(*) as total_rounds,
                    COALESCE(SUM(raised_amount_usd), 0) as total_funding,
                    COALESCE(AVG(raised_amount_usd), 0) as avg_funding
                FROM funding_rounds 
                WHERE raised_amount_usd IS NOT NULL
            """)
            
            if not funding_stats.empty:
                stats.update(funding_stats.iloc[0].to_dict())
            
            # Funding by stage
            stats['funding_by_stage'] = self._safe_query("""
                SELECT 
                    deal_stage,
                    COUNT(*) as count,
                    COALESCE(SUM(raised_amount_usd), 0) as total_amount,
                    COALESCE(AVG(raised_amount_usd), 0) as avg_amount
                FROM funding_rounds 
                WHERE deal_stage IS NOT NULL AND raised_amount_usd IS NOT NULL
                GROUP BY deal_stage
                ORDER BY total_amount DESC
            """)
            
            # Yearly trends
            stats['yearly_trends'] = self._safe_query("""
                SELECT 
                    EXTRACT(YEAR FROM announced_date) as year,
                    COUNT(*) as rounds_count,
                    COALESCE(SUM(raised_amount_usd), 0) as total_funding,
                    COUNT(DISTINCT startup_id) as unique_startups
                FROM funding_rounds 
                WHERE announced_date IS NOT NULL
                GROUP BY EXTRACT(YEAR FROM announced_date)
                ORDER BY year
            """)
            
        except Exception as e:
            st.warning(f"Error getting summary stats: {e}")
        
        return stats
    
    def render_header(self):
        """Render dashboard header"""
        st.markdown('<h1 class="main-header">🚀 Startup Funding Analytics Dashboard</h1>', unsafe_allow_html=True)
        st.markdown("---")
    
    def render_sidebar(self):
        """Render sidebar with controls"""
        st.sidebar.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.sidebar.header("📊 Dashboard Controls")
        
        # Refresh button
        if st.sidebar.button("🔄 Refresh Data"):
            self.load_data(force_refresh=True)
            st.sidebar.success("Data refreshed!")
            st.experimental_rerun()
        
        # Time range filter
        if 'yearly_trends' in self.data and not self.data['yearly_trends'].empty:
            years = sorted(self.data['yearly_trends']['year'].astype(int).unique())
            if years:
                selected_years = st.sidebar.multiselect(
                    "Select Years",
                    options=years,
                    default=years[-5:] if len(years) > 5 else years
                )
        
        # Deal stage filter
        if 'funding_by_stage' in self.data and not self.data['funding_by_stage'].empty:
            stages = self.data['funding_by_stage']['deal_stage'].unique()
            selected_stages = st.sidebar.multiselect(
                "Select Deal Stages",
                options=stages,
                default=stages[:5] if len(stages) > 5 else stages
            )
        
        st.sidebar.markdown('</div>', unsafe_allow_html=True)
        
        return selected_years if 'selected_years' in locals() else None, selected_stages if 'selected_stages' in locals() else None
    
    def render_metrics(self):
        """Render key metrics cards"""
        if not self.data or 'summary_stats' not in self.data:
            return
        
        stats = self.data['summary_stats']
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.metric(
                label="🏢 Total Startups",
                value=f"{stats.get('total_startups', 0):,}"
            )
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            total_funding = stats.get('total_funding', 0)
            st.metric(
                label="💰 Total Funding",
                value=f"${total_funding:,.0f}" if total_funding > 0 else "$0"
            )
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col3:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            total_rounds = stats.get('total_rounds', 0)
            st.metric(
                label="📈 Funding Rounds",
                value=f"{total_rounds:,}"
            )
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col4:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            avg_funding = stats.get('avg_funding', 0)
            st.metric(
                label="📊 Avg. Round Size",
                value=f"${avg_funding:,.0f}" if avg_funding > 0 else "$0"
            )
            st.markdown('</div>', unsafe_allow_html=True)
    
    def render_funding_trends(self):
        """Render funding trends over time"""
        if 'yearly_trends' not in self.data or self.data['yearly_trends'].empty:
            return
        
        st.header("📈 Funding Trends Over Time")
        
        trends_df = self.data['yearly_trends'].copy()
        trends_df['year'] = trends_df['year'].astype(int)
        
        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Total Funding by Year', 'Number of Rounds by Year', 
                          'Unique Startups by Year', 'Average Funding by Year'),
            specs=[[{"secondary_y": False}, {"secondary_y": False}],
                   [{"secondary_y": False}, {"secondary_y": False}]]
        )
        
        # Total funding
        fig.add_trace(
            go.Bar(x=trends_df['year'], y=trends_df['total_funding'], 
                   name='Total Funding', marker_color='#1f77b4'),
            row=1, col=1
        )
        
        # Number of rounds
        fig.add_trace(
            go.Bar(x=trends_df['year'], y=trends_df['rounds_count'], 
                   name='Number of Rounds', marker_color='#ff7f0e'),
            row=1, col=2
        )
        
        # Unique startups
        fig.add_trace(
            go.Bar(x=trends_df['year'], y=trends_df['unique_startups'], 
                   name='Unique Startups', marker_color='#2ca02c'),
            row=2, col=1
        )
        
        # Average funding
        fig.add_trace(
            go.Bar(x=trends_df['year'], y=trends_df['avg_funding'], 
                   name='Average Funding', marker_color='#d62728'),
            row=2, col=2
        )
        
        fig.update_layout(
            height=600,
            showlegend=False,
            title_text="Funding Trends Analysis"
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def render_deal_stage_analysis(self):
        """Render deal stage analysis"""
        if 'funding_by_stage' not in self.data or self.data['funding_by_stage'].empty:
            return
        
        st.header("🎯 Deal Stage Analysis")
        
        stage_df = self.data['funding_by_stage'].copy()
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Funding by stage (bar chart)
            fig = px.bar(
                stage_df.head(10),
                x='deal_stage',
                y='total_amount',
                title='Total Funding by Deal Stage',
                labels={'total_amount': 'Total Funding (USD)', 'deal_stage': 'Deal Stage'},
                color='total_amount',
                color_continuous_scale='Blues'
            )
            fig.update_xaxes(tickangle=45)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Number of rounds by stage (pie chart)
            fig = px.pie(
                stage_df.head(8),
                values='count',
                names='deal_stage',
                title='Distribution of Funding Rounds by Stage'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Detailed table
        st.subheader("📋 Deal Stage Details")
        stage_df_display = stage_df.copy()
        stage_df_display['total_amount'] = stage_df_display['total_amount'].apply(
            lambda x: f"${x:,.0f}" if x > 0 else "$0"
        )
        stage_df_display['avg_amount'] = stage_df_display['avg_amount'].apply(
            lambda x: f"${x:,.0f}" if x > 0 else "$0"
        )
        
        st.dataframe(stage_df_display, use_container_width=True)
    
    def render_top_startups(self):
        """Render top startups by funding"""
        if 'funding_rounds' not in self.data or self.data['funding_rounds'].empty:
            return
        
        st.header("🏆 Top Funded Startups")
        
        # Aggregate funding by startup
        startup_funding = self.data['funding_rounds'].groupby('startup_name').agg({
            'raised_amount_usd': ['sum', 'count', 'mean'],
            'deal_stage': lambda x: ', '.join(sorted(set(x.dropna().unique())))
        }).round(2)
        
        startup_funding.columns = ['Total Funding', 'Number of Rounds', 'Average Funding', 'Deal Stages']
        startup_funding = startup_funding.sort_values('Total Funding', ascending=False).head(20)
        
        # Format for display
        startup_funding['Total Funding'] = startup_funding['Total Funding'].apply(
            lambda x: f"${x:,.0f}" if x > 0 else "$0"
        )
        startup_funding['Average Funding'] = startup_funding['Average Funding'].apply(
            lambda x: f"${x:,.0f}" if x > 0 else "$0"
        )
        
        st.dataframe(startup_funding, use_container_width=True)
    
    def render_database_status(self):
        """Render database connection status"""
        st.header("🗄️ Database Status")
        
        try:
            # Check database connection
            tables_info = {}
            tables = ['startups', 'funding_rounds', 'industries', 'investors']
            
            for table in tables:
                if db_manager.table_exists(table):
                    info = db_manager.get_table_info(table)
                    tables_info[table] = info
            
            # Display status
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("📊 Table Statistics")
                for table, info in tables_info.items():
                    if info and 'row_count' in info:
                        st.metric(
                            label=f"📋 {table.title()}",
                            value=f"{info['row_count']:,} rows"
                        )
            
            with col2:
                st.subheader("🔗 Connection Status")
                st.success("✅ Database Connected")
                st.info(f"📅 Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                
        except Exception as e:
            st.error(f"❌ Database Error: {e}")
    
    def run(self):
        """Run the main dashboard"""
        # Load data
        self.data = self.load_data()
        
        if not self.data:
            st.error("❌ Unable to load data. Please check database connection.")
            return
        
        # Render components
        self.render_header()
        
        # Get sidebar filters
        selected_years, selected_stages = self.render_sidebar()
        
        # Render metrics
        self.render_metrics()
        
        # Render main charts
        self.render_funding_trends()
        self.render_deal_stage_analysis()
        self.render_top_startups()
        
        # Render database status
        self.render_database_status()
        
        # Footer
        st.markdown("---")
        st.markdown(
            "<div style='text-align: center; color: #666;'>"
            "🚀 Big Data Pipeline - Startup Funding Analytics | "
            f"Last refresh: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            "</div>", 
            unsafe_allow_html=True
        )

# Main application
def main():
    """Main Streamlit application"""
    try:
        dashboard = Dashboard()
        dashboard.run()
    except Exception as e:
        st.error(f"Application Error: {e}")
        st.error("Please check your database connection and configuration.")

if __name__ == "__main__":
    main()
