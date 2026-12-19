(function() {
  this.util = {
    hasField: function(obj, field, values) {
      var ovs;
      if (obj[field]) {
        ovs = obj[field];
        if (typeof ovs === 'string') {
          ovs = ovs.split(',');
        }
        if (!Array.isArray(values)) {
          values = [values];
        }
        return !values.every(function(v) {
          return ovs.indexOf(v) < 0;
        });
      }
      return false;
    },
    showPubs: function(field, values) {
      if (!Array.isArray(values)) {
        values = [values];
      }
      return $('.paper').each(function(x, i) {
        var d;
        d = $(this).data();
        if (util.hasField(d, field, values)) {
          return $(this).show();
        } else {
          return $(this).hide();
        }
      });
    },
    showAllPubs: function() {
      return $('.paper').each(function(x, i) {
        return $(this).show();
      });
    }
  };

  function markCurrentNavigation() {
    var currentPage = window.location.pathname.split('/').pop() || 'index.html';
    var navigationLinks = document.querySelectorAll('#site-navigation a');

    Array.prototype.forEach.call(navigationLinks, function(link) {
      if (link.getAttribute('href') === currentPage) {
        link.setAttribute('aria-current', 'page');
        if (link.parentElement) {
          link.parentElement.classList.add('active');
        }
      }
    });
  }

  function addNavigationFallback() {
    var hasBootstrapCollapse = window.jQuery &&
      window.jQuery.fn &&
      typeof window.jQuery.fn.collapse === 'function';

    if (hasBootstrapCollapse) {
      return;
    }

    var toggle = document.querySelector('[data-target="#site-navigation"]');
    var navigation = document.getElementById('site-navigation');

    if (!toggle || !navigation) {
      return;
    }

    toggle.addEventListener('click', function() {
      var isOpen = navigation.classList.toggle('in');
      toggle.classList.toggle('collapsed', !isOpen);
      toggle.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
    });
  }

  function addMediaLightbox() {
    var triggers = document.querySelectorAll('.news-media[data-video]');
    if (!triggers.length || typeof HTMLDialogElement === 'undefined') {
      return;
    }

    var dialog = document.createElement('dialog');
    dialog.className = 'media-lightbox';
    dialog.innerHTML = '<video autoplay muted loop playsinline controls></video>' +
      '<button type="button" class="media-lightbox-close" aria-label="Close">&times;</button>';
    document.body.appendChild(dialog);
    var video = dialog.querySelector('video');

    function close() {
      dialog.close();
    }

    dialog.querySelector('.media-lightbox-close').addEventListener('click', close);
    dialog.addEventListener('click', function(event) {
      if (event.target === dialog) {
        close();
      }
    });
    dialog.addEventListener('close', function() {
      video.pause();
      video.removeAttribute('src');
      video.load();
    });

    Array.prototype.forEach.call(triggers, function(trigger) {
      trigger.addEventListener('click', function() {
        video.src = trigger.getAttribute('data-video');
        dialog.showModal();
        video.play().catch(function() {});
      });
    });
  }

  function initializeSite() {
    markCurrentNavigation();
    addNavigationFallback();
    addMediaLightbox();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initializeSite);
  } else {
    initializeSite();
  }
}).call(this);
