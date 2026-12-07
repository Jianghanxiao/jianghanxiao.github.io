(function() {
  'use strict';

  var viewport = document.getElementById('reader-viewport');
  var content = document.getElementById('reading-content');
  var zoom = document.getElementById('reader-zoom');
  var tip = document.getElementById('reader-tip');
  var progress = document.getElementById('reading-progress-bar');
  var percent = document.getElementById('reading-percent');

  if (!viewport || !content) return;

  var readerCopy = {
    en: {
      enlarge: 'Larger text ＋',
      fit: 'Fit to screen −',
      tip: 'Take your time. This is an English translation of the original Chinese essay.',
      enlarged: 'Larger text is on. Choose “Fit to screen” to return to the original size.'
    },
    zh: {
      enlarge: '放大阅读 ＋',
      fit: '适合屏幕 −',
      tip: '按自己的节奏往下读。手机上可以用双指缩放，也可以打开原图。',
      enlarged: '已放大，可在长图内左右滑动。点击「适合屏幕」可恢复。'
    }
  };

  // Text-based Chinese essays use the same text zoom as English.
  if (content.querySelector('.post-prose[data-language="zh"]')) {
    readerCopy.zh.tip = '按自己的节奏往下读。可以使用阅读工具放大字号。';
    readerCopy.zh.enlarged = '已放大文字。点击「适合屏幕」可恢复。';
  }

  function updateReaderCopy() {
    var language = document.documentElement.getAttribute('data-blog-language') === 'zh' ? 'zh' : 'en';
    var copy = readerCopy[language];
    var enlarged = viewport.classList.contains('is-enlarged');
    zoom.textContent = enlarged ? copy.fit : copy.enlarge;
    tip.textContent = enlarged ? copy.enlarged : copy.tip;
  }

  var scheduled = false;
  function updateProgress() {
    var bounds = content.getBoundingClientRect();
    var toolbar = document.querySelector('.reader-toolbar');
    var readingTop = toolbar ? toolbar.getBoundingClientRect().bottom : 0;
    var distance = bounds.height - (window.innerHeight - readingTop);
    var fraction = distance > 0 ? (readingTop - bounds.top) / distance : 1;
    fraction = Math.max(0, Math.min(1, fraction));
    progress.style.transform = 'scaleX(' + fraction + ')';
    percent.textContent = Math.round(fraction * 100) + '%';
    scheduled = false;
  }

  function scheduleProgress() {
    if (scheduled) return;
    scheduled = true;
    window.requestAnimationFrame(updateProgress);
  }

  zoom.hidden = false;
  zoom.addEventListener('click', function() {
    // Keep the current reading position when changing image width or text size.
    var before = content.getBoundingClientRect();
    var anchor = Math.max(0, Math.min(before.height, window.innerHeight / 2 - before.top));
    var fraction = anchor / before.height;
    var enlarged = viewport.classList.toggle('is-enlarged');
    zoom.setAttribute('aria-pressed', enlarged ? 'true' : 'false');
    updateReaderCopy();
    viewport.scrollLeft = 0;
    var after = content.getBoundingClientRect();
    window.scrollBy({ top: after.top + fraction * after.height - (before.top + anchor), behavior: 'instant' });
    scheduleProgress();
  });

  window.addEventListener('scroll', scheduleProgress, { passive: true });
  window.addEventListener('resize', scheduleProgress);
  document.addEventListener('bloglanguagechange', function() {
    updateReaderCopy();
    scheduleProgress();
  });
  if (window.ResizeObserver) new ResizeObserver(scheduleProgress).observe(content);
  updateReaderCopy();
  updateProgress();
})();
