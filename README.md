# WordCloud Generator

A web-based word cloud generator built with Gradio and Python. Upload text files and generate beautiful, customizable word clouds with advanced filtering options.

**Public repository** Â· Python Â· Gradio Â· [CI workflow](.github/workflows/build-push-ghcr.yml) Â· [MIT licence](LICENSE)

## About this project

I build and maintain this primarily for my own use, with substantial help from AI. I share it in the hope it may be useful to others; feedback is welcome.

## Contents

- [About this project](#about-this-project)
- [Features](#features)
- [Requirements](#requirements)
- [Quick Start with Docker](#quick-start-with-docker)
- [Local Installation](#local-installation)
- [Usage](#usage)
- [Advanced Features](#advanced-features)
- [Configuration Options](#configuration-options)
- [Example Use Cases](#example-use-cases)
- [Technical Details](#technical-details)
- [Release process](docs/release-process.md)
- [Troubleshooting](#troubleshooting)
- [License](#license)
- [Credits](#credits)

## Features

- **Custom Masks:** Use images as masks to shape your word clouds
- **Color Mapping:** Apply mask colors or use matplotlib colormaps
- **Smart Filtering:** Intelligent text preprocessing using spaCy NLP
- **Custom Fonts:** Support for custom TrueType fonts
- **Emoji Handling:** Option to include or exclude emojis
- **Flexible Configuration:** Adjust size, colors, word count, and layout

## Requirements

- Docker (recommended) or Python 3.10+
- Port 7850 available

## Quick Start with Docker

### Build the container:
```bash
git clone https://github.com/DoubtfulTurnip/wordcloud-generator.git
cd wordcloud-generator
docker build -t wordcloud-generator .
```

### Run the container:
```bash
docker run -p 7850:7850 wordcloud-generator
```

Access the UI at: http://localhost:7850

## Local Installation

### Install dependencies:
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### Run the application:
```bash
python app.py
```

## Usage

1. **Upload Text File:** Select a `.txt` file containing the text for your word cloud
2. **Optional Mask Image:** Upload an image to shape your word cloud
3. **Configure Options:**
   - Adjust dimensions (width/height)
   - Set maximum word count
   - Exclude specific words (comma-separated)
   - Choose background and contour colors
   - Select colormap (or use mask colors)
   - Enable smart filtering for better results
4. **Generate:** Click the Generate button to create your word cloud
5. **Download:** Right-click the output image to save

## Advanced Features

### Smart Junk Filter
When enabled, uses spaCy NLP to:
- Remove timestamps, URLs, and metadata
- Filter out non-content words (stop words, punctuation)
- Lemmatize words for better grouping
- Exclude hex strings, filenames, and technical artifacts
- Keep only nouns, verbs, adjectives, and adverbs

### Custom Fonts
Place `.ttf` font files in the `fonts/` directory and they will appear in the Font dropdown.

### Mask Colors
Enable "Use Mask Colors" to extract colors from your mask image and apply them to the word cloud text.

## Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| Width | Output image width in pixels | 800 |
| Height | Output image height in pixels | 600 |
| Max Words | Maximum number of words to display | 1000 |
| Background Color | Canvas background color | White |
| Contour Color | Border color around mask | Black |
| Contour Width | Border thickness | 1 |
| Colormap | Color scheme for words | viridis |
| Prefer Horizontal | Ratio of horizontal text (0.0-1.0) | 0.9 |
| Exclude Emojis | Remove emoji characters | True |

## Example Use Cases

- **Chat Log Analysis:** Generate word clouds from messaging exports
- **Document Summarization:** Visualize key themes in large texts
- **Social Media Content:** Analyze trending words from posts
- **Security Logs:** Identify common patterns in log files
- **Meeting Notes:** Highlight frequently discussed topics

## Technical Details

### Dependencies
- **Gradio:** Web UI framework
- **WordCloud:** Word cloud generation library
- **Pillow:** Image processing
- **spaCy:** Natural language processing (optional but recommended)
- **SciPy:** Advanced image processing for mask edges
- **NumPy:** Numerical operations
- **Matplotlib:** Colormap support

### Port Configuration
Default port is 7850. To change:
```python
# In app.py, modify the last line:
build_ui().launch(server_name='0.0.0.0', server_port=YOUR_PORT)
```

### Docker Details
- Base image: `python:3.10-slim`
- Installs build tools for SciPy and WordCloud compilation
- Downloads spaCy English model during build
- Exposes port 7850

## Troubleshooting

**Issue:** Smart Filter not available
- **Solution:** The spaCy model isn't installed. Run: `python -m spacy download en_core_web_sm`

**Issue:** Font not appearing in dropdown
- **Solution:** Ensure `.ttf` files are in the `fonts/` directory and restart the app

**Issue:** Out of memory with large text files
- **Solution:** Reduce max words or chunk size in the code (currently processes 200KB chunks)

**Issue:** Gradio interface not accessible
- **Solution:** Check that port 7850 is not in use: `lsof -i :7850` (Linux/Mac) or `netstat -ano | findstr :7850` (Windows)

## License

The original project code and container packaging are available under the [MIT License](LICENSE). Third-party dependencies, model data and separately obtained fonts retain their own licence terms. The credits below identify the upstream libraries.

## Credits

Built with:
- [WordCloud](https://github.com/amueller/word_cloud) by Andreas Mueller
- [Gradio](https://gradio.app/) for the web interface
- [spaCy](https://spacy.io/) for NLP capabilities
