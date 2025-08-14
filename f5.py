import gradio as gr
import requests
import json
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import re

# Configuration
HUGGING_FACE_API_KEY = "here hugging face"  # Replace with your actual API key
# Choose one of these IBM Granite models:
# Latest and recommended models:
MODEL_NAME="ibm-granite/granite-3.3-2b-instruct"  
#MODEL_NAME ="ibm-granite/granite-3.3-8b-instruct"
#MODEL_NAME = "ibm-granite/granite-3.2-8b-instruct"     #Latest 8B instruct model (Feb 2025) - RECOMMENDED
# MODEL_NAME = "ibm-granite/granite-3.2-2b-instruct"   # Latest 2B instruct model (Feb 2025) - Faster
# MODEL_NAME = "ibm-granite/granite-3.1-8b-instruct"   # Previous flagship 8B model
# MODEL_NAME = "ibm-granite/granite-3.1-2b-instruct"   # Previous 2B model
# MODEL_NAME = "ibm-granite/granite-3b-code-instruct"  # Code-focused 3B model
# MODEL_NAME = "ibm-granite/granite-vision-3.2-2b"     # Vision model for multimodal tasks
API_URL = f"https://api-inference.huggingface.co/models/ibm-granite/granite-3.3-2b-instruct"
headers = {
    "Authorization": f"Bearer {HUGGING_FACE_API_KEY}",
    "Content-Type": "application/json"
}
payload = {
    "inputs": "Hello, how are you today?",
    "parameters": {
        "max_new_tokens": 100
    }
}

response = requests.post(API_URL ,headers=headers, json=payload)

# Check the response
if response.status_code == 200:
    output = response.json()
    print("Model output:", output)
else:
    print(f"Error {response.status_code}: {response.text}")

