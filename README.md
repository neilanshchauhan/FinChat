# 💰 FinChat

A sophisticated AI-powered bank transaction analysis tool that allows users to query their financial data using natural language. Built with Streamlit and powered by Google's Gemini AI, this application converts natural language questions into executable pandas code to provide instant insights into spending patterns, transaction history, and financial behavior.

---

## 🎯 App Overview

**FinChat** is an intelligent personal finance chat assistant. It enables users to interact with their transaction data conversationally, eliminating the need for complex SQL queries or manual data filtering. The app uses Google's Gemini 2.5 Flash model to understand user intent, generate secure pandas code, and execute queries against transaction data in real-time.

**Key Highlights:**

- 🤖 **AI-Powered Query Engine**: Converts natural language to executable pandas code
- 🔐 **Multi-Client Support**: Securely filter transactions by client ID
- 📊 **Rich Data Insights**: Analyze spending patterns, categories, merchants, and time periods
- 🛡️ **Secure Code Execution**: Sandboxed environment with comprehensive security validation
- 📈 **Interactive Visualizations**: Display transaction details in easy-to-read tables
- 🕐 **Query History**: Track previous questions and answers for reference

---

## ✨ Features

### Core Functionality

- **Natural Language Querying**: Ask questions like "How much did I spend on Uber last month?" or "What are my top 5 spending categories?"
- **Time-Based Analysis**: Query transactions by week, month, or custom date ranges
- **Merchant & Category Insights**: Filter and analyze spending by specific merchants or transaction categories
- **Transaction Type Detection**: Automatically distinguish between debits (spending) and credits (income)
- **Intelligent Date Handling**: Understands relative time expressions like "last week" or "this month"
- **Code Transparency**: Option to view the generated pandas code for each query

### Security Features

- **Sandboxed Code Execution**: LLM-generated code runs in a restricted environment
- **Security Validation**: Blocks dangerous operations (file I/O, network access, imports)
- **API Key Protection**: Environment-based configuration for sensitive credentials
- **Input Sanitization**: Validates and cleans user input to prevent injection attacks

---

## 🚀 Project Setup

### Prerequisites

- **Python 3.8+** (tested with Python 3.9)
- **pip** (Python package manager)
- **Google Gemini API Key** (free tier available)

### Step 1: Create Virtual Environment

It's recommended to use a virtual environment to isolate project dependencies:

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

You should see `(venv)` prefix in your terminal prompt, indicating the virtual environment is active.

### Step 2: Install Dependencies

Install all required Python packages:

```bash
pip install -r requirements.txt
```

**Installed Packages:**

- `streamlit==1.29.0` - Web application framework
- `pandas==2.1.3` - Data manipulation and analysis
- `google-generativeai==0.3.1` - Google Gemini API client
- `python-dotenv==1.0.0` - Environment variable management
- `plotly==5.18.0` - Interactive visualizations (optional)

### Step 3: Create Google Gemini API Key

