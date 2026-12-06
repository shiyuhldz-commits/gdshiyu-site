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

  // 咨询表单（预览版：本地校验 + 成功提示）
  var form = document.getElementById('inquiryForm');
  if (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var name = form.querySelector('[name="name"]');
      var phone = form.querySelector('[name="phone"]');
      var alertBox = document.getElementById('formAlert');

      if (!name.value.trim()) { name.focus(); return; }
      if (!/^1[3-9]\d{9}$|^0\d{2,3}-?\d{7,8}$/.test(phone.value.trim())) {
        phone.focus();
        phone.style.borderColor = '#B4705C';
        return;
      }
      phone.style.borderColor = '';

      if (alertBox) {
        alertBox.textContent = '已收到你的需求：' + name.value.trim() + '，我们会通过 ' + phone.value.trim() + ' 尽快联系你并给出报价。';
        alertBox.classList.add('show');
      }
      form.reset();
    });
  }
})();
