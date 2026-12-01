'use strict';

(() => {
  const $ = (id) => document.getElementById(id);
  const arrayInput = $('arrayInput');
  const operationSelect = $('operationSelect');
  const scalarInput = $('scalarInput');
  const scalarWrap = $('scalarWrap');
  const arrayError = $('arrayError');
  const arrayCount = $('arrayCount');
  const arrayResult = $('arrayResult');
  const resultBars = $('resultBars');
  const pythonCode = $('pythonCode');
  const copyCodeButton = $('copyCode');
  const copyStatus = $('copyStatus');
  let lastCode = '';

  const DEFAULTS = { values: '3, 7, 2, 9, 5', operation: 'add', scalar: '2' };

  function parseValues() {
    const raw = arrayInput.value.trim();
    if (!raw) return { ok: false, message: 'Please enter at least one number.' };
    const pieces = raw.split(',').map((piece) => piece.trim());
    if (pieces.some((piece) => piece === '')) return { ok: false, message: 'Separate each number with a comma. Empty values are not allowed.' };
    if (pieces.length > 12) return { ok: false, message: 'Use 12 numbers or fewer for this demo.' };
    const values = pieces.map(Number);
    if (values.some((value) => !Number.isFinite(value))) return { ok: false, message: 'Every item must be a valid finite number.' };
    if (values.some((value) => Math.abs(value) > 1e9)) return { ok: false, message: 'For this demo, keep each number between -1,000,000,000 and 1,000,000,000.' };
    return { ok: true, values };
  }

  function fmt(value) {
    if (!Number.isFinite(value)) return 'not finite';
    const rounded = Math.abs(value) < 1e-10 ? 0 : Number(value.toFixed(4));
    return String(rounded);
  }

  function pyFloat(value) {
    const formatted = fmt(value);
    return Number.isInteger(Number(formatted)) ? formatted : formatted;
  }

  function pythonArray(values) {
    return `[${values.map(pyFloat).join(', ')}]`;
  }

  function getOperation(values, op, scalar) {
    switch (op) {
      case 'add': return { result: values.map((v) => v + scalar), expression: `result = arr + ${pyFloat(scalar)}`, title: 'ndarray · element-wise' };
      case 'multiply': return { result: values.map((v) => v * scalar), expression: `result = arr * ${pyFloat(scalar)}`, title: 'ndarray · element-wise' };
      case 'square': return { result: values.map((v) => v * v), expression: 'result = arr ** 2', title: 'ndarray · element-wise' };
      case 'sum': return { result: [values.reduce((a, b) => a + b, 0)], expression: 'result = arr.sum()', title: 'scalar · sum' };
      case 'mean': return { result: [values.reduce((a, b) => a + b, 0) / values.length], expression: 'result = arr.mean()', title: 'scalar · mean' };
      case 'max': return { result: [Math.max(...values)], expression: 'result = arr.max()', title: 'scalar · maximum' };
      case 'min': return { result: [Math.min(...values)], expression: 'result = arr.min()', title: 'scalar · minimum' };
      case 'sort': return { result: [...values].sort((a, b) => a - b), expression: 'result = np.sort(arr)', title: 'ndarray · sorted' };
      default: return { result: [...values], expression: 'result = arr.copy()', title: 'ndarray · 1D' };
    }
  }

  function renderBars(values) {
    resultBars.replaceChildren();
    if (!values.length) return;
    const maxAbs = Math.max(1, ...values.map((v) => Math.abs(v)));
    values.forEach((value, index) => {
      const item = document.createElement('div');
      item.className = 'bar-item';
      item.setAttribute('aria-label', `Value ${fmt(value)} at result position ${index}`);
      const label = document.createElement('span');
      label.className = 'bar-value';
      label.textContent = fmt(value);
      const bar = document.createElement('span');
      bar.className = 'bar-fill';
      bar.style.height = `${Math.max(5, Math.abs(value) / maxAbs * 44)}px`;
      bar.title = `Value: ${fmt(value)}`;
      if (value < 0) bar.style.background = 'linear-gradient(180deg,#ffb39d,#d96c65)';
      item.append(label, bar);
      resultBars.append(item);
    });
  }

  function updatePlayground() {
    const parsed = parseValues();
    const op = operationSelect.value;
    scalarWrap.hidden = !['add', 'multiply'].includes(op);
    arrayError.hidden = true;
    arrayInput.removeAttribute('aria-invalid');
    copyStatus.textContent = '';
    if (!parsed.ok) {
      arrayError.textContent = parsed.message;
      arrayError.hidden = false;
      arrayInput.setAttribute('aria-invalid', 'true');
      arrayCount.textContent = 'invalid input';
      arrayResult.textContent = '—';
      resultBars.replaceChildren();
      $('outputType').textContent = 'waiting for valid input';
      $('statLength').textContent = '—';
      $('statSum').textContent = '—';
      $('statMean').textContent = '—';
      pythonCode.textContent = '# Correct the input above to run NumPy preview.';
      lastCode = pythonCode.textContent;
      return;
    }
    const values = parsed.values;
    arrayCount.textContent = `${values.length} ${values.length === 1 ? 'value' : 'values'}`;
    let scalar = Number(scalarInput.value);
    if (['add', 'multiply'].includes(op) && (scalarInput.value.trim() === '' || !Number.isFinite(scalar) || Math.abs(scalar) > 1e9)) {
      arrayError.textContent = 'Enter a scalar between -1,000,000,000 and 1,000,000,000.';
      arrayError.hidden = false;
      scalarInput.setAttribute('aria-invalid', 'true');
      arrayResult.textContent = '—';
      resultBars.replaceChildren();
      $('statLength').textContent = '—'; $('statSum').textContent = '—'; $('statMean').textContent = '—';
      pythonCode.textContent = '# Enter a valid scalar value to continue.';
      lastCode = pythonCode.textContent;
      return;
    }
    scalarInput.removeAttribute('aria-invalid');
    const { result, expression, title } = getOperation(values, op, scalar);
    const output = result.map(fmt);
    arrayResult.textContent = `[${output.join(', ')}]`;
    $('outputType').textContent = title;
    const sum = result.reduce((total, value) => total + value, 0);
    $('statLength').textContent = String(result.length);
    $('statSum').textContent = fmt(sum);
    $('statMean').textContent = fmt(sum / result.length);
    renderBars(result);
    const arrayLiteral = pythonArray(values);
    lastCode = `import numpy as np\n\narr = np.array(${arrayLiteral})\n${expression}\nprint(result)`;
    pythonCode.textContent = lastCode;
  }

  $('runArray').addEventListener('click', updatePlayground);
  arrayInput.addEventListener('input', updatePlayground);
  operationSelect.addEventListener('change', updatePlayground);
  scalarInput.addEventListener('input', () => { scalarInput.removeAttribute('aria-invalid'); updatePlayground(); });
  $('resetPlayground').addEventListener('click', () => {
    arrayInput.value = DEFAULTS.values;
    operationSelect.value = DEFAULTS.operation;
    scalarInput.value = DEFAULTS.scalar;
    scalarInput.removeAttribute('aria-invalid');
    updatePlayground();
  });
  copyCodeButton.addEventListener('click', async () => {
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(lastCode);
      } else {
        const textarea = document.createElement('textarea');
        textarea.value = lastCode;
        textarea.setAttribute('readonly', '');
        textarea.style.position = 'absolute';
        textarea.style.left = '-9999px';
        document.body.append(textarea);
        textarea.select();
        const copied = document.execCommand('copy');
        textarea.remove();
        if (!copied) throw new Error('Copy not available');
      }
      copyStatus.textContent = 'Code copied.';
    } catch (_error) {
      copyStatus.textContent = 'Copy is blocked by this browser. Select the code and copy it manually.';
    }
  });

  const QUESTIONS = [
    { category: 'THE BASICS', prompt: 'What does `np.array()` create?', options: ['A NumPy array', 'A web page', 'A Python function only', 'A database'], answer: 0, explain: '`np.array()` creates a NumPy ndarray from input values such as a list.' },
    { category: 'ARRAY MATH', prompt: 'For `arr = np.array([2, 4, 6])`, what is `arr * 2`?', options: ['[2, 4, 6, 2, 4, 6]', '[4, 8, 12]', '[2, 8, 18]', 'An error every time'], answer: 1, explain: 'NumPy multiplies every array element by 2: [4, 8, 12].' },
    { category: 'INDEXING', prompt: 'What is the first index in a Python / NumPy array?', options: ['1', '-1', '0', 'It depends on the number of items'], answer: 2, explain: 'Indexing starts at 0, so arr[0] selects the first item.' },
    { category: 'QUICK STATS', prompt: 'Which expression calculates the average of an array?', options: ['arr.total()', 'np.average_size(arr)', 'arr.mean()', 'arr.middle()'], answer: 2, explain: '`arr.mean()` returns the arithmetic mean of the array values.' },
    { category: 'SHAPES', prompt: 'What does `arr.shape` tell you?', options: ['The array dimensions / size along each axis', 'The largest value only', 'The file name', 'The data type only'], answer: 0, explain: '`shape` reports the length along each dimension, for example (2, 3).' },
    { category: 'SLICING', prompt: 'For `arr = np.array([10, 20, 30, 40])`, what is `arr[1:3]`?', options: ['[10, 20, 30]', '[20, 30]', '[30, 40]', '[20, 30, 40]'], answer: 1, explain: 'Slices include the start index and exclude the stop index: positions 1 and 2.' },
    { category: 'ARRAY TOOLS', prompt: 'Which NumPy function sorts values into ascending order?', options: ['np.lineup()', 'np.sort()', 'np.order_by()', 'np.arrange()'], answer: 1, explain: '`np.sort(arr)` returns a sorted copy of the array.' },
    { category: 'WHY NUMPY?', prompt: 'What is one key benefit of NumPy arrays?', options: ['They replace every Python data type', 'They work only with text', 'They make numerical operations concise and efficient', 'They automatically fix bad data'], answer: 2, explain: 'NumPy provides compact array operations and optimized numerical tools.' }
  ];

  let questionOrder = [];
  let questionIndex = 0;
  let score = 0;
  let answered = false;

  function shuffledCopy(items) {
    const copy = [...items];
    for (let i = copy.length - 1; i > 0; i -= 1) {
      const j = Math.floor(Math.random() * (i + 1));
      [copy[i], copy[j]] = [copy[j], copy[i]];
    }
    return copy;
  }

  function setQuizProgress() {
    $('quizCount').textContent = questionIndex >= questionOrder.length ? `ROUND COMPLETE · ${questionOrder.length} QUESTIONS` : `QUESTION ${questionIndex + 1} / ${questionOrder.length}`;
    $('quizProgress').style.width = `${Math.min(100, (questionIndex / questionOrder.length) * 100)}%`;
  }

  function startQuiz() {
    questionOrder = shuffledCopy(QUESTIONS).map((question) => {
      const options = shuffledCopy(question.options.map((text, index) => ({ text, correct: index === question.answer })));
      return { ...question, shuffledOptions: options };
    });
    questionIndex = 0;
    score = 0;
    answered = false;
    $('quizPlayView').hidden = false;
    $('quizResultView').hidden = true;
    renderQuestion();
  }

  function renderQuestion() {
    const question = questionOrder[questionIndex];
    answered = false;
    $('questionKicker').textContent = question.category;
    $('questionText').textContent = question.prompt;
    $('quizFeedback').textContent = '';
    $('quizFeedback').className = 'quiz-feedback';
    $('quizNext').disabled = true;
    $('quizNext').innerHTML = 'Choose an answer <span aria-hidden="true">→</span>';
    const answerList = $('answerList');
    answerList.replaceChildren();
    question.shuffledOptions.forEach((option, index) => {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'answer-option';
      const letter = document.createElement('span');
      letter.className = 'answer-letter';
      letter.textContent = String.fromCharCode(65 + index);
      const answerText = document.createElement('span');
      answerText.textContent = option.text;
      const end = document.createElement('span');
      end.className = 'answer-end';
      end.setAttribute('aria-hidden', 'true');
      end.textContent = '↗';
      button.append(letter, answerText, end);
      button.addEventListener('click', () => chooseAnswer(index));
      answerList.append(button);
    });
    setQuizProgress();
  }

  function chooseAnswer(selectedIndex) {
    if (answered) return;
    answered = true;
    const question = questionOrder[questionIndex];
    const selected = question.shuffledOptions[selectedIndex];
    const buttons = [...$('answerList').querySelectorAll('.answer-option')];
    buttons.forEach((button, index) => {
      button.disabled = true;
      if (question.shuffledOptions[index].correct) button.classList.add('correct');
      if (index === selectedIndex && !selected.correct) button.classList.add('wrong');
    });
    if (selected.correct) {
      score += 1;
      $('quizFeedback').textContent = `Correct! ${question.explain}`;
      $('quizFeedback').classList.add('feedback-correct');
    } else {
      $('quizFeedback').textContent = `Not quite. ${question.explain}`;
      $('quizFeedback').classList.add('feedback-wrong');
    }
    $('quizNext').disabled = false;
    $('quizNext').innerHTML = questionIndex === questionOrder.length - 1 ? 'See my result <span aria-hidden="true">→</span>' : 'Next question <span aria-hidden="true">→</span>';
  }

  function finishQuiz() {
    $('quizPlayView').hidden = true;
    $('quizResultView').hidden = false;
    $('quizProgress').style.width = '100%';
    $('quizCount').textContent = `ROUND COMPLETE · ${questionOrder.length} QUESTIONS`;
    $('finalScore').textContent = `${score} / ${questionOrder.length}`;
    let title = 'Good start, Array Ranger!';
    let message = 'Review the concepts above and play another round to practice.';
    let medal = '✦';
    if (score === questionOrder.length) {
      title = 'Perfect array energy!';
      message = 'You got every question right. You have a strong handle on these NumPy basics.';
      medal = '🏆';
    } else if (score >= 6) {
      title = 'Great work, Array Ranger!';
      message = 'You know your NumPy essentials. One more round can help lock them in.';
      medal = '✦';
    } else if (score >= 4) {
      title = 'You are building momentum!';
      message = 'You have the foundations. Review the explanations and give it another go.';
      medal = '↗';
    }
    $('finalTitle').textContent = title;
    $('finalMessage').textContent = message;
    $('resultMedal').textContent = medal;
  }

  $('quizNext').addEventListener('click', () => {
    if (!answered) return;
    questionIndex += 1;
    if (questionIndex >= questionOrder.length) finishQuiz();
    else renderQuestion();
  });
  $('restartQuiz').addEventListener('click', startQuiz);

  const menuToggle = $('menuToggle');
  const nav = document.querySelector('.main-nav');
  menuToggle.addEventListener('click', () => {
    const open = nav.classList.toggle('open');
    menuToggle.setAttribute('aria-expanded', String(open));
    menuToggle.setAttribute('aria-label', open ? 'Close navigation' : 'Open navigation');
    menuToggle.textContent = open ? '×' : '☰';
  });
  nav.querySelectorAll('a').forEach((link) => link.addEventListener('click', () => {
    nav.classList.remove('open');
    menuToggle.setAttribute('aria-expanded', 'false');
    menuToggle.setAttribute('aria-label', 'Open navigation');
    menuToggle.textContent = '☰';
  }));

  updatePlayground();
  startQuiz();
})();
