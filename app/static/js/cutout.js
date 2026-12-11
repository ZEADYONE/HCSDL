const cutoutForm = document.querySelector('.cutout-form');
const sourceInput = cutoutForm.querySelector('#image-input');
const startCutout = cutoutForm.querySelector('button[type="submit"]');
const pasteSource = cutoutForm.querySelector('#paste-image');
const resultImage = document.querySelector('#cutout-image');
const placeholder = document.querySelector('#cutout-placeholder');
const downloadCutout = document.querySelector('#cutout-download');
const cutoutStatus = document.querySelector('#cutout-status');
const startCaption = startCutout.textContent;
let cutoutUrl;

function reportCutout(message, error = false) {
  cutoutStatus.textContent = message;
  cutoutStatus.hidden = !message;
  cutoutStatus.classList.toggle('is-error', error);
}

function clearCutout() {
  if (cutoutUrl) URL.revokeObjectURL(cutoutUrl);
  cutoutUrl = null;
  resultImage.hidden = true;
  resultImage.removeAttribute('src');
  downloadCutout.hidden = true;
  downloadCutout.removeAttribute('href');
  placeholder.hidden = false;
  reportCutout('');
}

sourceInput.addEventListener('change', clearCutout);

cutoutForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  const upload = new FormData(cutoutForm);
  clearCutout();
  sourceInput.disabled = true;
  pasteSource.disabled = true;
  reportCutout('Đang tách nền ảnh…');
  try {
    const response = await fetch(cutoutForm.action, {method: 'POST', body: upload});
    if (!response.ok) {
      const error = await response.json().catch(() => null);
      reportCutout(typeof error?.detail === 'string' ? error.detail : 'Chưa tách được nền. Hãy thử lại.', true);
      return;
    }
    cutoutUrl = URL.createObjectURL(await response.blob());
    resultImage.src = cutoutUrl;
    resultImage.hidden = false;
    downloadCutout.href = cutoutUrl;
    downloadCutout.hidden = false;
    placeholder.hidden = true;
    reportCutout('Đã tách nền');
  } catch {
    reportCutout('Chưa tách được nền. Hãy thử lại.', true);
  } finally {
    sourceInput.disabled = false;
    pasteSource.disabled = false;
    startCutout.disabled = false;
    startCutout.textContent = startCaption;
  }
});
