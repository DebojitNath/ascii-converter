# ⚡ ASCII Art Studio

> A fast, interactive web and CLI application to convert images into retro & cyberpunk ASCII art with real-time controls, multiple color themes, CRT scanline effects, and multi-format exports.

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Vercel-00f0ff?style=for-the-badge&logo=vercel&logoColor=white)](https://ascii-converter-plum.vercel.app/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)

🌐 **Live Website**: [https://ascii-converter-plum.vercel.app/](https://ascii-converter-plum.vercel.app/)

---

## 🚀 Features

- **Real-time Web Studio**: Upload or drag-and-drop any image to instantly generate ASCII art.
- **Multiple Color Themes**: Matrix Green, Cyberpunk Cyan, Amber Terminal, True Color, Grayscale, Inverted, and more.
- **Adjustable Parameters**: Width resolution, contrast, brightness, aspect ratio correction, and character sets.
- **CRT & Scanline Effects**: Toggle authentic vintage terminal scanlines and glows.
- **Export Options**: Copy text to clipboard, download `.txt`, or export high-resolution `.png` / `.svg`.
- **Python CLI Tools**: Includes standalone command-line scripts for terminal conversions.

---

## 🛠️ Tech Stack

- **Frontend**: HTML5, Vanilla CSS3 (Custom Cyberpunk Theme), Vanilla JavaScript, HTML5 Canvas API
- **CLI Tools**: Python 3, Pillow
- **Deployment**: Vercel

---

## 📦 Local Setup

Simply open [`index.html`](file:///c:/Users/deboj/Desktop/Project/ascii-converter/index.html) in any modern browser or run a local server:

```bash
# Using serve
npx serve .

# Or using Python's built-in server
python -m http.server 3000
```

---

## 🌐 Deploy to Vercel

```bash
npx vercel --prod
```
