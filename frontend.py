import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import random
import time
import requests
import base64  # <-- needed for local background image
import os


# --- Page Configuration ---
st.set_page_config(
    page_title="Personal Finance Chatbot",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)
# --- Background Image Function ---
def add_bg_from_local(image_file):
    with open(image_file, "rb") as f:
        encoded_string = base64.b64encode(f.read()).decode()
    st.markdown(
        f"""
        <style>
        .stapp {{
            background-image: url:("https://ibb.co/5x8T1M1V");
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

# ✅ Call it (make sure bg.jpg exists in same folder)
add_bg_from_local("bg.jpg")


# --- Custom CSS for Styling ---
st.markdown("""
<style>
h1, h2, h3, h4, h5, h6 {
    color: #2c3e50;
}
.stButton>button {
    border-radius: 8px;
    padding: 10px 20px;
    font-size: 16px;
    border: none;
    cursor: pointer;
    transition: background-color 0.3s ease;
    box-shadow: 2px 2px 5px rgba(0,0,0,0.2);
}
.stButton>button:hover {
    background-color: #218838;
}
.stTextInput>div>div>input {
    border-radius: 8px;
    border: 1px solid #ced4da;
    padding: 10px;
    box-shadow: inset 1px 1px 3px rgba(0,0,0,0.1);
}
.chat-message {
    padding: 10px 15px;
    border-radius: 15px;
}
.user-message {
    background-color: #e0f2f7;
    align-self: flex-end;
}
.bot-message {
    background-color: #d1e7dd;
    align-self: flex-start;
}
.stExpander {
    border-radius: 8px;
    border: 1px solid #ced4da;
    box-shadow: 2px 2px 5px rgba(0,0,0,0.1);
}
</style>
""", unsafe_allow_html=True)


# --- Session State Initialization ---
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "savings" not in st.session_state:
    st.session_state.savings = 15000.00
if "investments" not in st.session_state:
    st.session_state.investments = 25000.00
if "income" not in st.session_state:
    st.session_state.income = 3000.00
if "expenses" not in st.session_state:
    st.session_state.expenses = {"Rent": 1000.00, "Groceries": 400.00, "Utilities": 200.00, "Transport": 150.00}
if "goals" not in st.session_state:
    st.session_state.goals = []
if "profile" not in st.session_state:
    st.session_state.profile = {"name": "User", "risk_tolerance": "Medium", "financial_knowledge": "Intermediate", "email": "user@example.com"}
if "alerts" not in st.session_state:
    st.session_state.alerts = ["Welcome to your Personal Finance Chatbot! Start exploring the tabs."]
if "user_type" not in st.session_state:
    st.session_state.user_type = "Student"


# --- External LLM call via Flask backend ---
def send_to_llm(query):
    try:
        response = requests.post(
            "http://127.0.0.1:5000/chat",   # ✅ Flask backend endpoint
            json={"message": query, "user_type": st.session_state.user_type}
        )
        if response.status_code == 200:
            return response.json().get("reply", "🤖 Sorry, I got no response from the model.")
        else:
            return f"⚠️ Backend error: {response.status_code}"
    except Exception as e:
        return f"❌ Could not reach backend: {e}"


# --- Chatbot Logic ---
def get_chatbot_response(user_input):
    user_input_lower = user_input.lower()
    responses = {
        "hello": "Hi there! How can I help you with your finances today?",
        "hi": "Hello! What's on your mind regarding your money?",
        "how are you": "I'm a bot, but I'm ready to assist you! How can I be of service?",
        "dashboard": "Sure, check out the 'Dashboard' tab for your financial overview.",
        "budget": "The 'Budgeting' tab is where you can track your income and expenses. Would you like to set a new budget?",
        "goals": "You can set and track your financial goals in the 'Financial Goals' tab. What's your next big goal?",
        "education": "Head over to the 'Educational Resources' tab to learn more about personal finance.",
        "profile": "In the 'User Profile' tab, you can customize your preferences.",
        "savings": f"Your current savings are ${st.session_state.savings:,.2f}.",
        "investments": f"Your current investments are ${st.session_state.investments:,.2f}. Diversification is key!",
        "tax": "Tax information can be complex. I recommend consulting a professional for specific advice, but I can provide general information if you ask a specific tax-related question.",
        "thank you": "You're welcome! Let me know if you need anything else.",
        "bye": "Goodbye! Have a financially productive day!",
    }

    if "expense" in user_input_lower or "spend" in user_input_lower:
        total_expenses = sum(st.session_state.expenses.values())
        return f"Your total monthly expenses are ${total_expenses:,.2f}. Are you looking to cut down on any particular category?"
    if "income" in user_input_lower or "earn" in user_input_lower:
        return f"Your current recorded monthly income is ${st.session_state.income:,.2f}. Great job!"
    if "add expense" in user_input_lower:
        return "You can add new expenses in the 'Budgeting' tab. Simply enter the category and amount!"
    if "add goal" in user_input_lower:
        return "Go to the 'Financial Goals' tab to add a new goal and track your progress!"

    for keyword, response in responses.items():
        if keyword in user_input_lower:
            return response

    return send_to_llm(user_input)


# --- Features ---
def chat_interface():
    st.header("💬 Interactive Chat Interface")
    st.write("Ask me anything about your finances or use the tabs above for specific tools!")
    
    user_type_options = ["Student", "Professional"]
    st.session_state.user_type = st.radio("I am a:", user_type_options, index=user_type_options.index(st.session_state.user_type))

    chat_container = st.container(height=300, border=True)
    with chat_container:
        for role, message in st.session_state.chat_history:
            if role == "user":
                st.markdown(f'<div class="chat-message user-message"><b>You ({st.session_state.user_type}):</b> {message}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="chat-message bot-message"><b>Bot:</b> {message}</div>', unsafe_allow_html=True)
        st.markdown("---")

    user_input = st.chat_input("Type your message here...")
    if user_input:
        st.session_state.chat_history.append(("user", user_input))
        with st.spinner("Thinking..."):
            time.sleep(random.uniform(0.5, 1.5))
            bot_response = get_chatbot_response(user_input)
            st.session_state.chat_history.append(("bot", bot_response))
            st.rerun()


def personalized_dashboard():
    st.header("📊 Personalized Dashboard")
    st.write("Here's a quick overview of your financial health.")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="Total Savings", value=f"${st.session_state.savings:,.2f}")
    with col2:
        st.metric(label="Total Investments", value=f"${st.session_state.investments:,.2f}")
    with col3:
        total_tax_placeholder = (st.session_state.income * 0.15)
        st.metric(label="Estimated Annual Tax", value=f"${total_tax_placeholder * 12:,.2f}")

    st.subheader("Asset Allocation (Example)")
    labels = ['Savings', 'Investments', 'Other Assets']
    values = [st.session_state.savings, st.session_state.investments, 5000.00]

    fig = go.Figure(data=[go.Pie(labels=labels, values=values, hole=.3)])
    fig.update_layout(title_text="Your Current Financial Pie")
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Monthly Cash Flow")
    total_income = st.session_state.income
    total_expenses = sum(st.session_state.expenses.values())
    net_flow = total_income - total_expenses
    st.markdown(f"""
    - Monthly Income: ${total_income:,.2f}
    - Total Monthly Expenses: ${total_expenses:,.2f}
    - Net Cash Flow: ${net_flow:,.2f}
    """)

    if net_flow > 0:
        st.success("You have a positive cash flow! Keep it up. 📈")
    elif net_flow < 0:
        st.error("Your expenses exceed your income. Time to review your budget! 📉")
    else:
        st.info("Your income matches your expenses. Consider increasing savings or investments.")


def budgeting_tools():
    st.header("💰 Budgeting Tools")
    st.write("Manage your income and expenses to stay on track.")

    st.subheader("Monthly Income")
    new_income = st.number_input("Enter your monthly income:", min_value=0.0, value=float(st.session_state.income), step=100.0)
    if new_income != st.session_state.income:
        st.session_state.income = new_income
        st.success(f"Monthly income updated to ${new_income:,.2f}!")

    st.subheader("Monthly Expenses")
    st.info("Current Expenses:")
    for category, amount in st.session_state.expenses.items():
        st.write(f"- {category}: ${amount:,.2f}")

    expense_category = st.text_input("New Expense Category:")
    expense_amount = st.number_input("Amount:", min_value=0.0, step=10.0, format="%.2f")
    add_expense_button = st.button("Add Expense")

    if add_expense_button and expense_category and expense_amount > 0:
        st.session_state.expenses[expense_category] = expense_amount
        st.success(f"Added '{expense_category}' with amount ${expense_amount:,.2f}.")
        st.rerun()

    st.subheader("Budget Summary")
    total_expenses = sum(st.session_state.expenses.values())
    remaining_budget = st.session_state.income - total_expenses
    st.markdown(f"""
    - Total Income: ${st.session_state.income:,.2f}
    - Total Expenses: ${total_expenses:,.2f}
    - Remaining Budget: ${remaining_budget:,.2f}
    """)

    if remaining_budget >= 0:
        st.success("You are within your budget! 🎉")
    else:
        st.warning("You are over budget. Consider adjusting your spending. ⚠️")


def financial_goal_setting():
    st.header("🎯 Financial Goal Setting")
    st.write("Set your financial goals and track your progress.")

    st.subheader("Your Current Goals")
    if not st.session_state.goals:
        st.info("No goals set yet. Start by adding one below!")
    else:
        for i, goal in enumerate(st.session_state.goals):
            progress = (goal["saved"] / goal["target"]) * 100 if goal["target"] > 0 else 0
            st.markdown(f"{goal['name']} (Target: ${goal['target']:,.2f}, Saved: ${goal['saved']:,.2f})")
            st.progress(float(progress / 100))
            if progress >= 100:
                st.success(f"Goal '{goal['name']}' achieved! Congratulations! 🏆")
            else:
                st.info(f"{progress:,.2f}% complete. Keep going!")
                
            col_goal_update, col_goal_delete = st.columns([1,1])
            with col_goal_update:
                add_to_goal = st.number_input(f"Add amount to '{goal['name']}':", min_value=0.0, step=10.0, format="%.2f", key=f"add_to_goal_{i}")
                if st.button(f"Update '{goal['name']}'", key=f"update_goal_btn_{i}"):
                    st.session_state.goals[i]["saved"] += add_to_goal
                    st.success(f"Added ${add_to_goal:,.2f} to '{goal['name']}'.")
                    st.rerun()
            with col_goal_delete:
                if st.button(f"Delete '{goal['name']}'", key=f"delete_goal_btn_{i}"):
                    del st.session_state.goals[i]
                    st.success(f"Goal '{goal['name']}' deleted.")
                    st.rerun()
            st.markdown("---")

    st.subheader("Set a New Goal")
    new_goal_name = st.text_input("Goal Name (e.g., 'House Down Payment'):")
    new_goal_target = st.number_input("Target Amount:", min_value=0.0, step=1000.0, format="%.2f")
    add_goal_button = st.button("Add New Goal")

    if add_goal_button and new_goal_name and new_goal_target > 0:
        st.session_state.goals.append({"name": new_goal_name, "target": new_goal_target, "saved": 0.0})
        st.success(f"Goal '{new_goal_name}' with target ${new_goal_target:,.2f} added!")
        st.rerun()


def educational_resources():
    st.header("📚 Educational Resources")
    st.write("Enhance your financial literacy with these resources.")

    st.subheader("Articles & Guides")
    st.markdown("""
    - Understanding Personal Finance Basics - https://www.investopedia.com/personal-finance-4427760
    - Guide to Saving Money - https://www.nerdwallet.com/article/finance/how-to-save-money
    - Beginner's Guide to Investing - https://www.schwab.com/how-to-invest/how-to-start-investing
    - Navigating Taxes: A Simple Explanation - https://apps.irs.gov/app/understandingTaxes/student/tax_tutorials.jsp
    """)


def alerts_and_notifications():
    st.header("🔔 Alerts and Notifications")
    st.write("Stay informed about your financial activities.")

    if not st.session_state.alerts:
        st.info("No new alerts.")
    else:
        for alert in st.session_state.alerts:
            st.warning(f"🚨 {alert}")
        st.markdown("---")

    if st.button("Simulate Low Balance Alert"):
        st.session_state.alerts.append("Low Balance Warning: Your checking account balance is below $500!")
        st.rerun()


def user_profile_customization():
    st.header("👤 User Profile Customization")
    st.write("Personalize your chatbot experience.")

    st.subheader("Basic Information")
    st.session_state.profile["name"] = st.text_input("Your Name:", value=st.session_state.profile["name"])
    st.session_state.profile["email"] = st.text_input("Email (for notifications):", value=st.session_state.profile["email"])

    st.subheader("Financial Preferences")
    risk_options = ["Low", "Medium", "High", "Aggressive"]
    st.session_state.profile["risk_tolerance"] = st.selectbox(
        "Investment Risk Tolerance:",
        options=risk_options,
        index=risk_options.index(st.session_state.profile["risk_tolerance"])
    )

    knowledge_options = ["Beginner", "Intermediate", "Advanced"]
    st.session_state.profile["financial_knowledge"] = st.selectbox(
        "Financial Knowledge Level:",
        options=knowledge_options,
        index=knowledge_options.index(st.session_state.profile["financial_knowledge"])
    )

    if st.button("Save Profile Changes"):
        st.success("Your profile has been updated!")


def feedback_mechanism():
    st.header("📝 Feedback and Suggestions")
    st.write("Help us improve the chatbot!")

    feedback_text = st.text_area("What do you think? Share your feedback here:")
    if st.button("Submit Feedback"):
        if feedback_text:
            st.success("Thank you for your feedback! We appreciate it.")
        else:
            st.error("Please enter some feedback before submitting.")


# --- Main Application Layout ---
st.title("Welcome to Your Personal Finance Assistant! 🤖")
st.markdown("Your smart companion for managing money, setting goals, and boosting financial literacy.")
st.markdown("---")

tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "💬 Chat", "📊 Dashboard", "💰 Budgeting", "🎯 Goals", "📚 Education", "🔔 Alerts & Feedback", "👤 Profile"
])

with tab1:
    chat_interface()
with tab2:
    personalized_dashboard()
with tab3:
    budgeting_tools()
with tab4:
    financial_goal_setting()
with tab5:
    educational_resources()
with tab6:
    alerts_and_notifications()
    feedback_mechanism()
with tab7:
    user_profile_customization()

st.sidebar.markdown("### About This App")
st.sidebar.info(
    "This is a prototype Personal Finance Chatbot frontend built with Streamlit. "
    "It demonstrates key features for managing personal finances. "
    "Security features like encryption and 2FA are backend implementations "
    "and are assumed in a full application, not directly visible in this frontend."
)
st.sidebar.markdown(f"Current User: {st.session_state.profile['name']}")
