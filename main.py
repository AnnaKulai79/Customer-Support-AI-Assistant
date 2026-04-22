import os
import sqlite3
import pandas as pd
from datetime import datetime
import json
from dotenv import load_dotenv
from google import genai
import time

# --- 1. SETUP ---
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY)
DB_NAME = "support_tickets.db"
CSV_PATH = "data/sample_tickets.csv"

def init_db()-> None:
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS processed_tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            external_ticket_id TEXT UNIQUE,
            customer_name TEXT,
            email TEXT,
            message TEXT,
            category TEXT,
            priority TEXT,
            sentiment TEXT,
            suggested_response TEXT,
            created_at DATETIME
        )
    ''')
    conn.commit()
    conn.close()

# --- 2. AI LOGIC ---
def analyze_ticket_with_ai(message: str) -> dict | None:
    prompt = f"""
    Analyze this support ticket and return ONLY a JSON object:
    Ticket: "{message}"
    
    JSON structure:
    {{
        "category": "Delivery Issue/Refund Request/Product Defect/Payment Problem/Address Change/General Question/Other",
        "priority": "Low/Medium/High",
        "sentiment": "Positive/Neutral/Negative",
        "response": "Short professional reply in English"
    }}
    """
    try:
        response = client.models.generate_content(model="gemini-3-flash-preview", contents=prompt)
        clean_json = response.text.replace("```json", "").replace("```", "").strip()
        return json.loads(clean_json)
    except Exception as e:
        print(f"AI Error: {e}")
        return None

# --- 3. CORE FUNCTIONS  ---
def safe_ai_call(message: str, retries: int = 3) -> dict | None:
    for attempt in range(retries):
        try:
            result = analyze_ticket_with_ai(message)
            if result:
                return result
        except Exception as e:
            print(f"Attempt {attempt + 1} failed: {e}")
            time.sleep(12)  
    print("All retry attempts exhausted.")
    return None


def process_tickets_from_csv() -> None:
    if not os.path.exists(CSV_PATH):
        print(f"Error: {CSV_PATH} not found! Run generate_data.py first.")
        return

    init_db()
    df = pd.read_csv(CSV_PATH)
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    print(f"Starting batch processing of {len(df)} tickets...")

    for _, row in df.iterrows():
        cursor.execute(
            "SELECT 1 FROM processed_tickets WHERE external_ticket_id = ?",
            (row['ticket_id'],)
        )
        if cursor.fetchone():
            print(f"Skipping {row['customer_name']} (already processed)")
            continue
        print(f"Processing ticket from {row['customer_name']}...")
        
        analysis = safe_ai_call(row['message'])
       
        if analysis:
            cursor.execute('''
                INSERT INTO processed_tickets 
                (external_ticket_id, customer_name, email, message, category, priority,sentiment, suggested_response, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                row['ticket_id'],
                row['customer_name'],
                row['email'],
                row['message'],
                analysis['category'],
                analysis['priority'],
                analysis['sentiment'],
                analysis['response'],
                row['created_at']
            ))
            conn.commit()
            time.sleep(12)
        else:
            print("Skipping due to repeated failure.")
            

    
    conn.close()
    print("Batch processing complete!")

def show_dashboard() -> None:
    conn = sqlite3.connect(DB_NAME)
    query = """
        SELECT category, priority, sentiment, created_at 
        FROM processed_tickets
    """
    df = pd.read_sql_query(query, conn)
    conn.close()

    if df.empty:
        print("\n[!] Database is empty. Use Option 3 to import CSV data.")
        return

    print("\n" + "="*45)
    print("       AI SUPPORT CONTROL PANEL")
    print("="*45)
    print(f"TOTAL TICKETS PROCESSED : {len(df)}")
    print("-" * 45)
    print("TICKETS BY CATEGORY:")
    print(df['category'].value_counts().to_string())
    print("-" * 45)
    if 'sentiment' in df.columns:
        print("CUSTOMER SENTIMENT:")

        sent_counts = df['sentiment'].value_counts()
        for label, count in sent_counts.items():
            percentage = (count / len(df)) * 100
            print(f"{label:10} : {count} ({percentage:.1f}%)")
        print("-" * 45)

    print(f"HIGH-PRIORITY COUNT     : {len(df[df['priority'] == 'High'])}")
    
    # Average tickets per day
    df['date'] = pd.to_datetime(df['created_at']).dt.date
    avg_per_day = len(df) / df['date'].nunique()
    print(f"AVG TICKETS PER DAY     : {avg_per_day:.2f}")
    
    print("-" * 45)
    print("SIMILAR INSIGHTS:")
    payment_urgent = len(df[(df['category'] == 'Payment Problem') & (df['priority'] == 'High')])
    print(f"- Urgent Payment Issues: {payment_urgent}")
    print("="*45)
    delivery_negative = len(df[(df['category'] == 'Delivery Issue') & (df['sentiment'] == 'Negative')])
    print(f"- Negative Delivery Feedback: {delivery_negative}")
    print("="*45)

def add_manual_ticket() -> None:
    name = input("Customer Name: ")
    email = input("Email: ")
    msg = input("Message: ")
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    try:
        # 1. Get the latest ID
        cursor.execute("SELECT external_ticket_id FROM processed_tickets ORDER BY CAST(external_ticket_id AS INTEGER) DESC LIMIT 1")
        last_ticket = cursor.fetchone()
        
        if last_ticket and last_ticket[0]:
            new_id = str(int(last_ticket[0]) + 1)
        else:
            new_id = "3001"
            
        print(f"Analyzing ticket #{new_id}...")
        analysis = safe_ai_call(msg)
        
        if analysis:
            # 2. Insert data 
            cursor.execute('''
                INSERT INTO processed_tickets 
                (external_ticket_id, customer_name, email, message, category, priority, sentiment, suggested_response, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                new_id, name, email, msg, 
                analysis.get('category'), 
                analysis.get('priority'), 
                analysis.get('sentiment'),
                analysis.get('response'), 
                datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            ))
            conn.commit()
            print(f"Successfully saved ticket: {new_id}")

    except Exception as e:
        print(f"Error occurred: {e}")
    finally:
        conn.close()
        print("Done!")

def search_tickets() -> None:
    query = input("\nEnter Ticket ID or Email to search: ").strip()
    conn = sqlite3.connect(DB_NAME)

    df = pd.read_sql_query('''
        SELECT * FROM processed_tickets 
        WHERE external_ticket_id = ? OR email = ?
    ''', conn, params=(query, query))
    conn.close()

    if df.empty:
        print(f"❌ No tickets found for: {query}")
    else:
        print("\n--- Search Results ---")
        print(df.to_string(index=False))

# --- 4. INTERFACE ---
def main():
    init_db()
    while True:
        print("\n--- Customer Support AI Assistant  ---")
        print("1. Add/Process New Ticket")
        print("2. Show Dashboard (Analytics)")
        print("3. Run Batch Process (CSV -> AI -> DB)")
        print("4. Search Ticket (ID/Email)")
        print("5. Exit")
        
        choice = input("\nSelect option: ")
        
        if choice == '1':
            add_manual_ticket()
        elif choice == '2':
            show_dashboard()
        elif choice == '3':
            process_tickets_from_csv()
        elif choice == '4':
            search_tickets() 
        elif choice == '5':
            break
        else:
            print("Wrong input.")

if __name__ == "__main__":
    main()