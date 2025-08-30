from flask import Flask, request, jsonify
import random
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

app = Flask(__name__)

# ---------------------
# Load Granite Model (Safe for CPU)
# ---------------------
try:
    tokenizer = AutoTokenizer.from_pretrained("ibm-granite/granite-3.1-1b-a400m-instruct")
    model = AutoModelForCausalLM.from_pretrained("ibm-granite/granite-3.1-1b-a400m-instruct")
    model.to("cpu")  # Ensure model runs on CPU
except Exception as e:
    print(f"⚠️ Error loading model: {e}")
    tokenizer = None
    model = None

# ---------------------
# Rule-Based Bot Logic
# ---------------------
def get_bot_response(user_input, user_type="student"):
    user_input_lower = user_input.lower()

    # --- Savings Guidance ---
    if "save" in user_input_lower or "invest" in user_input_lower:
        responses = [
            "Try the 50/30/20 rule: save 20% of pocket money." if user_type == "student" else "Target 20-30% of salary for savings + investments.",
            "Even ₹500 per month builds an emergency fund!" if user_type == "student" else "Split: 10% emergency, 10% SIPs, rest long-term goals.",
            "Auto-transfer small amounts weekly to savings." if user_type == "student" else "Automate salary transfer to investments on payday."
        ]
        return random.choice(responses)

    # --- Tax Guidance ---
    elif "tax" in user_input_lower:
        return "If deductions > ₹3L → Old Regime. Else → New Regime may save tax."

    # --- Budget Guidance ---
    elif "budget" in user_input_lower:
        return "Here’s a sample budget split:\nNeeds 50% | Wants 30% | Savings 20%."

    # --- PPF/ELSS ---
    elif "ppf" in user_input_lower or "elss" in user_input_lower:
        return "PPF = safe & long-term, ELSS = higher growth with risk."

    # --- Emergency Fund ---
    elif "emergency" in user_input_lower:
        return "Keep 3–6 months of expenses in liquid funds or savings."

    # --- Spending Insights ---
    elif "spend" in user_input_lower or "expenses" in user_input_lower or "cost" in user_input_lower:
        if "food" in user_input_lower or "delivery" in user_input_lower:
            return "Track food delivery using an expense app. Limit weekly budget & cook twice a week to save!"
        elif "shopping" in user_input_lower:
            return "Make a shopping list before buying. Avoid impulsive online purchases!"
        elif "travel" in user_input_lower:
            return "Use public transport or shared rides for daily travel. For vacations, plan & book early."
        elif "entertainment" in user_input_lower:
            return "Cut down subscriptions you don’t use often. Try free alternatives like YouTube or podcasts."
        else:
            return "Reduce unnecessary expenses by tracking them weekly. Small cuts = big savings!"

    # --- Fallback to Granite LLM ---
    else:
        return get_granite_response(user_input)

# ---------------------
# Granite Fallback LLM Logic
# ---------------------
def get_granite_response(user_input):
    if not user_input.strip():
        return "Please type something."

    if not tokenizer or not model:
        return "LLM model not available at the moment."

    try:
        messages = [{"role": "user", "content": user_input}]
        inputs = tokenizer.apply_chat_template(
            messages,
            add_generation_prompt=True,
            return_tensors="pt"
        ).to("cpu")

        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=120,
                do_sample=True,
                temperature=0.7
            )

        response = tokenizer.decode(
            outputs[0][inputs["input_ids"].shape[-1]:],
            skip_special_tokens=True
        )
        return response.strip()
    except Exception as e:
        print(f"LLM generation error: {e}")
        return "Sorry, I couldn't generate a response right now."

# ---------------------
# Flask API Endpoint
# ---------------------
@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    user_input = data.get("message", "")
    user_type = data.get("user_type", "student")
    response = get_bot_response(user_input, user_type)
    return jsonify({"reply": response})

# ---------------------
# App Runner
# ---------------------
if __name__ == "__main__":
    torch.set_num_threads(4)  # Optimize CPU usage
    print("🚀 Backend running at: http://127.0.0.1:5000/")
    app.run(host="127.0.0.1", port=5000, debug=True)