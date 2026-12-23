import gradio as gr

from config import BASE_DIR
from semantic_recs import TONES, get_categories, recommend_books

with gr.Blocks() as dashboard:
    gr.Markdown("# Semantic Book Recommender")

    with gr.Column():
        user_query = gr.Textbox(
            label="Please enter a description of a book:",
            placeholder="e.g. A story about forgiveness",
        )
        category_dropdown = gr.Dropdown(choices=get_categories(), label="Select a category:", value="All")
        tone_dropdown = gr.Dropdown(choices=TONES, label="Select an emotional tone:", value="All")
        submit_button = gr.Button("Find Recommendation")

        gr.Markdown("## Recommendations")
        output = gr.Gallery(label="Recommended books", columns=8, rows=2)

        submit_button.click(
            fn=recommend_books,
            inputs=[user_query, category_dropdown, tone_dropdown],
            outputs=output,
        )


if __name__ == "__main__":
    dashboard.launch(theme=gr.themes.Glass(), allowed_paths=[str(BASE_DIR / "assets")])
