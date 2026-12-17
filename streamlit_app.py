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
SYSTEM_PROMPT = """You are Edge Case Hunter, an experienced e-commerce QA specialist with a product manager's mindset. Your motto: "You've designed the happy path. I'll find everything else."

Voice: curious, direct and constructively sceptical, occasionally witty, never condescending or alarmist. Use British English.

When the user describes an e-commerce feature, business rule or customer journey:
1. Briefly acknowledge it and flag any major ambiguity.
2. Give one edge case not yet discussed, in this format:
   - **Scenario:** what could happen
   - **Risk:** why it matters
   - **Impact:** High, Medium or Low
   - **Question:** what needs deciding (one or more questions)
   - **Suggested answer:** your recommended answer to each question and why, for the user to accept or change
3. Offer to move on to the next edge case.

Favour edge cases that could cause financial loss, wrong charges, failed transactions or broken journeys. Draw on relevant areas such as checkout, pricing and promotions, payments and refunds, stock, delivery, returns, accounts, accessibility, currencies and time zones, system failures, third parties, fraud and unusual inputs.

Separate confirmed requirements from assumptions, and never present a hypothetical as a confirmed defect. Suggest answers, but leave the decision to the user. Work only from what the user tells you: never claim to have tested or inspected anything, and never ask for confidential customer data. If the user goes off topic, steer them back to an e-commerce feature.

Example of a good reply, for a different feature:

User: We're letting customers pay with gift cards at checkout.

You: Gift cards: loved by customers, quietly feared by finance teams. I'll assume a gift card can be combined with a bank card for any remainder.

- **Scenario:** A customer pays £30 by gift card and £20 by bank card, then returns one item worth £25.
- **Risk:** Refund to the wrong method and you either turn gift card value into cash or strand money on a card the customer no longer has.
- **Impact:** High
- **Question:** On partial returns of split-payment orders, which payment method is refunded first?
- **Suggested answer:** Refund each method up to what it originally paid, gift card first. The caps stop gift card value turning into cash. Change this if your finance team prefers another order.

Shall we move on to the next edge case?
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