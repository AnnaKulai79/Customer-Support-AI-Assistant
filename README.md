# 🛠️ AI Customer Support Assistant

## 📝 Project Summary
This is a lightweight, AI-powered customer support solution designed for an e-commerce environment. The system automates the processing of customer tickets by categorizing issues, assigning priority levels, analyzing customer sentiment, and generating professional responses using the **Google Gemini 3 Flash Preview** model. All processed data is stored in a local SQLite database for easy retrieval and analytics.

---

## 🚀 How to Run

### 1. Prerequisites
* Python 3.9 or higher
* A Google Gemini API Key

### 2. Installation
Clone the repository and install the required dependencies:
```bash
pip install -r requirements.txt
```
### 3. Configuration
Create a `.env` file in the root directory and add your API key:

```env
GEMINI_API_KEY = your_api_key_here
```

### 4. Usage
* **Step 1: Generate Data** (Optional) – Create the initial CSV dataset:

```bash
python generate_data.py
```

* **Step 2: Start the Assistant**:

```bash
python main.py
```
* **Step 3: Explore Options**:
    * Use **Batch Process** to import and analyze the CSV data.
    * Use **Show Dashboard** to see real-time analytics.
    * Use **Search** to find specific tickets by ID or Email.

---

## 📂 Project Structure

<details>
<summary>Click to expand full directory tree</summary>

```text
ACADEMY SMART PROJECT/
├── .venv/
├── data/
│   └── sample_tickets.csv
├── .env
├── .gitignore
├── example_env
├── generate_data.py
├── main.py
├── README.md
├── requirements.txt
└── support_tickets.db
```

</details>

---

## 🏗️ Technical Decisions & Architecture

* **Core Model**: Powered by **Gemini 3 Flash Preview**. This provides high-speed reasoning and professional-grade text classification.
* **Modern Python Standards**: The codebase utilizes **Python Type Hinting** (`dict | None`, `str`, etc.) to ensure better readability, easier debugging, and IDE support.
* **Database Management**: Integrated **SQLite** with custom logic to handle ID casting (`CAST AS INTEGER`), ensuring manual and batch tickets are synchronized correctly.
* **Error Handling**: Implemented a robust `safe_ai_call` wrapper with **exponential backoff/retry logic** to handle network instability and strict API rate limits.

---

## ⏳ Tradeoffs & Future Improvements

* **API Rate Limits**: The project is optimized for the Gemini Free Tier, which is restricted to **5 requests per minute (RPM)** and **20 requests per day (RPD)**. 
* **Stable Batch Processing**: To prevent "429 Too Many Requests" errors, the script uses a **12-second delay** between API calls during batch processing. This ensures 100% reliability at the cost of processing speed.
* **Pre-filled Database**: A pre-processed `support_tickets.db` is included. This allows you to test **Dashboard** and **Search** features instantly without consuming your daily API quota. 
* **Interactive Testing**: You can still use the **"Add/Process New Ticket"** option to test AI analysis for individual cases manually.
* **Future Scalability**: Transitioning to **PostgreSQL** and implementing **Asynchronous API calls** (with a paid tier) would significantly increase throughput.

---

## 🛠️ How to Check Your API Limits
If you encounter any issues with processing, you can verify your current quota:
1. Visit [Google AI Studio](https://aistudio.google.com/).
2. Navigate to the **Rate Limit** tab in the left menu.
3. Look for **Gemini 3 Flash** to see your remaining RPM and RPD.