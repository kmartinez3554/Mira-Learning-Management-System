(() => {
  const form = document.getElementById('quiz-form');
  if (!form) {
    return;
  }

  const saveUrl = form.dataset.saveUrl;
  const status = document.getElementById('save-status');
  const csrfToken = form.querySelector('[name=csrfmiddlewaretoken]').value;
  let timer;
  let saving = false;
  let queued = false;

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
        body: new FormData(form),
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

  const dueAt = form.dataset.dueAt;
  const remaining = dueAt ? new Date(dueAt).getTime() - Date.now() : 0;
  if (remaining > 0 && remaining < 2147483647) {
    setTimeout(() => form.requestSubmit(), remaining);
  }
})();
