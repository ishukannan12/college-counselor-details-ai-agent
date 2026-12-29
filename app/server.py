import os
import traceback
import gradio as gr
from app.counselor import answer_student

CUSTOM_CSS = """
.gradio-container {
    max-width: 960px !important;
    margin: 0 auto !important;
    padding: 12px !important;
    background: linear-gradient(135deg, #f0f9ff 0%, #fdf2f8 50%, #fefce8 100%) !important;
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif !important;
}
.hero-banner {
    background: linear-gradient(90deg, #4f46e5 0%, #7c3aed 50%, #db2777 100%);
    color: #ffffff;
    padding: 20px 24px;
    border-radius: 18px;
    text-align: center;
    box-shadow: 0 8px 24px rgba(79, 70, 229, 0.25);
    margin-bottom: 14px;
}
.hero-banner h1 {
    margin: 0 0 6px 0;
    font-size: clamp(1.3rem, 3vw, 2rem);
    font-weight: 800;
    color: #ffffff !important;
}
.hero-banner p {
    margin: 0;
    font-size: clamp(0.85rem, 2vw, 1rem);
    opacity: 0.95;
    color: #f8fafc !important;
}
.chip-row {
    gap: 8px !important;
    flex-wrap: wrap !important;
    margin-bottom: 10px !important;
}
.chip-btn {
    border-radius: 999px !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
    border: none !important;
    color: #1e293b !important;
    background: #ffffff !important;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.08) !important;
    transition: transform 0.15s ease, box-shadow 0.15s ease !important;
}
.chip-btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(99, 102, 241, 0.25) !important;
}
.chatbot-box {
    border-radius: 16px !important;
    border: 2px solid #e0e7ff !important;
    background: #ffffff !important;
    box-shadow: 0 6px 20px rgba(15, 23, 42, 0.06) !important;
}
.send-btn {
    background: linear-gradient(90deg, #4f46e5 0%, #db2777 100%) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
}
.clear-btn {
    border-radius: 12px !important;
    background: #f1f5f9 !important;
    color: #334155 !important;
    font-weight: 600 !important;
}
@media (max-width: 640px) {
    .gradio-container {
        padding: 8px !important;
    }
    .hero-banner {
        padding: 14px 16px;
        border-radius: 14px;
    }
}
"""

def respond(message, history):
    text = (message or "").strip()
    if not text:
        return "", history
    history = history or []
    history.append({"role": "user", "content": text})
    try:
        reply = answer_student(text)
    except Exception as exc:
        traceback.print_exc()
        reply = f"Error: {exc}"
    history.append({"role": "assistant", "content": reply})
    return "", history

def use_chip(chip_text, history):
    return respond(chip_text, history)

INITIAL_HISTORY = [
    {
        "role": "assistant",
        "content": (
            "?? **Vanakkam!** I'm your **Tamil Nadu After-12th Course & College Guide**.\n\n"
            "Tap a quick button below or ask me anything about **MPC / Engineering**, "
            "**Biology / Medical**, **Commerce**, **Arts & Science**, fees, or entrance exams!"
        ),
    }
]

with gr.Blocks(title="Tamil Nadu After-12th Course & College Guide") as demo:
    gr.HTML(
        """
        <div class="hero-banner">
            <h1>?? Tamil Nadu After-12th Course & College Guide</h1>
            <p>Smart, colorful guidance for Engineering, Medical, Arts &amp; Science courses across Tamil Nadu</p>
        </div>
        """
    )

    chatbot = gr.Chatbot(
        value=INITIAL_HISTORY,
        height=460,
        elem_classes=["chatbot-box"],
        show_label=False,
    )

    with gr.Row(elem_classes=["chip-row"]):
        btn_bio = gr.Button("?? Biology Courses", elem_classes=["chip-btn"])
        btn_mpc = gr.Button("?? MPC / Engineering", elem_classes=["chip-btn"])
        btn_com = gr.Button("?? Commerce Colleges", elem_classes=["chip-btn"])
        btn_arts = gr.Button("?? Arts & Science", elem_classes=["chip-btn"])

    with gr.Row():
        msg = gr.Textbox(
            placeholder="Ask anything... e.g., I finished 12th MPC, colleges in Coimbatore under 2 lakh",
            show_label=False,
            scale=5,
            container=False,
        )
        send_btn = gr.Button("Send ??", elem_classes=["send-btn"], scale=1)
        clear_btn = gr.Button("Clear", elem_classes=["clear-btn"], scale=1)

    msg.submit(respond, [msg, chatbot], [msg, chatbot])
    send_btn.click(respond, [msg, chatbot], [msg, chatbot])
    clear_btn.click(lambda: ("", INITIAL_HISTORY), None, [msg, chatbot])

    btn_bio.click(lambda h: use_chip("Suggest biology related courses and colleges in Tamil Nadu", h), chatbot, [msg, chatbot])
    btn_mpc.click(lambda h: use_chip("I finished 12th MPC, suggest engineering colleges in Coimbatore under 2 lakh", h), chatbot, [msg, chatbot])
    btn_com.click(lambda h: use_chip("I completed 12th commerce group, suggest best courses and colleges", h), chatbot, [msg, chatbot])
    btn_arts.click(lambda h: use_chip("Suggest top arts and science colleges in Chennai and Trichy", h), chatbot, [msg, chatbot])

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7860))
    print(f"Launching colorful UI on http://127.0.0.1:{port}", flush=True)
    demo.launch(server_name="0.0.0.0", server_port=port, css=CUSTOM_CSS)
