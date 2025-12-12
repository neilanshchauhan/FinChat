import streamlit as st
import pandas as pd
from datetime import datetime
import os
from dotenv import load_dotenv
from src.data_processor import DataProcessor
from src.query_engine import QueryEngine

load_dotenv()

st.set_page_config(
    page_title="FinChat",
    page_icon="💰",
    layout="wide"
)

st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #777;
        margin-bottom: 2rem;
    }
    .stAlert {
        margin-top: 1rem;
    }
    </style>
""", unsafe_allow_html=True)


@st.cache_resource
def initialize_system():
    """Initialize the data processor and query engine"""
    data_processor = DataProcessor()
    query_engine = QueryEngine()
    return data_processor, query_engine


@st.cache_data
def load_data(_data_processor):
    """Load and preprocess the data"""
    return _data_processor.load_data('data/data.csv')


def main():

    st.markdown('<p class="main-header">💰 FinChat</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Ask questions about your bank transactions in natural language</p>', unsafe_allow_html=True)
    
    if 'query_history' not in st.session_state:
        st.session_state.query_history = []
    
    try:
        data_processor, query_engine = initialize_system()
    except Exception as e:
        st.error(f"❌ Failed to initialize system: {str(e)}")
        st.info("📝 Make sure you have set up your Gemini API key in the .env file")
        st.stop()
    
    with st.spinner("Loading transaction data..."):
        try:
            df = load_data(data_processor)
            st.success(f"✅ Loaded {len(df):,} transactions")
        except FileNotFoundError:
            st.error("❌ Data file not found! Please ensure 'data/data.csv' exists.")
            st.info("📁 Place your data.csv file in the 'data/' directory")
            st.stop()
        except Exception as e:
            st.error(f"❌ Error loading data: {str(e)}")
            st.stop()
    
    with st.sidebar:
        st.header("🔐 Client Selection")
        
        unique_clients = sorted(df['clnt_id'].unique())
        
        selected_client = st.selectbox(
            "Select Client ID:",
            options=unique_clients,
            help="Choose which client's transactions to query"
        )
        
        client_df = df[df['clnt_id'] == selected_client].copy()
        
        st.markdown("---")
        st.subheader("📊 Account Summary")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Transactions", f"{len(client_df):,}")
        with col2:
            st.metric("Date Range", f"{len(client_df['txn_date'].dt.to_period('M').unique())} months")
        
        debits = (client_df['amt'] < 0).sum()
        credits = (client_df['amt'] >= 0).sum()
        st.metric("Debits / Credits", f"{debits:,} / {credits:,}")
        
        st.markdown("---")
        st.subheader("💡 Example Questions")
        st.markdown("""
        - How much did I spend last week?
        - What did I spend on Uber last month?
        - Show my top 5 spending categories
        - What's my average weekly spending?
        - How much did I spend at restaurants in August?
        - What were my largest transactions?
        """)
        
        st.markdown("---")
        if st.button("🗑️ Clear History"):
            st.session_state.query_history = []
            st.rerun()
    
    st.header("💬 Ask a Question")
    
    col1, col2 = st.columns([4, 1])
    with col1:
        user_question = st.text_input(
            "Type your question:",
            placeholder="e.g., How much did I spend last week?",
            label_visibility="collapsed"
        )
    with col2:
        show_code = st.checkbox("Show Code", value=False)
    
    if st.button("🔍 Ask", type="primary", use_container_width=True) or user_question:
        if not user_question:
            st.warning("⚠️ Please enter a question")
        else:
            with st.spinner("🤔 Analyzing your question..."):
                try:

                    result = query_engine.process_query(
                        question=user_question,
                        df=client_df,
                        client_id=selected_client
                    )
                    
                    st.success("✅ Query processed successfully!")
                    
                    st.markdown("### 📝 Answer")
                    st.markdown(f"**{result['answer']}**")
                    
                    details = result.get('details')
                    if details is not None:
                        with st.expander("📊 Detailed Breakdown"):
                            if isinstance(details, pd.DataFrame):
                                st.dataframe(details, use_container_width=True)
                            else:
                                st.write(details)
                    
                    if show_code and result.get('code'):
                        with st.expander("🔧 Generated Code"):
                            st.code(result['code'], language='python')
                    
                    st.session_state.query_history.append({
                        'timestamp': datetime.now(),
                        'question': user_question,
                        'answer': result['answer'],
                        'client_id': selected_client
                    })
                    
                except Exception as e:
                    st.error(f"❌ Error processing query: {str(e)}")
                    st.info("💡 Try rephrasing your question or check the example questions in the sidebar")
    
    if st.session_state.query_history:
        st.markdown("---")
        st.header("📜 Query History")
        
        for i, query in enumerate(reversed(st.session_state.query_history[-5:])):
            with st.expander(f"Q: {query['question'][:100]}..." if len(query['question']) > 100 else f"Q: {query['question']}"):
                st.markdown(f"**Client ID:** {query['client_id']}")
                st.markdown(f"**Time:** {query['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}")
                st.markdown(f"**Answer:** {query['answer']}")
    
    st.markdown("---")
    st.markdown("""
        <div style='text-align: center; color: #777; padding: 1rem;'>
            <p>Bank Transaction Analyzer</p>
            <p style='font-size: 0.9rem;'>Powered by Gemini 2.5 Flash</p>
        </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()