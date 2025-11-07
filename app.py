import os
import re
import numpy as np
from PIL import Image
from wordcloud import WordCloud, STOPWORDS, ImageColorGenerator
import gradio as gr
import logging

# Optional dependencies
try:
    import spacy
    HAS_SPACY = True
    nlp = spacy.load('en_core_web_sm', disable=['parser', 'ner'])
    nlp.max_length = 3000000
except ImportError:
    HAS_SPACY = False

try:
    from scipy.ndimage import gaussian_gradient_magnitude
    HAS_SCIPY = True
except ImportError:
    HAS_SCIPY = False

# Configure logging
logging.basicConfig(level=logging.INFO)

if HAS_SPACY:
    JUNK_WORDS = {
        'attachment','imagewebp','imagejpeg','jpg','jpeg','png','gif','bmp',
        'tiff','raw','image','bytes','byte','sent','received',
        'filename','version','edit','mp4','video','new','open','close','mp3','send'
    }
    # anything that looks like a pure hex string of length ≥3
    HEX_RE = re.compile(r'^[0-9a-f]{3,}$', re.IGNORECASE)

    TIMESTAMP_RE = re.compile(r'\b[0-9]{1,2}:[0-9]{2}\s?(?:am|pm)?', re.IGNORECASE)
    DATETIME_RE = re.compile(
        r'\b(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun),?\s\d{1,2}\s\w+\s\d{4}\s'
        r'\d{2}:\d{2}:\d{2}\s[+-]\d{4}'
    )
    URL_RE       = re.compile(r'https?://\S+|www\.\S+')
    EMOJI_RE     = re.compile(r'[\U00010000-\U0010FFFF]', flags=re.UNICODE)
    NON_ASCII_RE = re.compile(r'[^\x00-\x7F]+')
    META_RE      = re.compile(r'^(From:|Type:|Sent:|Received:)', re.IGNORECASE)

    def clean_text(raw: str, exclude_emojis: bool = True) -> str:
        lines = []
        for ln in raw.splitlines():
            if META_RE.match(ln):
                continue
            ln = URL_RE.sub('', ln)
            ln = TIMESTAMP_RE.sub('', ln)
            ln = DATETIME_RE.sub('', ln)
            if exclude_emojis:
                ln = EMOJI_RE.sub('', ln)
            ln = NON_ASCII_RE.sub('', ln)
            lines.append(ln)
        return ' '.join(lines).lower()

    def is_good(token):
        # remove obvious stop/punct/number tokens
        if token.is_stop or token.is_punct or token.like_num:
            return False
        lemma = token.lemma_.lower()
        # drop short words, explicit junk, pure-hex, or any token containing digits
        if (
            len(lemma) < 3 or
            lemma in JUNK_WORDS or
            HEX_RE.match(lemma) or
            any(ch.isdigit() for ch in lemma)
        ):
            return False
        # keep only “real” content words (no modals)
        return token.pos_ in {'NOUN','VERB','ADJ','ADV'} and not token.tag_.startswith('MD')

    def extract(text: str):
        length = len(text)
        CHUNK_SIZE = 200000
        for i in range(0, length, CHUNK_SIZE):
            chunk = text[i:i+CHUNK_SIZE]
            for doc in nlp.pipe([chunk], batch_size=1):
                for t in doc:
                    if is_good(t):
                        yield t.lemma_.lower()

else:
    def clean_text(raw: str, exclude_emojis: bool = True) -> str:
        return raw
    def extract(text: str):
        return []


def build_gray_mask(path, width, height):
    img = Image.open(path).convert('L').resize((width, height), Image.LANCZOS)
    gray = np.array(img)
    return (gray > 0).astype(np.uint8) * 255


def build_color_mask(path, width, height):
    img = Image.open(path).convert('RGB').resize((width, height), Image.LANCZOS)
    color_arr = np.array(img)

    mask = color_arr.copy()
    black = (mask.sum(axis=2) == 0)
    mask[black] = 255

    if HAS_SCIPY:
        edges = np.mean([
            gaussian_gradient_magnitude(color_arr[:,:,i] / 255.0, 2)
            for i in range(3)
        ], axis=0)
        mask[edges > 0.08] = 255

    mask2d = mask[:,:,0]
    return mask2d, color_arr


