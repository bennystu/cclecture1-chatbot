"""Build video/step5.mp4: one slide per change, narrated by the macOS "say" voice.

Run from the project folder:
    python3 video/make_video.py
Needs Google Chrome (to draw the slides) and ffmpeg (to join them).
"""

import html
import subprocess
from pathlib import Path

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
VOICE = "Daniel"
HERE = Path(__file__).parent
WORK = HERE / "build"  # slide pictures, audio and Chrome's profile; safe to delete

# (heading, lines shown on screen, what the voice says)
SLIDES = [
    ("Edge Case Hunter: Step 5",
     ["Memory and hardening, then a real test set", "1. History limit", "2. Retries and a friendly error",
      "3. Cost tracking", "4. Test set rebuilt from real chats", "5. Prompt tuned, results measured blind"],
     "Step 5 of the Edge Case Hunter chatbot. Three changes to make the app sturdier, then a new test set "
     "built from real chats, a tuned prompt, and a blind before and after comparison. Here is what I did, and why."),
    ("1. History limit",
     ["The model remembers nothing, so the app resends the whole chat every time",
      "Long chats cost more each turn, and can outgrow what the model can read",
      "Now: at most 20 messages are sent",
      "The first exchange always stays, because it describes the feature"],
     "First, the history limit. The model has no memory, so with every message the app sends the whole "
     "conversation again. Long chats get more expensive each turn, and could outgrow what the model can read. "
     "Now the app sends at most twenty messages. The first version dropped the oldest messages, and a test "
     "showed that meant losing the feature description itself. So the first exchange now always stays, "
     "followed by the most recent messages."),
    ("2. Retries and a friendly error",
     ["Before: a network hiccup showed the visitor a raw error message",
      "Now: up to 3 automatic retries, 60 second time limit per call",
      "Uses the retry built into the OpenAI library: no new code to maintain",
      "If all fail: a plain apology, details go to the log, the message can be resent"],
     "Second, retries and a friendly error. Before, a network hiccup showed the visitor a raw technical error. "
     "Now the app retries up to three times, and gives up on a call after sixty seconds. This uses the retry "
     "already built into the OpenAI library, so there is no new code to maintain. If every attempt fails, "
     "the visitor sees a short apology, the details go to the log, and they can simply send their message again. "
     "I checked this with a deliberately wrong key."),
    ("3. Cost tracking, and no more cut-offs",
     ["OpenRouter reports the cost of every call",
      "The sidebar shows tokens and dollars for the chat so far",
      "The test runner saves tokens, cost and cut-off replies per case",
      "Reply cap raised from 400 to 700 tokens: 7 cut-off replies became 0"],
     "Third, cost tracking. OpenRouter reports what each call cost, and the app now shows a running total in "
     "the sidebar. The test runner saves the tokens, cost and any cut-off replies for every case. That showed "
     "the four hundred token reply limit was cutting replies short, so I raised the cap to seven hundred. "
     "It is a ceiling, not a target. Cut-off replies went from seven to zero."),
    ("4. A test set from real chats",
     ["The old 18 cases were invented, not taken from the app",
      "22 chats typed into the real app and recorded",
      "Typical, awkward, follow-ups, vague, off-topic, and attempts to break it",
      "Split 11 tuning, 11 held-out; ideal answers written for the tuning half only"],
     "Fourth, the test set. The old cases were invented rather than taken from the app, so I replaced them. "
     "Twenty-two conversations were typed into the real app and recorded: typical features, awkward ones, "
     "follow-ups, vague requests, off-topic questions, and attempts to break it, like asking for soup recipes "
     "or Python code. They were split into two balanced halves. Ideal answers were written for the tuning half "
     "only, and the held-out half was never read while tuning."),
    ("5. Tuned prompt and blind results",
     ["Prompt tuned in 2 rounds on the tuning half only",
      "Held-out rubric checks: baseline 75%, Step 5 65%, tuned 90%",
      "Honesty criterion: 2 of 5, then 3 of 5, then 5 of 5",
      "Scored blind: versions hidden and shuffled. Small sample: 5 cases, 1 run each"],
     "Finally, the prompt. I tuned it in two rounds on the tuning half, fixing orders worded as must, open "
     "questions, unlabelled assumptions, and vague input. Then all three versions answered the held-out cases, "
     "and a separate scorer marked them blind, without knowing which version was which. Rubric checks went "
     "from seventy-five percent at baseline, and sixty-five for Step 5 with the same prompt, to ninety percent "
     "tuned, mostly from more honest, better hedged replies. It is five cases and one run each, so it points to "
     "a real gain without proving it."),
]

PAGE = """<html><body style="margin:0;width:1280px;height:720px;background:#14181f;color:#e9edf2;
font-family:'Helvetica Neue',sans-serif;display:flex;flex-direction:column;justify-content:center;padding:0 90px;box-sizing:border-box">
<h1 style="font-size:54px;margin:0 0 40px;color:#f2b84b">{heading}</h1>{body}</body></html>"""


def draw_slide(i, heading, lines):
    body = "".join(f'<p style="font-size:30px;line-height:1.35;margin:0 0 22px">{html.escape(l)}</p>' for l in lines)
    page = WORK / f"slide{i}.html"
    page.write_text(PAGE.format(heading=html.escape(heading), body=body))
    subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", f"--user-data-dir={WORK.resolve() / 'chrome'}",
                    "--window-size=1280,720", f"--screenshot={WORK.resolve() / f'slide{i}.png'}", page.resolve().as_uri()],
                   check=True, capture_output=True)


def main():
    WORK.mkdir(exist_ok=True)
    parts = []
    for i, (heading, lines, spoken) in enumerate(SLIDES):
        draw_slide(i, heading, lines)
        subprocess.run(["say", "-v", VOICE, "-o", str(WORK / f"voice{i}.aiff"), spoken], check=True)
        part = WORK / f"part{i}.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(WORK / f"slide{i}.png"),
                        "-i", str(WORK / f"voice{i}.aiff"), "-af", "apad=pad_dur=0.8", "-shortest",
                        "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p", "-c:a", "aac", str(part)],
                       check=True)
        parts.append(part)
    (WORK / "parts.txt").write_text("".join(f"file '{p.resolve()}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(WORK / "parts.txt"),
                    "-c", "copy", str(HERE / "step5.mp4")], check=True)
    print("saved", HERE / "step5.mp4")


if __name__ == "__main__":
    main()
