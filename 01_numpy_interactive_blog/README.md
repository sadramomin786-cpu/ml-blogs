# NumPy Lab — Interactive Learning Blog

A beginner-friendly, interactive blog about NumPy arrays and numerical computing in Python. It includes a responsive learning page, a browser-based array-operation preview, copyable equivalent Python/NumPy snippets, and an eight-question randomized quiz game.

## How to run

### Option 1: Open directly
1. Extract the ZIP file.
2. Open `index.html` in a current browser (Chrome, Edge, Firefox, or Safari).

### Option 2: Run a local server (recommended)
From this folder, run:

```bash
python -m http.server 8000
```

Then open `http://localhost:8000`.

No build step, API key, account, or dependency installation is required. The page is static and can be hosted on Netlify or GitHub Pages by uploading the contents of this folder.

## Features

- Responsive layout for desktop and mobile
- Core concepts: `ndarray`, vectorized arithmetic, indexing/slicing, and summaries
- Interactive array playground with input validation and eight operations
- Live result summary and visual bars
- Equivalent Python/NumPy code with a copy button
- Eight-question quiz with shuffled question order and shuffled choices, score, explanations, and restart
- Keyboard-accessible controls and reduced-motion support

## Accuracy note

The array playground previews operations using JavaScript in the browser so the page works without a Python runtime. It shows the equivalent NumPy code that a learner can run in Python after installing NumPy. It is an educational demonstration rather than a Python interpreter.

## Suggested submission description

**Title:** NumPy Lab: An Interactive Blog for Learning Numerical Computing in Python

**Objective:** To explain the fundamentals of NumPy arrays and common array operations through concise examples and interactive practice.

**Conclusion:** This interactive blog introduces NumPy arrays, vectorized operations, indexing, and summary functions. The playground lets learners experiment with numerical inputs, while the quiz reinforces the core concepts through immediate feedback. The project demonstrates how interactive web content can support practical programming education.

## Files

- `index.html` — content and layout
- `styles.css` — visual design and responsive styling
- `script.js` — interactive array preview, quiz logic, and navigation