class PersonalFinanceChatbot:
    def __init__(self):
        self.user_profile = {}
        self.chat_history = []
        self.languages = {
            "English": "en",
            "Kannada": "kn", 
            "Hindi": "hi"
        }
        self.current_language = "English"
        
        # Pre-loaded investment options
        self.investment_options = [
            "Stocks", "Mutual Funds", "Fixed Deposits", "Gold", 
            "Real Estate", "Bonds", "PPF", "ELSS", "SIP"
        ]
        
    def translate_text(self, text: str, target_lang: str) -> str:
        """Basic translation mapping for key phrases"""
        translations = {
            "kn": {
                "Hello": "ನಮಸ್ಕಾರ",
                "Budget": "ಬಜೆಟ್",
                "Investment": "ಹೂಡಿಕೆ",
                "Savings": "ಉಳಿತಾಯ",
                "Expense": "ಖರ್ಚು",
                "Income": "ಆದಾಯ"
            },
            "hi": {
                "Hello": "नमस्ते",
                "Budget": "बजट",
                "Investment": "निवेश",
                "Savings": "बचत",
                "Expense": "खर्च",
                "Income": "आय"
            }
        }
        
        if target_lang in translations:
            for eng, translated in translations[target_lang].items():
                text = text.replace(eng, translated)
        return text
    
    def call_granite_api(self, prompt: str) -> str:
        """Call IBM Granite model through Hugging Face API"""
        headers = {
            "Authorization": f"Bearer {HUGGING_FACE_API_KEY}",
            "Content-Type": "application/json"
        }
        
        # Enhanced prompt for financial context
        system_prompt = f"""You are a friendly and knowledgeable personal finance advisor. 
        User Profile: {self.user_profile}
        Language: {self.current_language}
        
        Provide helpful, personalized financial advice in a conversational tone. 
        Be encouraging and use examples relevant to the user's profile.
        Keep responses concise but informative.
        
        User Question: {prompt}"""
        
        payload = {
            "inputs": system_prompt,
            "parameters": {
                "max_new_tokens": 300,
                "temperature": 0.7,
                "return_full_text": False
            }
        }
        
        try:
            response = requests.post(API_URL, headers=headers, json=payload)
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    generated_text = result[0].get("generated_text", "")
                    return self.translate_text(generated_text, self.languages.get(self.current_language, "en"))
                else:
                    return "I'm having trouble processing your request. Please try again."
            else:
                return f"API Error: {response.status_code}. Please check your API key and try again."
        except Exception as e:
            return f"Error connecting to AI service: {str(e)}"
    
    def update_profile(self, income: str, expenditure: str, user_type: str, 
                      profession: str, fixed_costs: str, variable_expenses: str,
                      debts: str, short_term_goals: str, medium_term_goals: str,
                      long_term_goals: str, investment_prefs: List[str]) -> str:
        """Update user profile with provided information"""
        self.user_profile = {
            "income": income,
            "expenditure": expenditure,
            "user_type": user_type,
            "profession": profession if user_type == "Professional" else "",
            "fixed_costs": fixed_costs,
            "variable_expenses": variable_expenses,
            "debts": debts,
            "short_term_goals": short_term_goals,
            "medium_term_goals": medium_term_goals,
            "long_term_goals": long_term_goals,
            "investment_preferences": investment_prefs,
            "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        return "✅ Profile updated successfully! You can now ask personalized financial questions."
    
    def generate_budget_summary(self) -> str:
        """Generate AI-powered budget summary"""
        if not self.user_profile:
            return "Please update your profile first to get personalized insights."
        
        prompt = f"""Based on the user profile, provide a brief budget summary and 3 key spending insights:
        Income: {self.user_profile.get('income', 'Not specified')}
        Fixed Costs: {self.user_profile.get('fixed_costs', 'Not specified')}
        Variable Expenses: {self.user_profile.get('variable_expenses', 'Not specified')}
        Goals: {self.user_profile.get('short_term_goals', 'Not specified')}"""
        
        return self.call_granite_api(prompt)
    
    def chat_response(self, message: str, history: List[Tuple[str, str]]) -> Tuple[str, List[Tuple[str, str]]]:
        """Process chat message and return response"""
        if not message.strip():
            return "", history
        
        # Get AI response
        response = self.call_granite_api(message)
        
        # Update chat history
        history.append((message, response))
        self.chat_history = history
        
        return "", history

# Initialize chatbot
chatbot = PersonalFinanceChatbot()

# Custom CSS for blue theme and modern styling
custom_css = """
#main-container {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    min-height: 100vh;
}

.gradio-container {
    max-width: 1200px !important;
    margin: 0 auto !important;
    background: rgba(255, 255, 255, 0.95) !important;
    border-radius: 20px !important;
    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1) !important;
    backdrop-filter: blur(10px) !important;
}

#title {
    background: linear-gradient(90deg, #2196F3, #1976D2) !important;
    color: white !important;
    text-align: center !important;
    padding: 20px !important;
    border-radius: 15px 15px 0 0 !important;
    margin: -20px -20px 20px -20px !important;
    font-size: 28px !important;
    font-weight: bold !important;
}

#description {
    color: #1565C0 !important;
    text-align: center !important;
    font-size: 16px !important;
    margin-bottom: 20px !important;
    padding: 10px !important;
    background: rgba(33, 150, 243, 0.1) !important;
    border-radius: 10px !important;
}

.input-group {
    background: rgba(33, 150, 243, 0.05) !important;
    padding: 15px !important;
    border-radius: 10px !important;
    margin: 10px 0 !important;
    border: 1px solid rgba(33, 150, 243, 0.2) !important;
}

.chat-container {
    border: 2px solid #2196F3 !important;
    border-radius: 15px !important;
    background: white !important;
}

.sidebar {
    background: rgba(33, 150, 243, 0.1) !important;
    border-radius: 15px !important;
    padding: 15px !important;
    border: 1px solid rgba(33, 150, 243, 0.3) !important;
}

#budget-summary {
    background: linear-gradient(135deg, #E3F2FD, #BBDEFB) !important;
    border-radius: 10px !important;
    padding: 15px !important;
    border: none !important;
}

.gradio-button {
    background: linear-gradient(90deg, #2196F3, #1976D2) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 12px 24px !important;
    font-weight: bold !important;
    transition: all 0.3s ease !important;
}

.gradio-button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 5px 15px rgba(33, 150, 243, 0.3) !important;
}
"""

# Create Gradio interface
def create_interface():
    with gr.Blocks(css=custom_css, title="Personal Finance Chatbot", theme=gr.themes.Soft()) as interface:
        
        # Title and description
        gr.HTML("<div id='title'>💰 Personal Finance Chatbot</div>")
        gr.HTML("<div id='description'>Your AI-powered financial advisor powered by IBM Granite. Get personalized advice on savings, investments, budgeting, and financial planning.</div>")
        
        with gr.Row():
            # Main chat area
            with gr.Column(scale=2):
                # Language selector
                language_selector = gr.Dropdown(
                    choices=list(chatbot.languages.keys()),
                    value="English",
                    label="🌐 Select Language",
                    elem_classes=["input-group"]
                )
                
                # Chat interface
                chat_interface = gr.Chatbot(
                    label="💬 Chat with your Financial Advisor",
                    height=400,
                    elem_classes=["chat-container"]
                )
                
                msg_input = gr.Textbox(
                    label="Ask your financial question...",
                    placeholder="e.g., How should I allocate my salary for savings and investments?",
                    lines=2
                )
                
                with gr.Row():
                    send_btn = gr.Button("💬 Send", variant="primary")
                    clear_btn = gr.Button("🗑️ Clear Chat", variant="secondary")
            
            # Sidebar for profile and insights
            with gr.Column(scale=1, elem_classes=["sidebar"]):
                gr.HTML("<h3 style='color: #1565C0; text-align: center;'>📊 Profile & Insights</h3>")
                
                # User Profile Section
                with gr.Accordion("👤 User Profile", open=False):
                    income_input = gr.Textbox(label="💰 Monthly Income", placeholder="e.g., ₹50,000")
                    expenditure_input = gr.Textbox(label="💸 Monthly Expenditure", placeholder="e.g., ₹35,000")
                    
                    user_type = gr.Radio(
                        choices=["Student", "Professional"],
                        label="👔 User Type",
                        value="Professional"
                    )
                    
                    profession_input = gr.Textbox(
                        label="💼 Profession",
                        placeholder="e.g., Software Engineer",
                        visible=True
                    )
                
                # Expenses & Liabilities
                with gr.Accordion("💳 Expenses & Liabilities", open=False):
                    fixed_costs = gr.Textbox(
                        label="🏠 Fixed Costs",
                        placeholder="Rent: ₹15,000, Utilities: ₹3,000",
                        lines=2
                    )
                    variable_expenses = gr.Textbox(
                        label="🛒 Variable Expenses", 
                        placeholder="Groceries: ₹8,000, Entertainment: ₹5,000",
                        lines=2
                    )
                    debts_input = gr.Textbox(
                        label="💸 Debts & Interest Rates",
                        placeholder="Car loan: ₹20,000 at 8.5%",
                        lines=2
                    )
                
                # Financial Goals
                with gr.Accordion("🎯 Financial Goals", open=False):
                    short_term_goals = gr.Textbox(
                        label="🎯 Short-term Goals",
                        placeholder="Vacation fund: ₹1,00,000",
                        lines=2
                    )
                    medium_term_goals = gr.Textbox(
                        label="🚗 Medium-term Goals", 
                        placeholder="Car purchase: ₹8,00,000",
                        lines=2
                    )
                    long_term_goals = gr.Textbox(
                        label="🏡 Long-term Goals",
                        placeholder="Home down payment: ₹25,00,000",
                        lines=2
                    )
                
                # Investment Preferences
                with gr.Accordion("📈 Investment Preferences", open=False):
                    investment_prefs = gr.CheckboxGroup(
                        choices=chatbot.investment_options,
                        label="Investment Options",
                        value=["Mutual Funds", "SIP"]
                    )
                
                update_profile_btn = gr.Button("✅ Update Profile", variant="primary")
                
                # Budget Summary
                budget_summary = gr.Textbox(
                    label="📊 AI Budget Insights",
                    lines=8,
                    interactive=False,
                    elem_id="budget-summary"
                )
                
                generate_summary_btn = gr.Button("🔄 Generate Insights", variant="secondary")
        
        # Event handlers
        def update_language(lang):
            chatbot.current_language = lang
            return f"Language changed to {lang}"
        
        def toggle_profession_visibility(user_type_val):
            return gr.update(visible=(user_type_val == "Professional"))
        
        def update_user_profile(income, expenditure, user_type_val, profession, 
                               fixed, variable, debts, short_goals, medium_goals, 
                               long_goals, inv_prefs):
            return chatbot.update_profile(
                income, expenditure, user_type_val, profession, fixed, variable,
                debts, short_goals, medium_goals, long_goals, inv_prefs
            )
        
        def generate_insights():
            return chatbot.generate_budget_summary()
        
        # Wire up events
        language_selector.change(update_language, language_selector, None)
        user_type.change(toggle_profession_visibility, user_type, profession_input)
        
        send_btn.click(
            chatbot.chat_response,
            [msg_input, chat_interface],
            [msg_input, chat_interface]
        )
        
        msg_input.submit(
            chatbot.chat_response,
            [msg_input, chat_interface], 
            [msg_input, chat_interface]
        )
        
        clear_btn.click(lambda: ([], ""), None, [chat_interface, msg_input])
        
        update_profile_btn.click(
            update_user_profile,
            [income_input, expenditure_input, user_type, profession_input,
             fixed_costs, variable_expenses, debts_input, short_term_goals,
             medium_term_goals, long_term_goals, investment_prefs],
            budget_summary
        )
        
        generate_summary_btn.click(generate_insights, None, budget_summary)
    
    return interface

# Launch the application
if __name__ == "__main__":
    app = create_interface()
    app.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=True,
        debug=True,
        show_error=True
    )