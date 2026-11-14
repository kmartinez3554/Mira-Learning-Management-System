(() => {
  const form = document.getElementById('quiz-question-form');
  if (!form) {
    return;
  }

  const saveUrl = form.dataset.saveUrl;
  const questionId = form.dataset.questionId;
  const status = document.getElementById('save-status');
  const actionField = form.querySelector('input[name=action]');
  const csrfToken = form.querySelector('[name=csrfmiddlewaretoken]').value;
  let timer;
  let saving = false;
  let queued = false;

  function payload() {
    const data = new FormData(form);
    data.set('question_id', questionId);
    return data;
  }

  async function save() {
    if (saving) {
      queued = true;
      return;
    }
    saving = true;
    queued = false;
    status.textContent = 'Saving…';
    try {
      const response = await fetch(saveUrl, {
        method: 'POST',
        headers: {
          'X-CSRFToken': csrfToken,
          'X-Requested-With': 'XMLHttpRequest',
        },
        body: payload(),
      });
      const data = await response.json();
      if (data.submitted) {
        window.location.reload();
        return;
      }
      status.textContent = data.saved ? 'Saved' : 'Not saved';
    } catch (error) {
      status.textContent = 'Unable to save';
    } finally {
      saving = false;
      if (queued) {
        save();
      }
    }
  }

  function schedule(delay) {
    clearTimeout(timer);
    status.textContent = 'Saving…';
    timer = setTimeout(save, delay);
  }

  form.addEventListener('input', () => schedule(500));
  form.addEventListener('change', () => schedule(200));

  const heartbeat = new FormData();
  heartbeat.set('csrfmiddlewaretoken', csrfToken);
  heartbeat.set('question_id', questionId);

  function ping() {
    navigator.sendBeacon(saveUrl, heartbeat);
  }

  setInterval(ping, 20000);
  window.addEventListener('pagehide', ping);
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'hidden') {
      ping();
    }
  });

  const dueAt = form.dataset.dueAt;
  const remaining = dueAt ? new Date(dueAt).getTime() - Date.now() : 0;
  if (remaining > 0 && remaining < 2147483647) {
    setTimeout(() => {
      if (actionField) {
        actionField.value = 'submit';
      }
      form.requestSubmit();
    }, remaining);
  }
})();
