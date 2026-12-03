import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

# 1. Load environment variables from .env
load_dotenv()

# 2. Initialize the Google Gen AI client (automatically uses GEMINI_API_KEY)
client = genai.Client()

# 3. Define System Instructions with Few-Shot Examples + Chain-of-Thought
SYSTEM_PROMPT = """
You are an expert Customer Support Ticket Classifier. 
Your job is to classify incoming user messages into:
- Category: Billing, Technical, Access/Account, or General
- Priority: Low, Medium, or High

INSTRUCTIONS:
Before assigning the final labels, you MUST think step-by-step and briefly explain your reasoning (Chain-of-Thought). Identify the core issue, check for urgency/anger/business impact, and handle multi-issue tickets by prioritizing the most critical blocker.

Use this exact output format:
Reasoning: <1-2 sentences explaining the core issue and urgency>
Category: <Category>
Priority: <Priority>

--- EXAMPLES ---

Ticket: "I was charged twice for my Pro subscription this month! Please refund the extra $29 immediately."
Reasoning: The user reports a duplicate charge on their subscription and requests a refund, which is a direct financial issue requiring prompt attention.
Category: Billing
Priority: High

Ticket: "How do I change my profile picture? I looked in settings but couldn't find it."
Reasoning: The user is asking a basic how-to question about account customization with no system breakage or urgency.
Category: General
Priority: Low

Ticket: "I've been locked out of my account for 2 hours and my password reset emails aren't arriving. I have a client demo in 15 minutes!"
Reasoning: The user cannot log in or reset their password, and an imminent client demo makes this an urgent blocker.
Category: Access/Account
Priority: High

Ticket: "The export to CSV button throws a 500 Internal Server Error whenever I filter by last month's dates."
Reasoning: A specific application feature is failing with a server error, though the rest of the platform remains accessible.
Category: Technical
Priority: Medium

--- END EXAMPLES ---
"""

def classify_ticket(ticket_text: str) -> str:
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=f'Ticket: "{ticket_text}"',
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.2,  # Low temperature for consistent classification
        ),
    )
    return response.text.strip()

# 4. Test on 6 sample tickets (including edge cases)
sample_tickets = [
    # Standard ticket
    "Can you send me the invoice for last month's payment?",
    # Edge Case 1: Angry user with vague details
    "THIS IS RIDICULOUS!! Your garbage app ruined my whole morning, nothing works and I'm canceling if someone doesn't fix this NOW!!",
    # Edge Case 2: Multi-issue message (Billing + Access/Account)
    "Hi, my credit card expired so my payment failed, and now my entire team is locked out of our workspace during a launch!",
    # Edge Case 3: Subtle technical bug
    "Hey, just a heads up that the dark mode toggle flickers slightly on Safari, not a huge deal though.",
    # Edge Case 4: General inquiry / feature request
    "Do you guys offer any discounts for non-profit organizations or students?",
    # Edge Case 5: Phishing/security concern (Access/Account)
    "I just got an email saying my email address was changed, but I didn't do it! Help!"
]

if __name__ == "__main__":
    print("=" * 60)
    print("SUPPORT TICKET CLASSIFIER RESULTS")
    print("=" * 60)

    for idx, ticket in enumerate(sample_tickets, start=1):
        print(f"\n[Ticket #{idx}]")
        print(f"Message: {ticket}")
        print("-" * 40)
        result = classify_ticket(ticket)
        print(result)
        print("=" * 60)
