(function () {
  'use strict';

  var form = document.getElementById('exercise-form');
  var key = 'statistics-exercises-v3';
  var firstAnswers = Object.create(null);
  var storage = false;
  var stored = {};

  function validChoice(value) {
    return typeof value === 'number' && Number.isInteger(value) && value >= 0 && value <= 3;
  }

  try {
    localStorage.setItem(key + '-probe', '1');
    localStorage.removeItem(key + '-probe');
    storage = true;
    var raw = JSON.parse(localStorage.getItem(key) || '{}');
    if (raw && typeof raw === 'object' && !Array.isArray(raw)) stored = raw;
  } catch (error) {}

  // Earlier versions did not record the first answer, so this grading policy
  // starts a new round instead of guessing whether an old answer was corrected.
  form.querySelectorAll('input[type=radio]').forEach(function (input) {
    input.checked = false;
  });
  Object.keys(stored).forEach(function (name) {
    var item = stored[name];
    var card = document.getElementById(name);
    if (!item || typeof item !== 'object' || !card || !form.contains(card)) return;
    if (card.getAttribute('data-version') !== item.version) return;
    if (!validChoice(item.choice) || !validChoice(item.firstChoice)) return;
    var input = card.querySelector('input[value="' + item.choice + '"]');
    if (!input) return;
    input.checked = true;
    firstAnswers[name] = item.firstChoice;
  });

  function percentage(correct, attempted) {
    return attempted ? Math.round(correct * 1000 / attempted) / 10 : null;
  }

  function update() {
    var cards = form.querySelectorAll('.question');
    var attempted = 0;
    var correct = 0;
    var state = {};
    var topicCounts = Object.create(null);

    cards.forEach(function (card) {
      var selected = card.querySelector('input[type=radio]:checked');
      var note = card.querySelector('.attempt-note');
      var topicId = card.closest('.topic').id;
      if (!topicCounts[topicId]) topicCounts[topicId] = {correct: 0, attempted: 0};
      if (!selected || !Object.prototype.hasOwnProperty.call(firstAnswers, card.id)) {
        note.hidden = true;
        return;
      }

      var firstChoice = firstAnswers[card.id];
      var firstInput = card.querySelector('input[value="' + firstChoice + '"]');
      var firstCorrect = firstInput.getAttribute('data-correct') === 'true';
      attempted++;
      topicCounts[topicId].attempted++;
      if (firstCorrect) {
        correct++;
        topicCounts[topicId].correct++;
      }
      note.hidden = false;
      note.textContent = firstCorrect
        ? 'התשובה הראשונה הייתה נכונה ונחשבת באחוז ההצלחה.'
        : 'התשובה הראשונה הייתה שגויה. אפשר לתקן ללמידה, אך הניקוד ישתנה רק לאחר איפוס וסבב חדש.';
      state[card.id] = {
        choice: Number(selected.value),
        firstChoice: firstChoice,
        version: card.getAttribute('data-version')
      };
    });

    var rate = percentage(correct, attempted);
    var score = document.getElementById('score');
    score.textContent = attempted
      ? 'הצלחה: ' + rate + '% · נכון בניסיון הראשון: ' + correct + ' מתוך ' + attempted
      : 'אחוז הצלחה: טרם נענו שאלות';
    score.dataset.correct = String(correct);
    score.dataset.attempted = String(attempted);
    score.dataset.percentage = rate === null ? '' : String(rate);

    document.querySelectorAll('.topic').forEach(function (section) {
      var counts = topicCounts[section.id] || {correct: 0, attempted: 0};
      var topicRate = percentage(counts.correct, counts.attempted);
      section.querySelector('.topic-score').textContent = counts.attempted
        ? 'נענו: ' + counts.attempted + ' · נכון בניסיון הראשון: ' + counts.correct + ' · הצלחה: ' + topicRate + '%'
        : '';
    });

    if (storage) {
      try { localStorage.setItem(key, JSON.stringify(state)); }
      catch (error) { storage = false; }
    }
    document.getElementById('storage-note').textContent =
      'נענו: ' + attempted + ' מתוך ' + cards.length + ' · ' +
      (storage ? 'הניסיון הראשון נשמר בדפדפן' : 'השמירה תקפה לפתיחה הנוכחית');
  }

  form.addEventListener('change', function (event) {
    var input = event.target;
    if (!input.matches('input[type=radio]')) return;
    if (!Object.prototype.hasOwnProperty.call(firstAnswers, input.name)) {
      firstAnswers[input.name] = Number(input.value);
    }
    update();
  });

  form.addEventListener('reset', function () {
    firstAnswers = Object.create(null);
    try { localStorage.removeItem(key); } catch (error) {}
    document.querySelectorAll('.explanation[open]').forEach(function (element) {
      element.open = false;
    });
    setTimeout(update, 0);
  });

  document.getElementById('progress').hidden = false;
  update();
})();
