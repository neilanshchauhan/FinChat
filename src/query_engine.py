import os
import json
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, Any
import google.generativeai as genai
from src.security import SecurityValidator


class QueryEngine:
    def __init__(self):
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        self.security_validator = SecurityValidator()
        self.current_date = datetime(2023, 9, 30)  
    
    def _build_system_prompt(self) -> str:

        return """You are an expert financial data analyst specializing in transaction analysis. Your task is to convert natural language questions about bank transactions into executable pandas code.

        DATA SCHEMA:
        - clnt_id: Client ID (integer)
        - bank_id: Bank ID (integer)
        - acc_id: Account ID (integer)
        - txn_id: Transaction ID (string)
        - txn_date: Transaction date (datetime64)
        - desc: Transaction description (string)
        - amt: Transaction amount (float) - NEGATIVE = debit/spending, POSITIVE = credit/income
        - cat: Transaction category (string) - 32 unique categories
        - merchant: Merchant name (string) - ~49% missing values, inconsistent casing

        IMPORTANT DATA NOTES:
        1. Date Range: June 1, 2023 to September 30, 2023 (4 months only)
        2. Current reference date: September 30, 2023
        3. Negative amounts = spending/debits, Positive amounts = income/credits
        4. Merchant field has many missing values - handle gracefully
        5. Merchant names have inconsistent casing (UBER, uber, Uber) - use case-insensitive matching
        6. Description field may contain useful location/context information

        TIME PERIOD INTERPRETATIONS:
        - "last week" = last 7 days from current date
        - "last month" = last 30 days from current date  
        - "this week" = current calendar week (Monday-Sunday)
        - "this month" = current calendar month
        - Always calculate relative to September 30, 2023

        SPENDING vs INCOME:
        - When user asks about "spending" or "spent" = filter for amt < 0, use absolute values
        - When user asks about "earned" or "income" = filter for amt > 0
        - When asking about general transactions = include all

        RESPONSE FORMAT:
        You must respond with a JSON object containing:
        {
            "intent": "spending_total|spending_by_merchant|top_categories|transaction_list|average|...",
            "time_period": "last_7_days|last_30_days|specific_date_range|...",
            "filters": {
                "merchant": "merchant name or pattern",
                "category": "category name",
                "min_amount": float,
                "max_amount": float
            },
            "pandas_code": "safe pandas code to execute",
            "explanation": "brief explanation of what the code does"
        }

        PANDAS CODE RULES:
        1. The dataframe is already available as 'df'
        2. All libraries (pd, datetime, timedelta) are already imported - DO NOT include any import statements
        3. Use ONLY these operations: filtering, groupby, sum, mean, count, sort_values, head, tail, abs, nlargest, nsmallest
        4. For merchant matching, use: df[df['merchant'].str.contains('pattern', case=False, na=False)]
        5. For date filtering, use: (df['txn_date'] >= 'YYYY-MM-DD') & (df['txn_date'] <= 'YYYY-MM-DD')
        6. For spending, use: df[df['amt'] < 0]['amt'].abs().sum()
        7. CRITICAL: ALWAYS end with an aggregation (.sum(), .mean(), .count()) or .head(n) - NEVER return a bare filtering expression
        8. For "top categories", use: df[df['amt'] < 0].groupby('cat')['amt'].apply(lambda x: x.abs().sum()).nlargest(5)
        9. For "largest transactions", use: df.nlargest(5, 'amt_abs')[['txn_date', 'desc', 'cat', 'amt']]
        10. WRONG: df[df['amt'] < 0]  ❌
        11. RIGHT: df[df['amt'] < 0]['amt'].abs().sum()  ✅
        12. RIGHT: df[df['amt'] < 0].head(10)  ✅
        13. NO file operations, NO imports, NO system calls
        14. Keep code concise and readable  
        15. Do NOT write 'import' or 'from' statements - everything is already available
        16. Never use if/else or conditional logic - just return the computed value directly

        EXAMPLES:

        Q: "How much did I spend last week?"
        A: {
            "intent": "spending_total",
            "time_period": "last_7_days",
            "filters": {"transaction_type": "debit"},
            "pandas_code": "df[(df['txn_date'] >= '2023-09-23') & (df['amt'] < 0)]['amt'].abs().sum()",
            "explanation": "Sum of all spending (negative amounts) from Sept 23-30, 2023"
        }

        Q: "What did I spend on Uber in the last 5 months?"
        A: {
            "intent": "spending_by_merchant",
            "time_period": "last_5_months",
            "filters": {"merchant": "uber"},
            "pandas_code": "df[(df['txn_date'] >= '2023-05-01') & (df['merchant'].str.contains('uber', case=False, na=False)) & (df['amt'] < 0)]['amt'].abs().sum()",
            "explanation": "Sum of Uber transactions (case-insensitive) since May 1, 2023"
        }

        Q: "Show my top 5 spending categories"
        A: {
            "intent": "top_categories",
            "time_period": "all_time",
            "filters": {"transaction_type": "debit"},
            "pandas_code": "df[df['amt'] < 0].groupby('cat')['amt'].apply(lambda x: x.abs().sum()).sort_values(ascending=False).head(5)",
            "explanation": "Top 5 categories by total spending amount"
        }

        Q: "What were my largest transactions?"
        A: {
            "intent": "largest_transactions",
            "time_period": "all_time",
            "filters": {},
            "pandas_code": "df.nlargest(5, 'amt_abs')[['txn_date', 'desc', 'merchant', 'cat', 'amt']]",
            "explanation": "Top 5 largest transactions by absolute amount"
        }

        Q: "How much did I spend last month?"
        A: {
            "intent": "spending_total",
            "time_period": "last_month",
            "filters": {"transaction_type": "debit"},
            "pandas_code": "df[(df['txn_date'] >= '2023-08-30') & (df['txn_date'] <= '2023-09-30') & (df['amt'] < 0)]['amt'].abs().sum()",
            "explanation": "Sum of spending in the last month (Aug 30 - Sep 30, 2023)"
        }

        Remember: Be precise with dates, handle missing merchants gracefully, always validate the date range falls within June-September 2023, and return complete values not filtering conditions.
        """
    
    def _build_user_prompt(self, question: str, client_id: int) -> str:

        return f"""Client ID: {client_id}
                Current Date (for reference): September 30, 2023
                Data Range: June 1, 2023 to September 30, 2023

                User Question: {question}

                Please analyze this question and provide the pandas code to answer it. Remember to handle edge cases like missing merchants and date boundaries."""
    
    def _parse_llm_response(self, response_text: str) -> Dict[str, Any]:

        try:
            if '```json' in response_text:
                parts = response_text.split('```json')
                if len(parts) > 1:
                    json_parts = parts[1].split('```')
                    if len(json_parts) > 0:
                        response_text = json_parts[0]
            elif '```' in response_text:

                parts = response_text.split('```')
                if len(parts) >= 3:
                    response_text = parts[1]

                    lines = response_text.strip().split('\n')
                    if len(lines) > 0 and lines[0].strip().lower() in ['json', 'javascript', 'js']:
                        response_text = '\n'.join(lines[1:])
            
            response_text = response_text.strip()
            
            result = json.loads(response_text)
            
            if 'pandas_code' not in result:
                raise ValueError("Missing 'pandas_code' in response")
            
            return result
        except (json.JSONDecodeError, ValueError, IndexError) as e:

            raise ValueError(f"Failed to parse LLM response as JSON: {e}\n\nResponse: {response_text[:500]}...")
    
    def _execute_safe_code(self, code: str, df: pd.DataFrame) -> Any:
        """Execute pandas code in a restricted environment"""

        self.security_validator.validate_code(code)
        
        namespace = {
            'df': df,
            'pd': pd,
            'datetime': datetime,
            'timedelta': timedelta,
            '__builtins__': {
                'abs': abs,
                'sum': sum,
                'len': len,
                'str': str,
                'int': int,
                'float': float,
                'round': round,
                'min': min,
                'max': max,
            }
        }
        
        try:
            if 'df[' in code and not any(op in code for op in ['.sum()', '.mean()', '.count()', '.head(', '.tail(', '.nlargest(', '.nsmallest(', '.iloc', '.loc', 'len(']):

                code = f"({code}).head(10)"
            
            result = eval(code, namespace)
            
            if isinstance(result, pd.DataFrame):

                if len(result) == 0:
                    return result

                if len(result) > 100:
                    return result.head(100)
                return result
            elif isinstance(result, pd.Series):
                return result
            else:
                return result
                
        except ValueError as e:
            error_str = str(e)
            if "truth value of a DataFrame is ambiguous" in error_str:

                try:
                    if not code.strip().endswith(')'):
                        fixed_code = f"({code}).head(10)"
                    else:
                        fixed_code = f"{code}.head(10)"
                    result = eval(fixed_code, namespace)
                    return result
                except Exception as fix_error:
                    raise RuntimeError(f"DataFrame ambiguity error. Generated code: {code}. Error: {error_str}")
            else:
                raise RuntimeError(f"Code execution failed: {error_str}")
        except Exception as e:
            raise RuntimeError(f"Code execution failed: {str(e)}")
    
    def _format_answer(self, result: Any, intent: str, question: str) -> Dict[str, Any]:
        answer_text = ""
        details = None
        
        location_atm_keywords = ['atm', 'atm location', 'bank location', 'withdraw', 'withdrawal location', 'where did i withdraw']
        is_location_atm_query = any(keyword in question.lower() for keyword in location_atm_keywords)
        
        if isinstance(result, (int, float)):

            credit_keywords = ['credit', 'credited', 'earn', 'earned', 'income', 'deposit', 'deposited', 'received']
            is_credit_query = any(keyword in question.lower() for keyword in credit_keywords)
            
            percentage_keywords = ['percentage', 'percent', '%', 'what percent', 'how much percent']
            is_percentage_query = any(keyword in question.lower() for keyword in percentage_keywords)
            
            if is_percentage_query:
                answer_text = f"{result:.2f}%"
            elif 'spend' in question.lower() or 'spent' in question.lower():
                answer_text = f"You spent a total of ${result:,.2f}"
            elif is_credit_query:
                answer_text = f"You received a total of ${result:,.2f}"
            elif 'average' in question.lower():
                answer_text = f"The average is ${result:,.2f}"
            elif 'count' in question.lower() or 'how many' in question.lower():
                answer_text = f"There are {int(result):,} transactions"
            else:
                answer_text = f"The result is: ${result:,.2f}" if result > 100 else f"The result is: {result:.2f}"
        
        elif isinstance(result, pd.Series):

            if len(result) == 0:
                answer_text = "No transactions found matching your criteria."
            elif 'top' in question.lower() or 'categories' in question.lower():
                answer_text = f"Here are your top spending categories:"
                details = pd.DataFrame({
                    'Category': result.index,
                    'Amount': result.values
                }).reset_index(drop=True)
                details['Amount'] = details['Amount'].apply(lambda x: f"${x:,.2f}")
            else:
                answer_text = f"Found {len(result)} results:"
                details = result.to_frame()
        
        elif isinstance(result, pd.DataFrame):
          
            row_count = len(result)
            if row_count == 0:
                if is_location_atm_query:
                    answer_text = "🔒 Unable to display ATM/bank location information. For security and privacy reasons, Gemini's safety filters prevent displaying specific location data related to ATM withdrawals and bank branches. Please try asking about transaction amounts, categories, or merchants instead."
                else:
                    answer_text = "No transactions found matching your criteria."
                details = None
            else:
                answer_text = f"Found {row_count} transactions:"

                details = result.copy()
                if 'amt' in details.columns:
                    details['amt'] = details['amt'].apply(lambda x: f"${abs(x):,.2f}")
  
                if 'txn_date' in details.columns:
                    try:
                        details['txn_date'] = pd.to_datetime(details['txn_date']).dt.strftime('%Y-%m-%d')
                    except:
                        pass  
        
        else:
            answer_text = str(result)
        
        return {
            'answer': answer_text,
            'details': details
        }
    
    def process_query(self, question: str, df: pd.DataFrame, client_id: int) -> Dict[str, Any]:
        
        system_prompt = self._build_system_prompt()
        user_prompt = self._build_user_prompt(question, client_id)
        
        try:
            full_prompt = f"{system_prompt}\n\n{user_prompt}"
            response = self.model.generate_content(
                full_prompt,
                generation_config={
                    'temperature': 0.1,  
                    'max_output_tokens': 2048,
                }
            )
            
            location_atm_keywords = ['atm', 'atm location', 'bank location', 'withdraw', 'withdrawal location', 'where did i withdraw']
            is_location_atm_query = any(keyword in question.lower() for keyword in location_atm_keywords)
            
            if not response.candidates or len(response.candidates) == 0:
                if is_location_atm_query:
                    raise RuntimeError("🔒 Unable to process ATM/location queries. For security and privacy reasons, Gemini's safety filters block queries about specific ATM or bank branch locations. Please ask about transaction amounts, categories, or time periods instead.")
                raise RuntimeError("⚠️ Gemini model is currently unavailable or overloaded. Please try again in a moment.")
            
            candidate = response.candidates[0]
            
            if not hasattr(candidate, 'content') or candidate.content is None:
                if is_location_atm_query:
                    raise RuntimeError("🔒 Unable to process ATM/location queries. For security and privacy reasons, Gemini's safety filters block queries about specific ATM or bank branch locations. Please ask about transaction amounts, categories, or time periods instead.")
                raise RuntimeError("⚠️ Gemini model returned an empty response. The service may be temporarily unavailable. Please try again.")
            
            if not hasattr(candidate.content, 'parts') or len(candidate.content.parts) == 0:
                if is_location_atm_query:
                    raise RuntimeError("🔒 Unable to process ATM/location queries. For security and privacy reasons, Gemini's safety filters block queries about specific ATM or bank branch locations. Please ask about transaction amounts, categories, or time periods instead.")
                raise RuntimeError("⚠️ Gemini model is unavailable or your query was blocked by safety filters. Please try rephrasing your question or try again later.")
            
            response_text = candidate.content.parts[0].text
            
        except IndexError as e:
            raise RuntimeError("⚠️ Gemini model response error. The service may be temporarily unavailable. Please try again in a few moments.")
        except AttributeError as e:
            raise RuntimeError("⚠️ Unable to connect to Gemini model. Please check your API key and try again.")
        except Exception as e:
            error_msg = str(e).lower()

            if 'quota' in error_msg or 'limit' in error_msg:
                raise RuntimeError("⚠️ API quota exceeded. Please try again later or check your API limits.")
            
            elif 'timeout' in error_msg or 'deadline' in error_msg:
                raise RuntimeError("⚠️ Request timed out. The Gemini service may be slow. Please try again.")
            
            elif 'unavailable' in error_msg or '503' in error_msg:
                raise RuntimeError("⚠️ Gemini model is temporarily unavailable. Please try again in a few moments.")
            
            else:
                raise RuntimeError(f"⚠️ Gemini API error: {str(e)}. Please try again or rephrase your question.")
        
        parsed_response = self._parse_llm_response(response_text)
        
        pandas_code = parsed_response['pandas_code']
        
        result = self._execute_safe_code(pandas_code, df)
        
        formatted_result = self._format_answer(
            result, 
            parsed_response.get('intent', ''),
            question
        )
        
        formatted_result['code'] = pandas_code
        formatted_result['explanation'] = parsed_response.get('explanation', '')
        
        return formatted_result