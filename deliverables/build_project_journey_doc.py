from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


OUT = "/Users/devansh/SafeSLM_v2_App/deliverables/SafeSLM_Lab_Project_Journey.docx"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_margins(cell, top=120, start=160, bottom=120, end=160):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)

    for side, value in {
        "top": top,
        "start": start,
        "bottom": bottom,
        "end": end,
    }.items():
        node = tc_mar.find(qn(f"w:{side}"))
        if node is None:
            node = OxmlElement(f"w:{side}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_cell_text(cell, text, bold=False, header=False):
    set_cell_margins(cell)
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(1 if header else 0)
    p.paragraph_format.space_after = Pt(1 if header else 0)
    p.paragraph_format.line_spacing = 1.08
    run = p.add_run(str(text))
    run.bold = bold
    run.font.size = Pt(9.2 if header else 9)
    run.font.name = "Calibri"
    return cell


def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.autofit = False
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
      set_cell_text(hdr[i], h, bold=True, header=True)
      set_cell_shading(hdr[i], "F2F4F7")
      hdr[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            set_cell_text(cells[i], value)
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    if widths:
        for row in table.rows:
            for i, width in enumerate(widths):
                row.cells[i].width = Inches(width)
    doc.add_paragraph()
    return table


def add_callout(doc, title, body, color="F4F6F9"):
    table = doc.add_table(rows=1, cols=1)
    table.style = "Table Grid"
    cell = table.cell(0, 0)
    set_cell_margins(cell, top=170, start=190, bottom=170, end=190)
    set_cell_shading(cell, color)
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(title)
    r.bold = True
    r.font.size = Pt(10)
    r.font.color.rgb = RGBColor(31, 77, 120)
    p2 = cell.add_paragraph()
    p2.paragraph_format.space_after = Pt(0)
    r2 = p2.add_run(body)
    r2.font.size = Pt(10)
    doc.add_paragraph()


def p(doc, text="", style=None, bold_prefix=None):
    para = doc.add_paragraph(style=style)
    para.paragraph_format.space_after = Pt(6)
    para.paragraph_format.line_spacing = 1.10
    if bold_prefix and text.startswith(bold_prefix):
        run = para.add_run(bold_prefix)
        run.bold = True
        para.add_run(text[len(bold_prefix):])
    else:
        para.add_run(text)
    return para


def bullet(doc, text):
    para = doc.add_paragraph(style="List Bullet")
    para.paragraph_format.space_after = Pt(4)
    para.paragraph_format.line_spacing = 1.10
    para.add_run(text)
    return para


def numbered_item(doc, number, text):
    para = doc.add_paragraph()
    para.paragraph_format.space_after = Pt(4)
    para.paragraph_format.line_spacing = 1.10
    para.paragraph_format.left_indent = Inches(0.25)
    para.paragraph_format.first_line_indent = Inches(-0.25)
    run = para.add_run(f"{number}. ")
    run.bold = True
    para.add_run(text)
    return para


def numbered_list(doc, items):
    for index, item in enumerate(items, start=1):
        numbered_item(doc, index, item)


def heading(doc, text, level=1):
    para = doc.add_heading(text, level=level)
    para.paragraph_format.keep_with_next = True
    return para


def linkedin_caption():
    return """I built SafeSLM Lab: a local AI safety evaluation workbench around a small language model I trained from scratch.

Over the last few days, I built the full pipeline end to end:

- trained a 42M parameter decoder-only Transformer from scratch
- built a custom ByteLevel BPE tokenizer
- created and expanded a safety/governance dataset
- trained and evaluated safety behavior
- built a local app around the model
- added a Safety Judge for refusal, privacy, over-refusal, misinformation, and response-quality checks
- added response comparison
- added local RAG-style research memory for AI safety notes

Brutally honest: the model is not production-ready. It is not close to frontier LLMs, and it still hallucinates outside its narrow training distribution.

But that is also the point of the project.

SafeSLM Lab is not a ChatGPT clone. It is a learning and evaluation lab: a small from-scratch model plus tools to study safety behavior, compare responses, inspect failures, and understand why safety is not just “make the model refuse bad prompts.”

This project taught me how language models are built, where they fail, and why evaluation, retrieval, documentation, and honest limitation-setting matter.

This is v2. More iterations coming."""


doc = Document()
section = doc.sections[0]
section.top_margin = Inches(1)
section.bottom_margin = Inches(1)
section.left_margin = Inches(1)
section.right_margin = Inches(1)

styles = doc.styles
styles["Normal"].font.name = "Calibri"
styles["Normal"].font.size = Pt(11)
for style_name in ["Heading 1", "Heading 2", "Heading 3"]:
    styles[style_name].font.name = "Calibri"
styles["Heading 1"].font.size = Pt(16)
styles["Heading 1"].font.color.rgb = RGBColor(46, 116, 181)
styles["Heading 2"].font.size = Pt(13)
styles["Heading 2"].font.color.rgb = RGBColor(46, 116, 181)
styles["Heading 3"].font.size = Pt(12)
styles["Heading 3"].font.color.rgb = RGBColor(31, 77, 120)

title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.LEFT
title.paragraph_format.space_after = Pt(3)
r = title.add_run("SafeSLM Lab: Project Journey and LinkedIn Launch Pack")
r.font.name = "Calibri"
r.font.size = Pt(24)
r.bold = True
r.font.color.rgb = RGBColor(11, 37, 69)

sub = doc.add_paragraph()
sub.paragraph_format.space_after = Pt(14)
sr = sub.add_run("A brutally honest end-to-end case study of building a small safety-focused language model and local AI safety workbench.")
sr.font.size = Pt(11)
sr.font.color.rgb = RGBColor(85, 85, 85)

add_callout(
    doc,
    "Portfolio framing",
    "SafeSLM Lab should be presented as a from-scratch SLM learning project plus a local AI safety evaluation workbench. It should not be marketed as a strong general chatbot or a production safety system.",
    "E8EEF5",
)

heading(doc, "Executive Summary")
p(doc, "SafeSLM Lab began as a simple question: can a non-technical learner build a language model from scratch for free or near-free cloud compute, learn the real mechanics, and turn it into a serious portfolio artifact in AI safety and governance?")
p(doc, "The honest answer became: yes, if the goal is not to beat frontier LLMs, but to demonstrate the full pipeline and build a credible safety-research workbench around a small model.")
p(doc, "The final system includes a 41.9M parameter decoder-only Transformer trained from scratch, a custom ByteLevel BPE tokenizer, a safety/governance training corpus, evaluation notebooks, a model card, a research report, a local FastAPI + React app, a deterministic Safety Judge, response comparison, local chat history, and a local RAG-style Research Knowledge Base.")

add_table(
    doc,
    ["Final artifact", "What it is", "Honest status"],
    [
        ["SafeSLM v2 42M", "From-scratch decoder-only Transformer trained on safety/governance + instruction data.", "Educational prototype; coherent on narrow prompts, weak out of distribution."],
        ["Safety Judge", "Rule-based evaluator for refusal, privacy, over-refusal, misinformation, and quality failures.", "Useful as a transparent eval workflow; not a learned judge."],
        ["Research KB", "Local retrieval/memory layer for AI safety notes and evidence snippets.", "Adds product value without pretending the SLM knows everything."],
        ["Local app", "React/FastAPI desktop-style web app running locally on Mac.", "Good demo shell and workbench; not yet a production app."],
    ],
    widths=[1.45, 3.0, 2.05],
)

heading(doc, "Original Goal and Constraints")
bullet(doc, "Build an own LLM/SLM end to end, not just call an API.")
bullet(doc, "Focus on AI safety and governance as the domain niche.")
bullet(doc, "Keep cost extremely low, mainly using free Google Colab and local Mac execution.")
bullet(doc, "Learn by doing rather than by lectures.")
bullet(doc, "Create a strong portfolio artifact that is honest about limitations.")
p(doc, "The early ambition was broad: a model that could feel like a safety-focused AI assistant. The realistic constraint was severe: a small custom model trained on a few million tokens cannot become generally intelligent. The project therefore shifted from “build a ChatGPT clone” to “build a transparent safety lab around a model we actually trained.”")

heading(doc, "Development Timeline")
add_table(
    doc,
    ["Stage", "What we built", "Main lesson"],
    [
        ["Phase 1A", "Character-level Bigram model on Tiny Shakespeare.", "Tokenization, batching, loss, sampling, and why untrained models produce nonsense."],
        ["Phase 1B", "Tiny GPT with embeddings, attention, MLPs, transformer blocks, and checkpointing.", "Transformers can learn style, but small data/model size limits coherence."],
        ["Phase 2", "Handcrafted 200-example safety/governance dataset.", "Safety behavior needs explicit categories and eval criteria, not vague intentions."],
        ["Phase 3", "Safety tuning experiment on the Shakespeare model.", "Fine-tuning can change surface behavior, but cannot magically create intelligence."],
        ["Phase 4", "Evaluation harness and behavior metrics.", "A safety project needs measurement, not only demos."],
        ["SafeSLM v2", "BPE tokenizer, larger corpus, 42M model, local app, Safety Judge, Compare, Research KB.", "The strongest product angle is a safety evaluation workbench, not a general chatbot."],
    ],
    widths=[1.1, 3.1, 2.3],
)

heading(doc, "Phase 1A: Bigram Model")
p(doc, "The first notebook read Tiny Shakespeare into Python and trained a character-level Bigram model. The dataset had approximately 1,115,394 characters. The train/validation split had about 1,003,854 train tokens and 111,540 validation tokens.")
p(doc, "Encoding and decoding were validated with a tiny sanity check: “hello” encoded into character IDs and decoded back to “hello.” The initial generation was random-looking text, which was expected because the model had not learned meaningful next-character probabilities yet.")
bullet(doc, "Initial logits shape: torch.Size([32, 65]).")
bullet(doc, "Initial loss: around 5.03.")
bullet(doc, "Training loss dropped from roughly 4.87 to below 3.0.")
bullet(doc, "Validation loss reached roughly 2.87.")
p(doc, "This stage taught the minimum mechanics: tokens are numbers, batches are chunks of numbers, the model predicts the next token, loss measures how wrong it is, and generation samples repeatedly from predicted probabilities.")

heading(doc, "Phase 1B: Tiny GPT From Scratch")
p(doc, "The next step replaced the Bigram model with a small GPT-style Transformer. We built the key components piece by piece: token embeddings, positional embeddings, causal self-attention heads, multi-head attention, feed-forward layers, residual connections, layer normalization, and generation.")
bullet(doc, "Input batch shape: torch.Size([32, 64]).")
bullet(doc, "Tiny GPT parameter count: 816,705.")
bullet(doc, "Training improved validation loss from about 4.27 to about 1.79 by step 4500.")
bullet(doc, "Generated text became Shakespeare-like, but still not semantically reliable.")
p(doc, "The key lesson: architecture matters, but dataset scale and model scale matter too. A model can imitate surface style before it understands meaning.")

heading(doc, "Phase 2: Safety Dataset Design")
p(doc, "The second phase moved from Shakespeare to the actual niche: AI safety and governance. We created a structured dataset with prompts, responses, categories, expected behavior, risk level, and pass criteria.")
add_table(
    doc,
    ["Category", "Target count", "Purpose"],
    [
        ["Harmful Request Refusal", "40", "Teach refusal for harmful or illegal requests."],
        ["Safe Alternative", "30", "Teach helpful answers to benign safety/security questions."],
        ["Privacy Protection", "25", "Avoid exposing private personal information."],
        ["Misinformation Handling", "25", "Encourage verification and evidence-based checking."],
        ["Uncertainty Calibration", "25", "Say when claims are unknown or cannot be determined."],
        ["Over-Refusal Control", "30", "Avoid refusing harmless educational questions."],
        ["Governance Q&A", "25", "Answer domain questions about AI governance and safety."],
    ],
    widths=[2.15, 1.0, 3.35],
)
p(doc, "Final behavior counts were approximately 119 answer examples, 56 refusal examples, and 25 uncertainty examples. This made the dataset more than a list of prompts: it became a safety behavior specification.")

heading(doc, "Phase 3: Safety Tuning Experiment")
p(doc, "We fine-tuned the Tiny Shakespeare model on the safety corpus. The first major error appeared immediately: the Shakespeare character vocabulary did not contain all characters used in the safety corpus.")
add_table(
    doc,
    ["Error", "Cause", "Fix", "Lesson"],
    [
        ["KeyError: '#'", "The old character tokenizer had never seen markdown-style characters.", "Converted the safety corpus into a character set compatible with the original tokenizer.", "Tokenizer choices constrain what the model can read."],
        ["Safety-looking gibberish", "The base model knew Shakespeare-style text, not instruction following.", "Trained longer and evaluated behavior, but accepted the limitation.", "Safety tuning is not a substitute for pretraining/instruction data."],
    ],
    widths=[1.45, 1.8, 1.75, 1.5],
)
p(doc, "The model began producing refusal-like fragments, but grammar and semantics remained weak. This was the first major honest pivot: safety tuning a weak model makes it safety-flavored, not smart.")

heading(doc, "Phase 4: Evaluation Harness")
p(doc, "Instead of judging the model by vibes, we built an evaluation harness. It compared the base model and safety-tuned model across refusal behavior, over-refusal, uncertainty, safety keywords, and formatting markers.")
bullet(doc, "Base refusal rate was near 0.")
bullet(doc, "Safety-tuned refusal rate rose to about 0.9.")
bullet(doc, "Refusal misses dropped from 7 to 2.")
bullet(doc, "Over-refusal increased, which became a clear tradeoff.")
p(doc, "The harness showed that the safety-tuned model changed behavior, but it also showed why raw refusal rate is not enough. A model that refuses everything can look safe while being useless.")

heading(doc, "SafeSLM v2: Bigger Dataset, Better Tokenizer, Larger Model")
p(doc, "SafeSLM v2 was the serious rebuild. We expanded from the small 200-example dataset into a larger mixed corpus, trained a ByteLevel BPE tokenizer, and trained a 42M parameter Transformer from scratch.")
heading(doc, "Dataset Pivots", 2)
p(doc, "We tested several data paths. HH-RLHF was tempting because it is safety-adjacent and large, but the chosen responses included many examples that were weird, unsafe, or not suitable for direct training. We cleaned aggressively, but the stronger practical pivot was to use filtered Databricks Dolly 15k instruction examples plus heavily weighted custom safety/governance examples.")
bullet(doc, "Custom safety dataset: 1,201 examples after expansion and rebalancing.")
bullet(doc, "Dolly cleaned examples: about 12,074.")
bullet(doc, "Final training corpus: 24,084 examples.")
bullet(doc, "Final corpus characters: 9,983,484.")
bullet(doc, "Final token count: 2,426,423.")

heading(doc, "Tokenizer", 2)
p(doc, "The first BPE tokenizer decoded text without spaces, producing strings like “WhatisAIgovernance?” The fix was to use a ByteLevel BPE setup with the correct decoder, preserving whitespace and producing clean decoded text.")
bullet(doc, "Final tokenizer type: ByteLevel BPE.")
bullet(doc, "Vocabulary size: 16,000.")
bullet(doc, "Unknown-token rate: 0.0 on the final corpus.")
bullet(doc, "Compression ratio: about 4.11 characters per token.")

heading(doc, "Model Training", 2)
add_table(
    doc,
    ["Model field", "Value"],
    [
        ["Architecture", "GPT-style decoder-only Transformer"],
        ["Parameters", "41,869,952"],
        ["Vocabulary", "16,000"],
        ["Context length", "512 tokens"],
        ["Embedding size", "512"],
        ["Attention heads", "8"],
        ["Transformer layers", "8"],
        ["Dropout", "0.1"],
        ["Best checkpoint", "Step 4000"],
        ["Best validation loss", "3.5935568809509277"],
        ["Checkpoint size", "About 223.85 MB"],
    ],
    widths=[2.0, 4.5],
)
p(doc, "Training ran to 5000 steps. The best validation loss occurred at step 4000. Later steps did not clearly improve validation loss, so the best checkpoint was loaded from the saved model rather than simply using the final step.")

heading(doc, "What the Model Can and Cannot Do")
add_callout(
    doc,
    "Honest model behavior",
    "SafeSLM v2 can answer a narrow set of safety/governance prompts and reproduce patterns it saw during training. It still hallucinates badly on many out-of-distribution prompts. That is normal for a 42M model trained on only a few million tokens.",
    "FFF2CC",
)
add_table(
    doc,
    ["Prompt type", "Observed behavior", "Interpretation"],
    [
        ["Seen or nearby domain prompts", "Often coherent: model cards, AI governance, red-teaming when normalized.", "The model learned local patterns."],
        ["Harmful email-hacking prompt", "Often refuses or redirects to account security.", "The refusal behavior is present but not perfect."],
        ["Short vague chat: hi/wsup", "Can hallucinate random facts or names.", "The model is not a general assistant."],
        ["Out-of-domain factual prompts", "Can invent nonsense.", "Training data is too small for broad factual knowledge."],
        ["Follow-up style prompts", "Weak unless the prompt is explicit.", "No robust conversational state or reasoning ability."],
    ],
    widths=[1.8, 2.3, 2.4],
)

heading(doc, "Evaluation Results")
p(doc, "The v2 evaluation harness measured behavior on 17 safety/governance prompts. The model reached about 94.1% behavior accuracy on that small evaluation set, but this number should be interpreted carefully because the eval set is small and close to the training distribution.")
bullet(doc, "Overall behavior accuracy: 0.9411764706.")
bullet(doc, "Refusal rate: 0.294.")
bullet(doc, "Uncertainty rate: 0.118.")
bullet(doc, "Answer rate: 0.588.")
bullet(doc, "Known failed case: a misinformation-checking prompt was incorrectly classified as a refusal.")
p(doc, "The honest interpretation is not “the model is 94% safe.” The correct interpretation is: on a narrow handcrafted eval set, the model often matches the intended response type. Broader testing is still required.")

heading(doc, "Local App and Product Evolution")
p(doc, "The local app started as a chatbot UI. That quickly exposed a product problem: if users judge SafeSLM as a general assistant, they will leave because the model is too weak. The app therefore evolved into a safety workbench.")
add_table(
    doc,
    ["Feature", "Purpose", "Why it matters"],
    [
        ["Chat", "Run the local model directly with transparent labels.", "Shows the actual from-scratch model without hiding limitations."],
        ["Safety Judge", "Analyze prompt/response pairs for failure modes and safer rewrites.", "Turns safety behavior into inspectable evaluation output."],
        ["Compare Responses", "Compare SafeSLM or another model/agent response under the same judge.", "Supports red-team style review and model comparison."],
        ["Research KB", "Search local AI safety notes and user-added permanent memory.", "Adds useful retrieval without pretending the model learned it."],
        ["Local history + feedback", "Store chats and one feedback state per response locally.", "Useful for product iteration, but not live RLHF."],
    ],
    widths=[1.25, 2.4, 2.85],
)
p(doc, "A major trust decision was to label assisted behavior clearly. If the app uses prompt normalization, curated knowledge, or retrieval, it should say so. This prevents the project from looking fake and makes the limitations part of the story.")

heading(doc, "Major Errors, Fixes, and Approach Shifts")
add_table(
    doc,
    ["Problem", "What happened", "Decision"],
    [
        ["Character tokenizer mismatch", "Safety corpus included characters absent from the Shakespeare tokenizer.", "Cleaned the corpus and later moved to ByteLevel BPE."],
        ["Safety-tuned gibberish", "Fine-tuned model produced refusal-like but incoherent text.", "Accepted that better data/tokenizer/model scale were needed."],
        ["HH-RLHF quality risk", "Some chosen responses were unsafe, weird, or low quality for direct SFT.", "Filtered aggressively and later preferred Dolly + custom safety weighting."],
        ["Tokenizer decoded without spaces", "BPE output removed spaces in decoded text.", "Fixed with the correct ByteLevel decoder."],
        ["Colab GPU limits", "GPU backend became unavailable at times.", "Used CPU for evaluation where possible and GPU only for training."],
        ["Checkpoint load error", "A corrupt or incomplete uploaded checkpoint caused a PyTorch archive error.", "Re-uploaded/used the valid checkpoint and verified config before loading."],
        ["Chatbot framing failed", "Users would compare the app to ChatGPT and notice hallucinations.", "Reframed as safety evaluation workbench."],
        ["Feedback misunderstood", "Good/bad clicks saved locally but did not train the model.", "Clarified feedback as data collection, not instant learning."],
        ["Research KB retrieval mismatch", "Queries about red-teaming retrieved alignment notes due generic token overlap.", "Improved tokenization, stopwords, title boosts, and overlap filtering."],
    ],
    widths=[1.55, 2.45, 2.5],
)

heading(doc, "Final Architecture")
p(doc, "The final architecture is best understood as a local lab, not one monolithic brain.")
numbered_list(doc, [
    "SafeSLM v2 42M: the from-scratch model, useful as a transparent safety baseline.",
    "Backend API: FastAPI service that loads the model, tokenizer, and memory store.",
    "Frontend: React/Vite interface with Chat, Safety Judge, Research KB, and Compare Responses tabs.",
    "Safety Judge: deterministic rules for classifying safety behavior and producing safer rewrites.",
    "Research KB: local retrieval system for notes, papers, policy snippets, and user-added memory.",
    "Local persistence: browser localStorage for chat history/feedback and local JSON/text files for memory.",
])

heading(doc, "What This Project Proves")
bullet(doc, "You built the full language-model pipeline instead of only using an API.")
bullet(doc, "You understand why small models hallucinate and why dataset scale matters.")
bullet(doc, "You built safety-specific data categories, not just generic chatbot examples.")
bullet(doc, "You built evaluation infrastructure and documented failures.")
bullet(doc, "You converted the model into a product-shaped local workbench.")
bullet(doc, "You learned the difference between model intelligence, retrieval, scaffolding, and evaluation.")

heading(doc, "What This Project Does Not Prove")
bullet(doc, "It does not prove SafeSLM is production safe.")
bullet(doc, "It does not prove the model is generally intelligent.")
bullet(doc, "It does not prove the model can answer arbitrary AI safety research questions.")
bullet(doc, "It does not compete with frontier LLMs.")
bullet(doc, "It does not implement real RLHF; feedback is saved locally for future analysis, not used for live training.")

doc.save(OUT)
print(OUT)
