import os
from pptx import Presentation
from pptx.util import Inches, Pt


def save_architecture_pptx(output_path: str) -> None:
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    title = slide.shapes.title or slide.shapes.add_textbox(Inches(1), Inches(0.5), Inches(8), Inches(1))
    title.text = "RAG Architecture"
    body = slide.shapes.add_textbox(Inches(0.5), Inches(1.5), Inches(9), Inches(4))
    tf = body.text_frame
    tf.text = "PDFs -> Chunking -> Embeddings -> FAISS -> Retrieval -> LLM -> Answer"
    prs.save(output_path)


def save_final_presentation(output_path: str) -> None:
    prs = Presentation()
    # Title
    s1 = prs.slides.add_slide(prs.slide_layouts[0])
    s1.shapes.title.text = "Cyclone Docs RAG"
    s1.placeholders[1].text = "Retrieval-Augmented Generation over technical PDFs"
    # Architecture
    s2 = prs.slides.add_slide(prs.slide_layouts[1])
    s2.shapes.title.text = "Architecture"
    s2.placeholders[1].text = "PDFs -> Chunking -> Embeddings -> FAISS -> Retrieval -> LLM -> Answer"
    # Design choices
    s3 = prs.slides.add_slide(prs.slide_layouts[1])
    s3.shapes.title.text = "Design Choices"
    s3.placeholders[1].text = "MiniLM embeddings, FAISS, Flan-T5, MMR retrieval, strict citing"
    # Usage
    s4 = prs.slides.add_slide(prs.slide_layouts[1])
    s4.shapes.title.text = "Usage"
    s4.placeholders[1].text = (
        "1) pip install -r prototype/requirements.txt\n"
        "2) python prototype/rag_cli.py index --pdf-dir <dir>\n"
        "3) python prototype/rag_cli.py query 'Your question'"
    )
    prs.save(output_path)


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(__file__))
    save_architecture_pptx(os.path.join(root, "architecture_diagram.pptx"))
    save_final_presentation(os.path.join(root, "Final_Presentation.pptx"))