1. **Visit Google AI Studio**: Go to [https://aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey)

2. **Sign In**: Log in with your Google account

3. **Create API Key**:

   - Click on "Create API Key" button
   - Select an existing project or create a new one
   - Copy the generated API key (starts with `AIza...`)

4. **Important**: Keep this key secure and never share it publicly

### Step 4: Configure Environment Variables

Create a `.env` file in the project root directory (if not already present):

```bash
# Create .env file
touch .env
```

Add your Gemini API key to the `.env` file:

```env
GEMINI_API_KEY=your_api_key_here
```

**Example:**

```env
GEMINI_API_KEY=AIzaSyDXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
```

⚠️ **Security Note**: Never commit the `.env` file to version control. The repository includes `.env` in `.gitignore` by default.

---

## 📦 Project Structure

```
BankTransactionAnalyzer/
├── app.py                      # Main Streamlit application
├── config.py                   # Configuration settings
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables (API keys)
├── data/
│   └── data.csv      # Transaction data (257,063 rows)
├── notebooks/
│   └── EDA.ipynb  # Exploratory data analysis
└── src/
    ├── __init__.py            # Package initialization
    ├── data_processor.py      # Data loading and preprocessing
    ├── query_engine.py        # Natural language query processing
    └── security.py            # Code security validation
```

---

## 🏃 How to Run the App

### Starting the Application

With your virtual environment activated and all setup steps completed:

```bash
streamlit run app.py
```

### Expected Output

You should see output similar to:

```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.1.xxx:8501
```

### Opening the App

The app will automatically open in your default web browser at `http://localhost:8501`. If it doesn't open automatically, manually navigate to the URL shown in the terminal.

### Stopping the App

Press `Ctrl+C` in the terminal to stop the Streamlit server.

---

## 📱 How to Use the App

### Step 1: Select Your Client ID

1. Look at the **left sidebar** under "🔐 Client Selection"
2. Use the dropdown menu to select your **Client ID**
3. Each client ID represents a unique user with their own transaction history
4. The sidebar will automatically update to show:
   - Total transaction count for that client
   - Date range covered (in months)
   - Breakdown of debits vs. credits

**Example:**

- Client ID: `880`
- Total Transactions: `189,986`
- Date Range: `4 months` (June - September 2023)
- Debits/Credits: `182,693 / 7,293`

### Step 2: Ask Questions in Natural Language

1. In the main panel, find the text input box under "💬 Ask a Question"
2. Type your question in plain English
3. Click the "🔍 Ask" button or press Enter

**Example Questions:**

**Spending Analysis:**

- "How much did I spend last week?"
- "What did I spend on Uber last month?"
- "Show me my largest transactions"
- "What's my average weekly spending?"

**Category Insights:**

- "Show my top 5 spending categories"
- "How much did I spend on groceries in August?"
- "What percentage of my spending is on restaurants?"

**Merchant Analysis:**

- "How much did I spend at Starbucks?"
- "Show me all transactions from Amazon"
- "What's my total spending at gas stations?"

**Time-Based Queries:**

- "How much did I spend in July?"
- "Show me transactions from the first week of September"
- "What's my spending trend over the last 3 months?"

**Income/Credit Queries:**

- "Show me all credit transactions"
- "What's my total income this month?"

### Step 3: Review the Results

After clicking "Ask", the app will:

1. **Process Your Query** (usually takes 2-5 seconds)

   - Shows "🤔 Analyzing your question..." spinner

2. **Display the Answer**

   - Main answer appears in bold text
   - Example: "You spent a total of $12,543.67"

3. **Show Detailed Breakdown** (if applicable)

   - Click "📊 Detailed Breakdown" expander to see tables
   - View transaction lists, category breakdowns, or merchant details
   - Data is formatted with currency symbols and proper date formats

4. **View Generated Code** (optional)
   - Check the "Show Code" checkbox before asking
   - Click "🔧 Generated Code" expander
   - See the pandas code that was generated and executed
   - Useful for learning and verification

### Step 4: Check Query History

- Scroll down to the "📜 Query History" section
- See your last 5 questions with timestamps
- Each entry shows:
  - The question asked
  - Client ID used
  - Timestamp of the query
  - The answer received
- Click on any history item to expand and view details

### Step 5: Try Example Questions

If you're unsure what to ask:

1. Check the **"💡 Example Questions"** section in the sidebar
2. Click or copy any example question
3. Paste it into the question box
4. Modify it to match your needs

### Additional Features

**Clear History:**

- Click "🗑️ Clear History" button in the sidebar
- Removes all query history from the current session

**Account Summary:**

- View real-time metrics in the sidebar:
  - Total transactions for selected client
  - Date range coverage
  - Debit/credit transaction counts

---

## 🔧 Technical Architecture

### Data Flow

```
User Question
    ↓
[Streamlit UI] (app.py)
    ↓
[Security Sanitization] (security.py)
    ↓
[Query Engine] (query_engine.py)
    ↓
[Google Gemini API] (gemini-2.5-flash)
    ↓
[LLM Response Parsing] (JSON extraction)
    ↓
[Security Validation] (security.py)
    ↓
[Sandboxed Code Execution] (restricted eval)
    ↓
[Result Formatting] (query_engine.py)
    ↓
[UI Display] (Streamlit dataframes/text)
```

### Key Technologies

- **Streamlit**: Web framework for rapid prototyping with Python
- **Google Gemini 2.5 Flash**: Large language model for code generation
- **Pandas**: Data manipulation and analysis library
- **Python 3.9**: Core programming language
- **python-dotenv**: Environment variable management

### Design Patterns

- **Separation of Concerns**: Each module has a single, well-defined responsibility
- **Caching**: `@st.cache_resource` and `@st.cache_data` for performance
- **Error Handling**: Comprehensive try-catch blocks with user-friendly messages
- **Security First**: Multi-layer validation before code execution
- **Prompt Engineering**: Detailed system prompts for consistent LLM behavior

---

## 📄 Source Code Documentation

### 1. `src/data_processor.py`

**Purpose**: Handles data loading, preprocessing, and analysis operations.

#### Key Functions:

- **`load_data(filepath)`** - Loads CSV data, applies preprocessing, returns cleaned DataFrame
- **`_preprocess_data(df)`** - Parses dates, converts data types, normalizes text, adds temporal features (`txn_year`, `txn_month`, `is_debit`, `amt_abs`)
- **`get_client_data(df, client_id)`** - Filters transactions for a specific client
- **`get_data_summary(df)`** - Returns statistics (total transactions, date range, spending/income totals, category/merchant counts)
- **`get_category_breakdown(df, top_n)`** - Groups spending by category, returns top N with totals and counts
- **`get_merchant_breakdown(df, top_n)`** - Groups spending by merchant, returns top N (excludes missing merchants)
- **`get_time_series_data(df, frequency)`** - Resamples spending over time (daily/weekly/monthly)
- **`search_transactions(...)`** - Filters transactions by merchant, category, amount range, and date range

---

### 2. `src/query_engine.py`

**Purpose**: Converts natural language to pandas code using Gemini AI and executes queries securely.

#### Key Functions:

- **`__init__()`** - Initializes Gemini API client, sets up security validator, configures reference date
- **`_build_system_prompt()`** - Creates detailed prompt with data schema, constraints, pandas rules, and examples
- **`_build_user_prompt(question, client_id)`** - Formats user question with context (client ID, date range)
- **`_parse_llm_response(response_text)`** - Extracts and validates JSON from Gemini response
- **`_execute_safe_code(code, df)`** - Validates and runs pandas code in sandboxed environment (limited namespace, auto-correction for bare filters)
- **`_format_answer(result, intent, question)`** - Converts raw results to user-friendly text with formatted tables
- **`process_query(question, df, client_id)`** - Main pipeline: builds prompts → calls Gemini → parses response → validates → executes → formats answer

---

### 3. `src/security.py`

**Purpose**: Validates LLM-generated code to prevent security vulnerabilities.

#### Key Components:

**`SecurityValidator` Class**

- **`FORBIDDEN_KEYWORDS`** - Blocks dangerous operations: `import`, `exec`, `eval`, `open`, `os`, `sys`, `subprocess`, `pickle`, etc.
- **`FILE_OPERATIONS`** - Blocks file I/O: `to_csv`, `read_csv`, `to_excel`, etc.
- **`NETWORK_OPERATIONS`** - Blocks network access: `requests`, `urllib`, `http`, `socket`
- **`ALLOWED_OPERATIONS`** - Permits safe pandas operations: `groupby`, `sum`, `mean`, `filter`, `head`, `tail`, etc.

#### Key Functions:

- **`validate_code(code)`** - Main validation: checks forbidden keywords, file ops, network ops, suspicious patterns, and syntax
- **`_check_suspicious_patterns(code)`** - Detects multiple statements, DataFrame reassignment, malicious lambdas
- **`_validate_syntax(code)`** - Ensures balanced parentheses, brackets, and braces
- **`sanitize_user_input(user_input)`** - Cleans user questions (strips whitespace, removes null bytes, truncates to 500 chars)
- **`SecurityError`** - Custom exception for security violations

---

### 4. `src/__init__.py`

**Purpose**: Package initialization file enabling imports like `from src.data_processor import DataProcessor`.

---
