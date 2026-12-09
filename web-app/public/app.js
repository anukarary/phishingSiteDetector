const form = document.querySelector('#scan-form');
const input = document.querySelector('#url-input');
const message = document.querySelector('#scan-message');
const result = document.querySelector('#scan-result');
const progress = document.querySelector('#scan-progress');
const scanner = document.querySelector('#scanner');
const button = form.querySelector('button');
const buttonLabel = button.querySelector('.button-label');
const toggle = document.querySelector('.menu-toggle');
const nav = document.querySelector('.nav');

function showMessage(text, type = '') {
  message.textContent = text;
  message.className = `scan-message visible ${type}`;
}

function escapeHTML(value) {
  return String(value).replace(/[&<>"']/g, (char) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  })[char]);
}

function showResult(data) {
  const isPhishing = data.verdict === 'phishing';
  const score = Math.max(0, Math.min(100, Math.round(data.phishing_probability * 100)));
  const title = isPhishing ? 'Сэжигтэй шинж илэрлээ' : 'Сэжиг багатай гэж ангиллаа';
  const description = isPhishing
    ? 'Загвар энэ холбоосыг фишинг байх магадлалтай гэж үнэлэв. Хаягийг нээхгүй, нууц үг болон төлбөрийн мэдээлэл оруулахгүй байхыг зөвлөе.'
    : 'Загвар энэ холбоосыг хэвийн байх магадлалтай гэж үнэлэв. Гэхдээ энэ нь аюулгүй гэсэн баталгаа биш.';
  const pageTitle = data.page_title ? `<p class="result-meta">Хуудас: ${escapeHTML(data.page_title)}</p>` : '';

  result.className = `result-card ${isPhishing ? 'phishing' : 'legitimate'}`;
  result.innerHTML = `
    <div class="result-head">
      <span class="result-symbol" aria-hidden="true">${isPhishing ? '!' : '✓'}</span>
      <div><h2 id="result-title">${title}</h2>
      <p>${description}</p>
      <p class="result-domain">${escapeHTML(data.domain)}</p>${pageTitle}</div>
    </div>
    <div class="result-meter" role="img" aria-label="Фишинг ангиллын загварын оноо ${score} хувь"><span style="width:${score}%"></span></div>
    <p class="result-meta">Фишинг ангиллын загварын оноо: <strong>${score}%</strong> · ${data.features_count} шинж шалгав</p>
    <p class="result-warning">${escapeHTML(data.notice)} Энэ оноо нь калибрац хийгдсэн эрсдэлийн хэмжээ биш.</p>`;
  result.hidden = false;
}

function getValidUrl(value) {
  const candidate = /^https?:\/\//i.test(value) ? value : `https://${value}`;
  let parsed;
  try {
    parsed = new URL(candidate);
  } catch {
    throw new Error('Хаягийн хэлбэр буруу байна. Жишээ нь example.com гэж оруулна уу.');
  }
  if (!['http:', 'https:'].includes(parsed.protocol) || !parsed.hostname.includes('.')) {
    throw new Error('Бүтэн вэб хаяг оруулна уу. Жишээ нь example.com');
  }
  return parsed;
}

async function backendAvailable() {
  try {
    const response = await fetch('/api/health', { cache: 'no-store' });
    if (response.status === 404 || response.status === 405) return false;
    const data = await response.json();
    if (data.ready) return true;
    throw new Error('Backend ажиллаж байгаа ч XGBoost model бэлэн биш байна.');
  } catch (error) {
    if (error instanceof SyntaxError || error instanceof TypeError) return false;
    throw error;
  }
}

function showDemoResult(parsed) {
  result.className = 'result-card demo';
  result.innerHTML = `
    <div class="result-head">
      <span class="result-symbol" aria-hidden="true">✓</span>
      <div><h2 id="result-title">Хаягийн хэлбэр зөв байна</h2>
      <p class="result-domain">${escapeHTML(parsed.hostname)}</p>
      <p>Энэ бол frontend MVP preview. Backend холбогдоогүй тул AI загварын ангилал, эрсдэлийн оноо гаргаагүй.</p></div>
    </div>
    <p class="result-warning">Танихгүй холбоосыг нээх, хувийн мэдээлэл оруулахдаа болгоомжлоорой.</p>`;
  result.hidden = false;
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const value = input.value.trim();
  if (!value) {
    showMessage('Вэб хаягаа оруулна уу. Жишээ: example.com');
    input.focus();
    return;
  }

  message.className = 'scan-message';
  result.hidden = true;
  progress.classList.add('active');
  scanner.setAttribute('aria-busy', 'true');
  button.disabled = true;
  buttonLabel.textContent = 'Холбогдож байна';
  showMessage('Холбоос шалгах тохиргоог бэлдэж байна…', 'info');

  try {
    const parsed = getValidUrl(value);
    if (!(await backendAvailable())) {
      showDemoResult(parsed);
      message.className = 'scan-message';
      result.focus({ preventScroll: true });
      result.scrollIntoView({ behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'nearest' });
      return;
    }

    showMessage('Хуудаст холбогдож, 26 шинжийг шалгаж байна. Хуудас удаан ачаалж магадгүй.', 'info');
    const response = await fetch('/api/scan', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url: value })
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Шалгалт амжилтгүй боллоо.');
    showResult(data);
    message.className = 'scan-message';
    result.focus({ preventScroll: true });
    result.scrollIntoView({ behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'nearest' });
  } catch (error) {
    showMessage(error.message || 'Backend-т холбогдож чадсангүй. Сервер ажиллаж байгаа эсэхийг шалгана уу.');
  } finally {
    progress.classList.remove('active');
    scanner.removeAttribute('aria-busy');
    button.disabled = false;
    buttonLabel.textContent = 'Холбоос шалгах';
  }
});

toggle.addEventListener('click', () => {
  const isOpen = nav.classList.toggle('open');
  toggle.setAttribute('aria-expanded', String(isOpen));
});

nav.querySelectorAll('a').forEach((link) => link.addEventListener('click', () => {
  nav.classList.remove('open');
  toggle.setAttribute('aria-expanded', 'false');
}));

const revealTargets = document.querySelectorAll('.below-heading, .steps article, .about');
revealTargets.forEach((element) => element.classList.add('reveal'));

if ('IntersectionObserver' in window) {
  const revealObserver = new IntersectionObserver((entries, observer) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add('is-visible');
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.14 });
  revealTargets.forEach((element) => revealObserver.observe(element));
} else {
  revealTargets.forEach((element) => element.classList.add('is-visible'));
}
