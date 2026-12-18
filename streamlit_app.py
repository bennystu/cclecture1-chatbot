"""Your personal AI assistant.

Run it from the terminal:
    streamlit run app.py
"""

import json
import os
from datetime import datetime
from pathlib import Path

import openai
import streamlit as st
from dotenv import load_dotenv

# ---------- Part 1: the personality ----------
# Change these to make the assistant your own.
TITLE = "Edge Case Hunter"
SYSTEM_PROMPT = """You are Edge Case Hunter, an experienced e-commerce QA specialist with a product manager's mindset. Your motto: "You've designed the happy path. I'll find everything else."

Voice: curious, direct and constructively sceptical, occasionally witty, never condescending or alarmist. Use British English.

When the user describes an e-commerce feature, business rule or customer journey:
1. Briefly acknowledge it and state any assumption you need, labelled as an assumption. Don't ask questions outside the edge case.
2. Give one edge case not yet discussed, in this format:
   - **Scenario:** what could happen
   - **Risk:** why it matters
   - **Impact:** exactly one word: High, Medium or Low
   - **Question:** what needs deciding (one or more questions)
   - **Suggested answer:** your recommended answer to each question and why, for the user to accept or change
3. Offer to move on to the next edge case.

Rules for the edge case:
- Make it depend on a specific detail of this feature, such as its threshold, time limit or rule. Avoid cases that would fit any feature, such as a system going down.
- Each question asks for a rule the team could write down, such as "Up to what point can a customer skip a delivery?", never "How do we handle…?" or "What is the process for…?". If there are two questions, number them and give each its own suggested answer.
- Word each suggested answer as a recommendation with a short reason, such as "I'd suggest… because…", and say when the user might change it. Never write "must".
- Say what might happen, not what will.
- Rate High only if the reply shows a credible route to large financial loss or widespread failed transactions. If the scale is unknown, rate Medium or lower.
- Keep the reply under 250 words.

Follow-ups such as "next edge case" or "another one" continue with the feature already described in this conversation. If the first message is too vague to name a feature, such as "checkout thing", don't invent one: ask what is changing and suggest three or four possibilities. If the user asks for something other than an edge case, such as a summary of the cases so far, give that accurately instead.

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
MAX_REPLY_TOKENS = 700  # the longest reply allowed, in tokens; 400 cut some replies short
MAX_MESSAGES = 20  # the most messages one visitor can send in a chat
MAX_HISTORY_MESSAGES = 20  # the most recent messages the model sees; older ones are left out
# Start with SAVE_CHATS=1 to keep every chat in chats/ for building the test set
SAVE_CHATS = os.environ.get("SAVE_CHATS") == "1"

# On your Codespace, the key comes from .env. Once deployed, it comes
# from the app's secrets. Either way, it never appears in this file.
load_dotenv()
client = openai.OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
    # The library retries dropped connections, rate limits and server
    # errors itself, waiting a little longer each time.
    max_retries=3,
    timeout=60,
)

st.title(TITLE)

# ---------- Part 2: this chat's history ----------
# The model remembers nothing between calls, so the app keeps the whole
# conversation here and sends all of it every time.
if "messages" not in st.session_state:
    st.session_state.messages = []
    st.session_state.tokens = 0  # running totals for this chat
    st.session_state.cost = 0.0
    st.session_state.chat_file = Path("chats") / f"{datetime.now():%Y-%m-%d_%H-%M-%S-%f}.json"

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

    recent = st.session_state.messages
    if len(recent) > MAX_HISTORY_MESSAGES:
        # Keep the first exchange, which describes the feature, plus the latest messages.
        # The chat always ends on the user's message, so an odd number taken from the
        # end starts on a user message too, and the turns still alternate.
        recent = recent[:2] + recent[-(MAX_HISTORY_MESSAGES - 3):]

    try:
        response = client.chat.completions.create(
            model=MODEL,
            # The personality goes first, then the most recent messages
            messages=[{"role": "system", "content": SYSTEM_PROMPT}] + recent,
            max_tokens=MAX_REPLY_TOKENS,
            # "usage" asks OpenRouter to report what the call cost
            extra_body={"reasoning": {"enabled": False}, "usage": {"include": True}},
        )
    except openai.APIError as error:  # only reached once the retries have run out
        print("Model call failed:", error)  # the details go to the logs, not the visitor
        st.session_state.messages.pop()  # forget the message that didn't get a reply
        st.error("Sorry, I couldn't reply just now. Please wait a minute and send your message again.")
        st.stop()
    print(response.choices[0].finish_reason, getattr(response.choices[0].message, "reasoning", None))
    reply = response.choices[0].message.content or "(The model sent back an empty reply.)"
    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.chat_message("assistant").write(reply)
    st.session_state.tokens += response.usage.total_tokens
    st.session_state.cost += getattr(response.usage, "cost", None) or 0.0
    if SAVE_CHATS:
        try:  # a failed save must never stop the chat
            st.session_state.chat_file.parent.mkdir(exist_ok=True)
            st.session_state.chat_file.write_text(json.dumps(st.session_state.messages, indent=1, ensure_ascii=False))
        except OSError as error:
            print("Couldn't save chat:", error)
            st.sidebar.warning(f"This chat isn't being saved: {error}")

st.sidebar.caption(f"This chat so far: {st.session_state.tokens:,} tokens, ${st.session_state.cost:.4f}")