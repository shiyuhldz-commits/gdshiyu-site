/* 诗予广告官网 · 交互脚本（原生 JS，无外部依赖） */
(function () {
  'use strict';

  // 移动端菜单
  var toggle = document.getElementById('menuToggle');
  var nav = document.getElementById('nav');
  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      nav.classList.toggle('open');
    });
    nav.addEventListener('click', function (e) {
      if (e.target.tagName === 'A') { nav.classList.remove('open'); }
    });
  }

  // 滚动渐入
  var reveals = document.querySelectorAll('.reveal');
  if (reveals.length) {
    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add('in');
            io.unobserve(entry.target);
          }
        });
      }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
      reveals.forEach(function (el, i) {
        el.style.transitionDelay = (i % 3) * 70 + 'ms';
        io.observe(el);
      });
    } else {
      reveals.forEach(function (el) { el.classList.add('in'); });
    }
  }

  // FAQ 手风琴
  var faqButtons = document.querySelectorAll('.faq-q');
  faqButtons.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var item = btn.parentElement;
      var isOpen = item.classList.contains('open');
      document.querySelectorAll('.faq-item.open').forEach(function (o) {
        if (o !== item) { o.classList.remove('open'); }
      });
      item.classList.toggle('open', !isOpen);
    });
  });

  // 咨询表单：提交到 /api/inquiry（Cloudflare Pages Function 转发钉钉机器人）
  var form = document.getElementById('inquiryForm');
  if (form) {
    var alertBox = document.getElementById('formAlert');
    var submitBtn = form.querySelector('.form-submit');
    var btnText = submitBtn ? submitBtn.innerHTML : '';

    var say = function (msg, cls) {
      if (!alertBox) return;
      alertBox.className = 'form-alert show' + (cls ? ' ' + cls : '');
      alertBox.textContent = msg;
    };

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var name = form.querySelector('[name="name"]');
      var phone = form.querySelector('[name="phone"]');

      if (!name.value.trim()) { name.focus(); say('请先填写您的称呼。', 'error'); return; }
      if (!/^1[3-9]\d{9}$|^0\d{2,3}-?\d{7,8}$|^\+?\d{7,15}$/.test(phone.value.trim())) {
        phone.focus();
        phone.style.borderColor = '#B4705C';
        say('联系电话格式不对，手机号或带区号的座机都可以。', 'error');
        return;
      }
      phone.style.borderColor = '';

      var payload = {
        name: name.value.trim(),
        phone: phone.value.trim(),
        category: (form.querySelector('[name="category"]') || {}).value || '',
        size: (form.querySelector('[name="size"]') || {}).value || '',
        qty: (form.querySelector('[name="qty"]') || {}).value || '',
        message: (form.querySelector('[name="message"]') || {}).value || ''
      };

      if (submitBtn) { submitBtn.disabled = true; submitBtn.innerHTML = '提交中…'; }
      say('正在提交，请稍候…', 'pending');

      fetch('/api/inquiry', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      })
        .then(function (r) { return r.json().catch(function () { return { ok: false }; }); })
        .then(function (res) {
          if (res && res.ok) {
            form.reset();
            say('已收到你的需求：' + payload.name + '，我们会通过 ' + payload.phone + ' 尽快联系你并给出报价。', '');
          } else {
            say((res && res.error ? res.error : '提交没有成功') + '。急单请直接致电 136-9042-2446。', 'error');
          }
        })
        .catch(function () {
          say('网络异常，提交没有成功。请直接致电 136-9042-2446 或加微信留言。', 'error');
        })
        .finally(function () {
          if (submitBtn) { submitBtn.disabled = false; submitBtn.innerHTML = btnText; }
        });
    });
  }
})();