def generate_wordcloud(
    width, height, exclude_words, text_file, mask_img,
    max_words, background_color, contour_color, contour_width,
    colormap, prefer_horizontal, use_mask_colors, smart_filter,
    exclude_emojis, font_name
):
    if text_file is None:
        return None

    try:
        with open(text_file.name, encoding='utf-8') as f:
            text = f.read()
    except Exception as e:
        logging.error(f"Error reading text file: {e}")
        return None

    if smart_filter and HAS_SPACY:
        cleaned = clean_text(text, exclude_emojis=exclude_emojis)
        text = ' '.join(extract(cleaned))

    for w in exclude_words.split(','):
        text = re.sub(rf"\b{re.escape(w.strip())}\b", '', text, flags=re.IGNORECASE)

    w, h = int(width), int(height)

    # Font handling
    fonts_dir = os.path.join(os.path.dirname(__file__), 'fonts')
    font_path = None
    if font_name and font_name != "Default":
        candidate = os.path.join(fonts_dir, font_name)
        if os.path.exists(candidate):
            font_path = candidate

    if use_mask_colors and mask_img:
        mask_arr, color_img = build_color_mask(mask_img, w, h)

        wc = WordCloud(
            width=w, height=h,
            background_color=background_color,
            max_words=int(max_words),
            mask=mask_arr,
            contour_width=int(contour_width),
            contour_color=contour_color,
            prefer_horizontal=float(prefer_horizontal),
            stopwords=STOPWORDS,
            relative_scaling=0,
            random_state=42,
            font_path=font_path
        ).generate(text)

        wc = wc.recolor(color_func=ImageColorGenerator(color_img))
        return wc.to_image()

    else:
        mask_arr = build_gray_mask(mask_img, w, h) if mask_img else None

        wc = WordCloud(
            width=w, height=h,
            background_color=background_color,
            max_words=int(max_words),
            mask=mask_arr,
            contour_width=int(contour_width),
            contour_color=contour_color,
            colormap=colormap,
            prefer_horizontal=float(prefer_horizontal),
            stopwords=STOPWORDS,
            font_path=font_path
        ).generate(text)

        return wc.to_image()


def build_ui():
    # Discover available font files
    fonts_dir = os.path.join(os.path.dirname(__file__), 'fonts')
    font_files = ['Default']
    if os.path.isdir(fonts_dir):
        font_files += [f for f in os.listdir(fonts_dir) if f.lower().endswith('.ttf')]

    with gr.Blocks() as demo:
        gr.Markdown('# WordCloud Generator')

        with gr.Row():
            with gr.Column(scale=1, min_width=350):
                width_slider     = gr.Slider(100, 2000, 800, step=50, label='Width (px)', info='Width of the output image in pixels.')
                height_slider    = gr.Slider(100, 2000, 600, step=50, label='Height (px)', info='Height of the output image in pixels.')
                exclude_textbox  = gr.Textbox(label='Exclude Words (comma-separated)', info='Comma-separated list of words to exclude from the word cloud.')
                upload_text      = gr.File(label='Text File (.txt)', file_types=['.txt'], type='filepath')
                upload_mask      = gr.Image(label='Mask Image (optional)', type='filepath')
                max_words_slider = gr.Slider(10,2000,1000,step=10,label='Max Words',info='Maximum number of words to include in the word cloud.')
                contour_width_sl = gr.Slider(0,10,1,step=1,label='Contour Width',info='Width of the contour line around the word cloud.')
                bg_color_picker  = gr.ColorPicker('#ffffff', label='Background Color', info='Background color for the word cloud (hidden when using mask colors).')
                contour_color_pk = gr.ColorPicker('#000000', label='Contour Color', info='Color of the contour line around the word cloud (hidden when using mask colors).')
                colormap_dd      = gr.Dropdown([
                                      'viridis','plasma','inferno','magma','cividis',
                                       'cool','spring','summer','autumn','winter',
                                       'rainbow','twilight','hsv'],
                                      value='viridis', label='Colormap', info='Matplotlib colormap used when not using mask colors (hidden when using mask colors).')
                prefer_horiz_sl  = gr.Slider(0.0,1.0,0.9,step=0.1,label='Prefer Horizontal',info='Proportion of words that should be laid out horizontally (0.0–1.0).')
                use_mask_clr     = gr.Checkbox(label='Use Mask Colors', value=False, info='Apply the colors from the mask image to the word cloud.')
                smart_filter_cb  = gr.Checkbox(label='Enable Smart Junk Filter', value=False, visible=HAS_SPACY)
                emoji_exclude_cb = gr.Checkbox(label='Exclude Emojis', value=True, info='Remove emojis from the text before generating the word cloud.')
                font_dd = gr.Dropdown(font_files, value='Default', label='Font', info='Font used for word cloud text. Place .ttf files in the fonts directory for more choices.')

                def toggle_mask_options(use_mask):
                    if use_mask:
                        return (
                            gr.update(value='#000000', visible=False),
                            gr.update(visible=False),
                            gr.update(value='#000000', visible=False)
                        )
                    return (
                        gr.update(visible=True),
                        gr.update(visible=True),
                        gr.update(visible=True)
                    )

                use_mask_clr.change(
                    fn=toggle_mask_options,
                    inputs=[use_mask_clr],
                    outputs=[bg_color_picker, colormap_dd, contour_color_pk]
                )

                with gr.Row():
                    clear_btn = gr.Button('Clear')
                    gen_btn   = gr.Button('Generate')

            with gr.Column(scale=1, min_width=350):
                output_img = gr.Image(label='Word Cloud Output', type='pil')

        inputs = [
            width_slider, height_slider, exclude_textbox,
            upload_text, upload_mask, max_words_slider,
            bg_color_picker, contour_color_pk, contour_width_sl,
            colormap_dd, prefer_horiz_sl, use_mask_clr, smart_filter_cb,
            emoji_exclude_cb, font_dd
        ]
        gen_btn.click(fn=generate_wordcloud, inputs=inputs, outputs=output_img)
        clear_btn.click(lambda: None, None, output_img)

    return demo

if __name__ == '__main__':
    build_ui().launch(server_name='0.0.0.0', server_port=7850)
