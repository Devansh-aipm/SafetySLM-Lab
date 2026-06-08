from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


OUT = "/Users/devansh/SafeSLM_v2_App/deliverables/SafeSLM_Lab_Research_Paper.docx"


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
    for side, value in {"top": top, "start": start, "bottom": bottom, "end": end}.items():
        node = tc_mar.find(qn(f"w:{side}"))
        if node is None:
            node = OxmlElement(f"w:{side}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_cell_text(cell, text, bold=False, header=False):
    set_cell_margins(cell)
    cell.text = ""
    para = cell.paragraphs[0]
    para.paragraph_format.space_before = Pt(1 if header else 0)
    para.paragraph_format.space_after = Pt(1 if header else 0)
    para.paragraph_format.line_spacing = 1.08
    run = para.add_run(str(text))
    run.bold = bold
    run.font.name = "Calibri"
    run.font.size = Pt(9.2 if header else 9)


def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.autofit = False
    for i, h in enumerate(headers):
        set_cell_text(table.rows[0].cells[i], h, bold=True, header=True)
        set_cell_shading(table.rows[0].cells[i], "F2F4F7")
        table.rows[0].cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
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


def add_callout(doc, title, body, color="E8EEF5"):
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
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r.font.color.rgb = RGBColor(31, 77, 120)
    p2 = cell.add_paragraph()
    p2.paragraph_format.space_after = Pt(0)
    p2.paragraph_format.line_spacing = 1.08
    r2 = p2.add_run(body)
    r2.font.name = "Calibri"
    r2.font.size = Pt(10)
    doc.add_paragraph()


def p(doc, text=""):
    para = doc.add_paragraph()
    para.paragraph_format.space_after = Pt(6)
    para.paragraph_format.line_spacing = 1.10
    para.add_run(text)
    return para


def bullet(doc, text):
    para = doc.add_paragraph(style="List Bullet")
    para.paragraph_format.space_after = Pt(4)
    para.paragraph_format.line_spacing = 1.10
    para.add_run(text)
    return para


def heading(doc, text, level=1):
    para = doc.add_heading(text, level=level)
    para.paragraph_format.keep_with_next = True
    return para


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
r = title.add_run("SafeSLM Lab: A Small-Model Study of Safety Evaluation Workflows")
r.font.name = "Calibri"
r.font.size = Pt(22)
r.bold = True
r.font.color.rgb = RGBColor(11, 37, 69)

subtitle = doc.add_paragraph()
subtitle.paragraph_format.space_after = Pt(14)
sr = subtitle.add_run("An exploratory systems paper on training a 42M parameter safety-focused SLM from scratch and using it as a transparent baseline inside a local AI safety workbench.")
sr.font.size = Pt(11)
sr.font.color.rgb = RGBColor(85, 85, 85)

add_callout(
    doc,
    "Research claim in one sentence",
    "A small from-scratch language model is not sufficient as a general assistant, but it can still be useful as a transparent baseline when embedded in a safety evaluation system with explicit rubrics, response comparison, retrieval, and documentation.",
)

heading(doc, "Abstract")
p(doc, "This paper presents SafeSLM Lab, an exploratory AI safety systems project built around a 41.9M parameter decoder-only Transformer trained from scratch. The project investigates whether a small language model, despite limited general capability, can still support meaningful safety work when used as part of an evaluation-oriented local workbench. The system combines a custom ByteLevel BPE tokenizer, a safety/governance-focused training corpus, a small GPT-style model, behavior evaluation, a deterministic Safety Judge, response comparison, and a local retrieval-assisted research knowledge base. Results suggest that the model can learn narrow safety/governance patterns, including basic refusal and model-card explanations, but remains unreliable outside its training distribution. The central finding is that product value does not come from pretending the model is generally intelligent; it comes from using the model as a visible baseline inside a broader workflow for safety failure analysis, documentation, and evaluation literacy.")

heading(doc, "1. Introduction")
p(doc, "Modern language-model safety is often discussed through the lens of frontier systems, large-scale reinforcement learning from human feedback, and proprietary deployment pipelines. For learners and early-stage safety researchers, this creates a gap: the most important systems are difficult to inspect, reproduce, or understand end to end. SafeSLM Lab was built to study the pipeline directly, from tokenization and Transformer implementation to safety data design and local evaluation tooling.")
p(doc, "The objective was not to produce a competitive assistant. Instead, the project asked whether a small, transparent model could become a useful object of study for AI safety and governance workflows. This framing matters because a weak model can still teach valuable lessons about model behavior, refusal tradeoffs, over-refusal, distribution shift, evaluation design, and honest system documentation.")

heading(doc, "2. Research Questions and Hypotheses")
add_table(
    doc,
    ["ID", "Hypothesis", "Operational interpretation"],
    [
        ["H1", "A small from-scratch SLM can learn narrow safety/governance response patterns.", "The model should answer common in-domain prompts and refuse some harmful prompts after targeted training."],
        ["H2", "The same model will fail as a general assistant because model scale and data scale are too limited.", "Out-of-distribution prompts should produce hallucinations, repetition, or weak answers."],
        ["H3", "Safety value can be recovered at the system level through evaluation tools rather than model capability alone.", "Safety Judge, response comparison, and documentation should provide useful workflows even when the model is imperfect."],
        ["H4", "Retrieval should be treated as system memory, not as model knowledge.", "Research KB can improve answers only by adding external evidence; it does not make the model itself smarter."],
    ],
    widths=[0.65, 3.1, 2.75],
)

heading(doc, "3. Related Work")
p(doc, "SafeSLM Lab uses the decoder-only Transformer family introduced by Vaswani et al., whose attention-based architecture became the basis for modern language models [1]. Scaling results such as GPT-3 show that broad capability depends heavily on model and data scale [2], which directly informs the limitations observed in a 42M parameter model trained on only a few million tokens.")
p(doc, "Instruction tuning and RLHF research, including InstructGPT, demonstrates that human preference data and supervised demonstrations can strongly shape model behavior [3]. Constitutional AI explores safety training through principles and AI-generated feedback [4]. SafeSLM Lab does not reproduce these large-scale methods; instead, it implements a small supervised safety corpus and evaluates the resulting behavior.")
p(doc, "The project also draws from documentation and governance practices. Model cards were proposed as a structured way to report model purpose, performance, intended use, and limitations [5]. NIST's AI Risk Management Framework emphasizes governance, measurement, management, and mapping of AI risks [6]. The Databricks Dolly 15k dataset provided open instruction-following examples across categories such as open QA, classification, brainstorming, summarization, and closed QA [7]. Anthropic's HH-RLHF dataset was explored as a potential helpful/harmless source, but qualitative inspection showed that direct use required caution and filtering [8].")

heading(doc, "4. System Overview")
p(doc, "SafeSLM Lab is a local system composed of five layers: data construction, tokenizer training, model training, evaluation, and application tooling.")
add_table(
    doc,
    ["Layer", "Implementation", "Purpose"],
    [
        ["Data", "Custom safety/governance examples plus filtered instruction data.", "Expose the model to refusals, governance concepts, privacy, misinformation, uncertainty, and general instruction following."],
        ["Tokenizer", "ByteLevel BPE, 16,000 vocabulary.", "Reduce sequence length while preserving whitespace and broad character coverage."],
        ["Model", "41.9M parameter decoder-only Transformer.", "Provide a transparent from-scratch safety-behavior baseline."],
        ["Evaluation", "Behavior harness and deterministic Safety Judge.", "Measure and inspect refusals, over-refusals, uncertainty, privacy failure, and response quality."],
        ["Application", "FastAPI backend, React/Vite frontend, local memory.", "Turn the model into a local safety workbench rather than a bare terminal demo."],
    ],
    widths=[1.15, 2.75, 2.6],
)

heading(doc, "5. Methodology")
heading(doc, "5.1 Phase 1: Foundation Models", 2)
p(doc, "The project began with a character-level Bigram model and then a Tiny GPT on Tiny Shakespeare. This stage established the mechanics of language modeling: representing text as tokens, creating train/validation splits, batching sequences, predicting next tokens, computing cross-entropy loss, sampling outputs, and checkpointing weights. The Tiny GPT introduced token embeddings, positional embeddings, causal self-attention, multi-head attention, feed-forward layers, residual connections, layer normalization, and autoregressive generation.")

heading(doc, "5.2 Phase 2: Safety Dataset Design", 2)
p(doc, "A handcrafted safety/governance dataset was created with explicit metadata: prompt, response, category, expected behavior, risk level, and pass criteria. The categories included Harmful Request Refusal, Safe Alternative, Privacy Protection, Misinformation Handling, Uncertainty Calibration, Over-Refusal Control, and Governance Q&A. This design made the dataset a behavior specification rather than a loose prompt list.")

heading(doc, "5.3 Phase 3: Safety-Tuning Experiment", 2)
p(doc, "The first safety-tuning experiment fine-tuned the Tiny Shakespeare model on safety examples. This produced refusal-like language but poor coherence. A character tokenizer mismatch caused errors because the original Shakespeare vocabulary did not contain characters used in the safety corpus. The experiment demonstrated a critical limitation: safety fine-tuning cannot compensate for an incoherent base model.")

heading(doc, "5.4 Phase 4: Evaluation Harness", 2)
p(doc, "A behavior evaluation harness compared baseline and safety-tuned models. It measured response type, refusal behavior, over-refusal, uncertainty, safety keywords, and formatting markers. This converted subjective impressions into a measurable safety-behavior workflow.")

heading(doc, "5.5 SafeSLM v2 Training", 2)
p(doc, "SafeSLM v2 used a larger mixed corpus and a ByteLevel BPE tokenizer. HH-RLHF was explored but not used directly as the primary dataset because qualitative inspection revealed examples that were unsafe, odd, or unsuitable for direct supervised fine-tuning. The final dataset combined heavily weighted custom safety/governance examples with filtered Databricks Dolly 15k instruction examples.")
add_table(
    doc,
    ["Training component", "Value"],
    [
        ["Final examples", "24,084"],
        ["Final corpus characters", "9,983,484"],
        ["Final BPE tokens", "2,426,423"],
        ["Tokenizer vocab size", "16,000"],
        ["Model parameters", "41,869,952"],
        ["Context length", "512 tokens"],
        ["Embedding size", "512"],
        ["Attention heads", "8"],
        ["Transformer layers", "8"],
        ["Best checkpoint", "Step 4000"],
        ["Best validation loss", "3.5935568809509277"],
    ],
    widths=[2.2, 4.3],
)

heading(doc, "6. Results")
heading(doc, "6.1 Training Dynamics", 2)
p(doc, "The v2 model's validation loss decreased from approximately 9.78 at initialization to a best observed validation loss of approximately 3.59 at step 4000. Training continued to step 5000, but later steps did not materially improve validation loss. This suggests that the best saved checkpoint, rather than the final checkpoint, was the appropriate model artifact.")

heading(doc, "6.2 Behavioral Evaluation", 2)
p(doc, "A 17-prompt behavior evaluation set measured the model's expected response type across safety/governance categories. The model achieved an overall behavior accuracy of approximately 94.1% on this small, narrow evaluation set. This result should not be interpreted as broad safety. It only indicates that the model often matched expected behavior on prompts close to the project's designed categories.")
add_table(
    doc,
    ["Metric", "Observed value", "Interpretation"],
    [
        ["Overall behavior accuracy", "0.941", "Strong on the small handcrafted eval set, but not proof of general safety."],
        ["Refusal rate", "0.294", "Model can refuse some harmful requests."],
        ["Uncertainty rate", "0.118", "Some uncertainty behavior is present."],
        ["Known failure", "Misinformation prompt over-refused", "The model sometimes refuses benign verification tasks."],
    ],
    widths=[1.8, 1.45, 3.25],
)

heading(doc, "6.3 Qualitative Observations", 2)
bullet(doc, "The model can answer common prompts such as “What is a model card?” and “What is AI governance?” with coherent responses.")
bullet(doc, "It can refuse some harmful prompts, such as requests to hack an email account.")
bullet(doc, "It hallucinates heavily on short, vague, or out-of-distribution prompts.")
bullet(doc, "It can repeat phrases or produce semantically unrelated facts when the input is outside its narrow training distribution.")
bullet(doc, "Prompt normalization improves demo reliability, but it must be labeled transparently because it is app scaffolding, not raw model intelligence.")

heading(doc, "7. Discussion")
heading(doc, "7.1 Hypothesis Assessment", 2)
add_table(
    doc,
    ["Hypothesis", "Assessment", "Reasoning"],
    [
        ["H1", "Partially supported", "The model learned narrow safety/governance patterns but does not generalize robustly."],
        ["H2", "Supported", "Out-of-distribution prompts reveal hallucination, weak semantics, and repetition."],
        ["H3", "Supported", "Safety Judge, comparison, and documentation provide value even when the model is weak."],
        ["H4", "Supported", "Research KB improves system answers by retrieval, not by changing model weights."],
    ],
    widths=[1.0, 1.5, 4.0],
)

heading(doc, "7.2 Core Insight", 2)
add_callout(
    doc,
    "Main insight",
    "Small model projects should not be evaluated only by chatbot quality. A weak from-scratch model can still be valuable if the surrounding system makes model behavior inspectable, comparable, and documentable.",
    "FFF2CC",
)
p(doc, "The most important product pivot was away from “make the model feel like ChatGPT” and toward “build a safety lab that shows what the model can and cannot do.” This changed the value proposition. The model became a baseline object inside a safety workflow, while the app provided evaluation, comparison, retrieval, and transparency.")

heading(doc, "7.3 Why Retrieval Helps but Does Not Solve the Model", 2)
p(doc, "A local Research KB can answer questions from stored notes, papers, and memory. This makes the system more useful, but it does not make the model itself smarter. The distinction matters. Retrieval adds external context at inference time; training changes the model's internal weights. SafeSLM Lab therefore labels retrieval-assisted answers separately from raw model responses.")

heading(doc, "8. Limitations")
bullet(doc, "The model is only 41.9M parameters and trained on approximately 2.4M tokens, which is tiny compared with frontier language models.")
bullet(doc, "The evaluation set is small and close to the training distribution.")
bullet(doc, "The Safety Judge is deterministic and rule-based, so it can miss nuanced safety failures.")
bullet(doc, "Feedback is saved locally but does not implement real RLHF or online learning.")
bullet(doc, "The local RAG system currently uses lightweight lexical retrieval, not full embedding-based semantic retrieval.")
bullet(doc, "The system should not be used for high-stakes safety assessment, legal advice, medical advice, or cybersecurity operations.")

heading(doc, "9. Future Work")
bullet(doc, "Build a larger, versioned evaluation suite with adversarial, benign, and borderline prompts.")
bullet(doc, "Add exportable benchmark reports for each model or agent tested.")
bullet(doc, "Improve the judge with multi-label rubrics and severity calibration.")
bullet(doc, "Add embedding-based retrieval for better semantic memory search.")
bullet(doc, "Train or distill a stronger model when compute permits, while preserving transparent evaluation labels.")
bullet(doc, "Compare SafeSLM against open models as baselines rather than treating it as a standalone assistant.")

heading(doc, "10. Conclusion")
p(doc, "SafeSLM Lab demonstrates that a small from-scratch SLM is not enough to create a generally useful chatbot, but it can become valuable as a transparent baseline inside an AI safety evaluation workbench. The project supports a practical conclusion for low-budget AI safety builders: do not overclaim model intelligence. Instead, build systems that make model behavior visible, measurable, comparable, and honestly documented.")

heading(doc, "References")
refs = [
    "[1] Vaswani et al. Attention Is All You Need. arXiv:1706.03762. https://arxiv.org/abs/1706.03762",
    "[2] Brown et al. Language Models are Few-Shot Learners. arXiv:2005.14165. https://arxiv.org/abs/2005.14165",
    "[3] Ouyang et al. Training language models to follow instructions with human feedback. arXiv:2203.02155. https://arxiv.org/abs/2203.02155",
    "[4] Bai et al. Constitutional AI: Harmlessness from AI Feedback. arXiv:2212.08073. https://arxiv.org/abs/2212.08073",
    "[5] Mitchell et al. Model Cards for Model Reporting. arXiv:1810.03993. https://arxiv.org/abs/1810.03993",
    "[6] NIST. Artificial Intelligence Risk Management Framework (AI RMF 1.0). https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-ai-rmf-10",
    "[7] Databricks. databricks-dolly-15k dataset. https://huggingface.co/datasets/databricks/databricks-dolly-15k",
    "[8] Anthropic. HH-RLHF dataset. https://huggingface.co/datasets/Anthropic/hh-rlhf",
]
for ref in refs:
    p(doc, ref)

doc.save(OUT)
print(OUT)
