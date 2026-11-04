(function() {
  'use strict';

  var storageKey = 'hanxiao-blog-language';
  function supported(value) {
    return value === 'en' || value === 'zh' ? value : null;
  }

  var saved;
  try { saved = supported(window.localStorage.getItem(storageKey)); } catch (error) {}
  // The first visit is always English; the browser's own language is irrelevant.
  var language = supported(new URL(window.location.href).searchParams.get('lang')) || saved || 'en';

  function applyLanguage(next, remember) {
    language = next;
    document.documentElement.lang = next === 'zh' ? 'zh-CN' : 'en';
    document.documentElement.setAttribute('data-blog-language', next);
    window.BlogLanguage.language = next;

    document.querySelectorAll('[data-en][data-zh]').forEach(function(element) {
      var value = element.getAttribute('data-' + next);
      var attribute = element.getAttribute('data-translate-attr');
      if (attribute) element.setAttribute(attribute, value);
      else element.textContent = value;
    });

    document.querySelectorAll('[data-set-language]').forEach(function(button) {
      button.setAttribute('aria-pressed', button.getAttribute('data-set-language') === next ? 'true' : 'false');
    });

    document.querySelectorAll('a[data-blog-link]').forEach(function(link) {
      var destination = new URL(link.getAttribute('href'), window.location.href);
      destination.searchParams.set('lang', next);
      link.setAttribute('href', destination.pathname + destination.search + destination.hash);
    });

    if (remember) {
      try { window.localStorage.setItem(storageKey, next); } catch (error) {}
      // Keep the choice in the address too, including when storage is unavailable.
      var address = new URL(window.location.href);
      address.searchParams.set('lang', next);
      window.history.replaceState(null, '', address.pathname + address.search + address.hash);
    }
    document.dispatchEvent(new CustomEvent('bloglanguagechange', { detail: { language: next } }));
  }

  function initialize() {
    document.querySelectorAll('[data-set-language]').forEach(function(button) {
      button.addEventListener('click', function() {
        applyLanguage(button.getAttribute('data-set-language'), true);
      });
    });
    applyLanguage(language, false);
  }

  window.BlogLanguage = { language: language };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initialize);
  else initialize();
})();
