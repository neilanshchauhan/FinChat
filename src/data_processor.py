import pandas as pd
import numpy as np
from datetime import datetime
from typing import Optional


class DataProcessor:
    def __init__(self):
        self.data = None
    
    def load_data(self, filepath: str) -> pd.DataFrame:
    
        df = pd.read_csv(filepath)
        
        df = self._preprocess_data(df)
        
        self.data = df
        
        return df
    
    def _preprocess_data(self, df: pd.DataFrame) -> pd.DataFrame:

        df = df.copy()
        
        # Date is in this format => DD/MM/YYYY HH:MM (e.g., 31/07/2023 0:00)
        df['txn_date'] = pd.to_datetime(df['txn_date'], format='%d/%m/%Y %H:%M', errors='coerce')
        
        if 'merchant' in df.columns:
            df['merchant_normalized'] = df['merchant'].str.strip().str.lower()
        
        df['amt'] = pd.to_numeric(df['amt'], errors='coerce')
        
        if 'cat' in df.columns:
            df['cat'] = df['cat'].str.strip()
        
        if 'desc' in df.columns:
            df['desc'] = df['desc'].str.strip()
        
        df = df.sort_values('txn_date').reset_index(drop=True)
        
        df['txn_year'] = df['txn_date'].dt.year
        df['txn_month'] = df['txn_date'].dt.month
        df['txn_week'] = df['txn_date'].dt.isocalendar().week
        df['txn_day_of_week'] = df['txn_date'].dt.day_name()
        
        df['is_debit'] = df['amt'] < 0
        df['is_credit'] = df['amt'] >= 0
        
        df['amt_abs'] = df['amt'].abs()
        
        return df
    
    def get_client_data(self, df: pd.DataFrame, client_id: int) -> pd.DataFrame:
       
        return df[df['clnt_id'] == client_id].copy()
    
    def get_data_summary(self, df: pd.DataFrame) -> dict:
       
        summary = {
            'total_transactions': len(df),
            'total_clients': df['clnt_id'].nunique(),
            'date_range': {
                'start': df['txn_date'].min(),
                'end': df['txn_date'].max()
            },
            'total_spending': df[df['amt'] < 0]['amt'].abs().sum(),
            'total_income': df[df['amt'] >= 0]['amt'].sum(),
            'categories': df['cat'].nunique(),
            'merchants': df['merchant'].nunique(),
            'missing_merchants': df['merchant'].isna().sum(),
            'missing_merchant_pct': (df['merchant'].isna().sum() / len(df)) * 100
        }
        return summary
    
    def get_category_breakdown(self, df: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
        
        category_spending = df[df['amt'] < 0].groupby('cat').agg({
            'amt': lambda x: x.abs().sum(),
            'txn_id': 'count'
        }).sort_values('amt', ascending=False).head(top_n)
        
        category_spending.columns = ['Total Spending', 'Transaction Count']
        
        return category_spending 
    
    def get_merchant_breakdown(self, df: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
      
        merchant_spending = df[(df['amt'] < 0) & (df['merchant'].notna())].groupby('merchant').agg({
            'amt': lambda x: x.abs().sum(),
            'txn_id': 'count'
        }).sort_values('amt', ascending=False).head(top_n)
        
        merchant_spending.columns = ['Total Spending', 'Transaction Count']
        
        return merchant_spending
    
    def get_time_series_data(self, df: pd.DataFrame, frequency: str = 'W') -> pd.DataFrame:
    
        debits = df[df['amt'] < 0].copy()
        
        time_series = debits.set_index('txn_date').resample(frequency).agg({
            'amt': lambda x: x.abs().sum(),
            'txn_id': 'count'
        })
        
        time_series.columns = ['Spending', 'Transaction Count']
        
        return time_series
    
    def search_transactions(
        self, 
        df: pd.DataFrame,
        merchant: Optional[str] = None,
        category: Optional[str] = None,
        min_amount: Optional[float] = None,
        max_amount: Optional[float] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> pd.DataFrame:
        
        filtered_df = df.copy()
        
        if merchant:
            filtered_df = filtered_df[
                filtered_df['merchant'].str.contains(merchant, case=False, na=False)
            ]
        
        if category:
            filtered_df = filtered_df[filtered_df['cat'] == category]
        
        if min_amount is not None:
            filtered_df = filtered_df[filtered_df['amt_abs'] >= min_amount]
        
        if max_amount is not None:
            filtered_df = filtered_df[filtered_df['amt_abs'] <= max_amount]
        
        if start_date:
            start_dt = pd.to_datetime(start_date)
            filtered_df = filtered_df[filtered_df['txn_date'] >= start_dt]
        
        if end_date:
            end_dt = pd.to_datetime(end_date)
            filtered_df = filtered_df[filtered_df['txn_date'] <= end_dt]
        
        return filtered_df