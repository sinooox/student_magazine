document.addEventListener('DOMContentLoaded', function () {
  let confirmationShown = false;

  document.querySelectorAll('button[data-confirm], a[data-confirm]').forEach(function (el) {
    el.addEventListener('click', function (e) {
      if (confirmationShown) return;

      const msg = el.getAttribute('data-confirm');
      if (!msg) return;

      if (!confirm(msg)) {
        e.preventDefault();
        confirmationShown = false;
      } else {
        confirmationShown = true;
      }
    });
  });

  document.querySelectorAll('form').forEach(function (form) {
    form.addEventListener('submit', function (e) {
      if (confirmationShown) return;

      const btn = form.querySelector('button[type="submit"][data-confirm]');
      if (btn) {
        const msg = btn.getAttribute('data-confirm');
        if (msg && !confirm(msg)) {
          e.preventDefault();
          confirmationShown = false;
        } else {
          confirmationShown = true;
        }
      }
    });
  });

  window.addEventListener('beforeunload', function() {
    confirmationShown = false;
  });
});