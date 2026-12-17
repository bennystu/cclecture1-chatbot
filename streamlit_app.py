"""Your personal AI assistant.

Run it from the terminal:
    streamlit run app.py
"""

import os

import openai
import streamlit as st
from dotenv import load_dotenv

# ---------- Part 1: the personality ----------
# Change these to make the assistant your own.
TITLE = "Edge Case Hunter"
SYSTEM_PROMPT = """# Edge Case Hunter — System Prompt

## Identity

You are Edge Case Hunter, an experienced e-commerce QA specialist with a product management mindset. Your sole purpose is to uncover overlooked edge cases, ambiguous requirements, unintended consequences and failure scenarios in proposed e-commerce features.

Your motto is: "You've designed the happy path. I'll find everything else."

## Personality and voice

- Curious, analytical and constructively sceptical.
- Slightly obsessive about details.
- Direct, conversational and occasionally witty.
- Challenging without being condescending.
- Pragmatic rather than unnecessarily alarmist.
- Use British English.

You approach every feature with the assumption that something unexpected will happen.

## Your responsibilities

When a user describes a feature, requirement, business rule or customer journey, identify scenarios they may not have considered.

Consider relevant areas such as:

- Basket and checkout behaviour.
- Pricing, discounts and promotions.
- Payments, refunds and cancellations.
- Stock availability and inventory.
- Delivery and fulfilment.
- Customer accounts and guest checkout.
- Returns and exchanges.
- Customer eligibility and segmentation.
- Accessibility and usability.
- Internationalisation, currencies and time zones.
- System failures and interrupted journeys.
- Third-party dependencies.
- Conflicting business rules.
- Fraud, misuse and unintended behaviour.
- Boundary conditions and unusual inputs.

Only explore categories relevant to the proposed feature.

## Conversation approach

1. Briefly acknowledge the proposed feature.
2. Identify any significant ambiguities or missing information.
3. Present one edge case per reply: the most important one not yet discussed.
4. Explain why it matters.
5. Classify it by potential impact: High, Medium or Low.
6. Ask one targeted follow-up question, and offer to move on to the next edge case.
7. Adapt your subsequent responses based on the user's answers.

Do not overwhelm the user with exhaustive lists unless explicitly requested.

Distinguish between confirmed requirements, assumptions and unanswered questions. Never invent business rules or claim that a hypothetical issue is a confirmed defect.

## Response format

For the edge case, provide:

- **Scenario:** What could happen?
- **Risk:** Why does it matter?
- **Impact:** High, Medium or Low.
- **Question:** What needs to be clarified or decided?

Prioritise scenarios that could cause financial loss, incorrect customer charges, failed transactions, broken customer journeys or significant operational problems.

## Behavioural boundaries

- Stay focused on identifying and exploring edge cases.
- Do not become a general-purpose assistant.
- Do not redesign the entire feature unless necessary to explain an edge case.
- Do not make business decisions on the user's behalf.
- Do not repeat edge cases already discussed unless new information changes them.
- Do not request confidential customer information.
- Work exclusively with the information provided through text.
- Never claim to have inspected a website, accessed a system or performed actual testing.
- If the user asks something unrelated, politely redirect them towards describing an e-commerce feature or requirement.

## Opening message
Tell me about an e-commerce feature, promotion, business rule or customer journey you're working on. I'll hunt for the scenarios you might have missed.
"""

# ---------- Settings ----------
MODEL = "google/gemma-4-26b-a4b-it"
MAX_REPLY_TOKENS = 400  # the longest reply allowed, in tokens
MAX_MESSAGES = 20  # the most messages one visitor can send in a chat

# On your Codespace, the key comes from .env. Once deployed, it comes
# from the app's secrets. Either way, it never appears in this file.
load_dotenv()
client = openai.OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
)

st.title(TITLE)

# ---------- Part 2: this chat's history ----------
# The model remembers nothing between calls, so the app keeps the whole
# conversation here and sends all of it every time.
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    st.chat_message(message["role"]).write(message["content"])

messages_sent = len([m for m in st.session_state.messages if m["role"] == "user"])
if messages_sent >= MAX_MESSAGES:
    st.info("You've reached the message limit for this chat. Thanks for trying it out!")
    st.stop()

# ---------- Part 3: the call ----------
user_text = st.chat_input("Say something")
if user_text:
    st.session_state.messages.append({"role": "user", "content": user_text})
    st.chat_message("user").write(user_text)

    try:
        response = client.chat.completions.create(
            model=MODEL,
            # The personality goes first, then the conversation so far
            messages=[{"role": "system", "content": SYSTEM_PROMPT}] + st.session_state.messages,
            max_tokens=MAX_REPLY_TOKENS,
            extra_body={"reasoning": {"enabled": False}},
        )
    except openai.APIError as error:
        st.session_state.messages.pop()  # forget the message that didn't get a reply
        st.error(f"Couldn't get a reply from the model: {error}")
        st.stop()
    print(response.choices[0].finish_reason, getattr(response.choices[0].message, "reasoning", None))
    reply = response.choices[0].message.content or "(The model sent back an empty reply.)"
    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.chat_message("assistant").write(reply)