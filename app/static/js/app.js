const input = document.querySelector('#image-input');

if (input) {
  const form = input.form;
  const preview = document.querySelector('#preview');
  const copy = document.querySelector('#upload-copy');
  const status = document.querySelector('#upload-status');
  const pasteButton = document.querySelector('#paste-image');
  const submit = form.querySelector('button[type="submit"]');
  const submitLabel = submit.textContent;
  const maxMb = Number(input.dataset.maxMb);
  let previewUrl;

  function showStatus(message, error = false) {
    status.hidden = !message;
    status.textContent = message;
    status.classList.toggle('is-error', error);
  }

  function validateImage(file) {
    if (!file.type.startsWith('image/') || file.size === 0) {
      return 'Hãy chọn một ảnh hợp lệ.';
    }
    if (file.size > maxMb * 1024 * 1024) {
      return 'Ảnh vượt quá giới hạn ' + maxMb + ' MB.';
    }
    return '';
  }

  function showPreview(file) {
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    previewUrl = file ? URL.createObjectURL(file) : null;
    if (previewUrl) {
      preview.src = previewUrl;
    } else {
      preview.removeAttribute('src');
    }
    preview.hidden = !file;
    copy.hidden = Boolean(file);
  }

  function usePastedImage(file) {
    const error = validateImage(file);
    if (error) {
      showStatus(error, true);
      return;
    }

    const transfer = new DataTransfer();
    transfer.items.add(file);
    input.files = transfer.files;
    input.dispatchEvent(new Event('change', {bubbles: true}));
    showStatus('Đã dán ảnh');
  }

  input.addEventListener('change', () => {
    const file = input.files[0];
    const error = file ? validateImage(file) : '';
    if (error) input.value = '';
    showPreview(input.files[0]);
    showStatus(error || input.files[0]?.name || '', Boolean(error));
  });

  document.addEventListener('paste', (event) => {
    if (event.defaultPrevented || submit.disabled) return;
    if (event.target instanceof HTMLElement &&
        (event.target.isContentEditable || event.target.matches('textarea, input:not([type="file"]):not([type="checkbox"])'))) {
      return;
    }
    const clipboard = event.clipboardData;
    if (!clipboard) return;

    event.preventDefault();
    const file = Array.from(clipboard.files).find((entry) => entry.type.startsWith('image/'))
      ?? Array.from(clipboard.items ?? []).find((entry) => entry.kind === 'file' && entry.type.startsWith('image/'))?.getAsFile();
    if (file) {
      usePastedImage(file);
    } else {
      showStatus('Clipboard chưa có ảnh. Hãy sao chép ảnh rồi dán lại.', true);
    }
  });

  pasteButton.hidden = false;
  pasteButton.addEventListener('click', async () => {
    try {
      const items = await navigator.clipboard.read();
      for (const item of items) {
        const type = item.types.find((entry) => entry.startsWith('image/'));
        if (!type) continue;
        const blob = await item.getType(type);
        if (!submit.disabled) {
          const extension = type === 'image/jpeg' ? 'jpg' : type.split('/')[1];
          usePastedImage(new File([blob], 'anh-da-dan.' + extension, { type }));
        }
        return;
      }
      showStatus('Clipboard chưa có ảnh. Hãy sao chép ảnh rồi dán lại.', true);
    } catch {
      showStatus('Hãy dùng Ctrl + V hoặc ⌘ + V để dán ảnh.', true);
    }
  });

  form.addEventListener('submit', () => {
    submit.disabled = true;
    submit.textContent = submit.dataset.pendingLabel ?? 'Đang tìm…';
  });

  window.addEventListener('pageshow', () => {
    submit.disabled = false;
    submit.textContent = submitLabel;
    showPreview(input.files[0]);
  });
}

document.querySelectorAll('[data-dialog]').forEach((button) => {
  const dialog = document.getElementById(button.dataset.dialog);
  button.addEventListener('click', () => dialog.showModal());
});

const detailRequests = new Map();
const layoutData = document.querySelector('#vector-layouts');
const vectorLayouts = layoutData ? JSON.parse(layoutData.textContent) : {};

function loadDetail(url) {
  if (!detailRequests.has(url)) {
    const request = fetch(url).then((response) => {
      if (!response.ok) throw new Error(response.status);
      return response.json();
    }).catch((error) => {
      detailRequests.delete(url);
      throw error;
    });
    detailRequests.set(url, request);
  }
  return detailRequests.get(url);
}

document.querySelectorAll('dialog[data-image-url]').forEach((dialog) => {
  const navigation = dialog.querySelectorAll('[data-show-view]');
  const views = dialog.querySelectorAll('[data-view]');
  const imageUrl = dialog.dataset.imageUrl;

  async function showMetadata() {
    const metadata = dialog.querySelector('.metadata-list');
    const metadataStatus = dialog.querySelector('[data-metadata-status]');
    if (!metadata.hidden) return;
    metadataStatus.textContent = 'Đang tải metadata…';
    try {
      const data = await loadDetail(imageUrl + '/details');
      const date = new Date(data.created_at);
      const values = {
        ...data,
        size: data.width + ' × ' + data.height + ' px',
        created_at: date.toLocaleString('vi-VN'),
      };
      metadata.querySelectorAll('[data-meta]').forEach((field) => {
        field.textContent = values[field.dataset.meta] ?? '—';
      });
      metadata.hidden = false;
      metadataStatus.textContent = '';
    } catch {
      metadataStatus.textContent = 'Không tải được metadata. Bấm lại Metadata để thử lại.';
    }
  }

  navigation.forEach((button) => {
    button.addEventListener('click', () => {
      const view = button.dataset.showView;
      navigation.forEach((tab) => tab.setAttribute('aria-pressed', tab === button));
      views.forEach((panel) => { panel.hidden = panel.dataset.view !== view; });
      if (view === 'metadata') showMetadata();
    });
  });

  const segments = dialog.querySelectorAll('[data-vector]');
  const viewer = dialog.querySelector('[data-vector-values]');
  const status = dialog.querySelector('[data-vector-status]');
  const title = viewer.querySelector('[data-vector-title]');
  const summary = viewer.querySelector('[data-vector-summary]');
  const note = viewer.querySelector('[data-vector-note]');
  const table = viewer.querySelector('[data-vector-rows]');
  const beforeHeading = viewer.querySelector('[data-before-heading]');
  const storedHeading = viewer.querySelector('[data-stored-heading]');
  const current = viewer.querySelector('[data-vector-current]');
  const scroll = viewer.querySelector('.vector-scroll');
  const dialogHeader = dialog.querySelector('.dialog-header');
  const pageNumber = viewer.querySelector('[data-page]');
  const pageCount = viewer.querySelector('[data-page-count]');
  const pageButtons = viewer.querySelectorAll('[data-page-step]');
  const visuals = viewer.querySelector('.vector-visuals');
  const map = viewer.querySelector('[data-vector-map]');
  const mapGrid = map.querySelector('.vector-map-grid');
  const mapCaption = map.querySelector('[data-vector-map-caption]');
  const colors = viewer.querySelector('[data-vector-colors]');
  const colorPalette = createColorPalette(colors, revealCoordinate);
  const directions = viewer.querySelector('[data-vector-directions]');
  const directionBars = directions.querySelector('[data-direction-bars]');
  const directionLocation = directions.querySelector('[data-direction-location]');
  const valuesPerPage = 24;
  let activeSegment;
  let vector;

  function selectCoordinate(index) {
    const key = activeSegment.dataset.vector;
    const layout = vectorLayouts[key];
    if (visuals.hidden) return;
    const meaning = vectorMeaning(key, layout, index);
    current.textContent = 'Đang xem dòng #' + (index + 1) + ' · Trang ' + pageNumber.value;
    table.querySelector('.selected-coordinate')?.classList.remove('selected-coordinate');
    table.querySelector('[data-vector-index="' + index + '"]').classList.add('selected-coordinate');
    selectVectorControl(table, index);
    if (layout.bins) colorPalette.select(index);
    if (layout.grid) {
      const occupancy = key === 'silhouette' ? vector.stored : null;
      drawVectorMap(mapGrid, mapCaption, layout, meaning, occupancy, revealCoordinate);
    }
    if (layout.orientations) {
      drawDirectionBars(directionBars, directionLocation, layout, vector.stored, meaning, index, revealCoordinate);
    }
  }

  function revealCoordinate(index) {
    const page = Math.floor(index / valuesPerPage) + 1;
    if (page === Number(pageNumber.value)) {
      selectCoordinate(index);
    } else {
      renderPage(page, index);
    }
    scrollToSelectedCoordinate(true);
  }

  function scrollToSelectedCoordinate(revealInDialog = false) {
    const row = table.querySelector('.selected-coordinate');
    if (!row) return;
    const header = scroll.querySelector('thead');
    scroll.scrollTop += row.getBoundingClientRect().top - scroll.getBoundingClientRect().top - header.offsetHeight;
    if (!revealInDialog) return;

    const rowBounds = row.getBoundingClientRect();
    const visibleTop = dialogHeader.getBoundingClientRect().bottom + 8;
    const dialogBounds = dialog.getBoundingClientRect();
    const visibleBottom = dialogBounds.top + dialog.clientTop + dialog.clientHeight - 8;
    if (rowBounds.top < visibleTop) {
      dialog.scrollTop += rowBounds.top - visibleTop;
    } else if (rowBounds.bottom > visibleBottom) {
      dialog.scrollTop += rowBounds.bottom - visibleBottom;
    }
  }

  function renderPage(page, selected) {
    const key = activeSegment.dataset.vector;
    const layout = vectorLayouts[key];
    const total = Math.ceil(vector.stored.length / valuesPerPage);
    const current = Math.min(total, Math.max(1, Math.trunc(page) || 1));
    const start = (current - 1) * valuesPerPage;
    const end = Math.min(start + valuesPerPage, vector.stored.length);
    pageNumber.value = current;
    pageNumber.max = total;
    pageCount.textContent = '/ ' + total;
    pageButtons.forEach((button) => {
      button.disabled = Number(button.dataset.pageStep) < 0 ? current <= 1 : current >= total;
    });
    const rows = document.createDocumentFragment();
    for (let index = start; index < end; index += 1) {
      const meaning = vectorMeaning(key, layout, index);
      const row = document.createElement('tr');
      row.dataset.vectorIndex = index;
      const position = document.createElement('th');
      position.scope = 'row';
      row.append(position);
      const meaningCell = row.insertCell();
      meaningCell.className = 'vector-meaning';
      if (meaning.swatch) {
        const swatch = document.createElement('span');
        swatch.className = 'vector-swatch';
        swatch.setAttribute('aria-hidden', 'true');
        swatch.style.backgroundColor = meaning.swatch;
        meaningCell.append(swatch);
      }
      meaningCell.append(meaning.label);
      if (meaning.detail) {
        const detail = document.createElement('span');
        detail.className = 'vector-coordinate-detail';
        detail.textContent = meaning.detail;
        meaningCell.append(detail);
      }
      if (!visuals.hidden) {
        const button = coordinateControl(index, revealCoordinate);
        button.className = 'vector-position';
        button.textContent = index + 1;
        button.setAttribute('aria-label', 'Chọn vị trí ' + (index + 1));
        position.append(button);
      } else {
        position.textContent = index + 1;
      }
      if (vector.before_scaling) {
        row.insertCell().textContent = Number(vector.before_scaling[index].toPrecision(9));
      }
      row.insertCell().textContent = Number(vector.stored[index].toPrecision(9));
      rows.append(row);
    }
    table.replaceChildren(rows);
    scroll.scrollTop = 0;
    selectCoordinate(selected ?? start);
  }

  segments.forEach((button) => {
    button.addEventListener('click', async () => {
      activeSegment = button;
      segments.forEach((segment) => segment.setAttribute('aria-pressed', segment === button));
      viewer.hidden = true;
      status.textContent = 'Đang tải vector…';
      try {
        const data = await loadDetail(imageUrl + '/vectors/' + button.dataset.vector);
        if (activeSegment !== button) return;
        vector = data;
        const key = button.dataset.vector;
        const layout = vectorLayouts[key];
        title.textContent = button.firstElementChild.textContent + ' · ' + vector.stored.length + ' chiều';
        summary.textContent = layout.summary;
        visuals.hidden = !(layout.grid || layout.bins);
        current.hidden = visuals.hidden;
        map.hidden = !layout.grid;
        colors.hidden = !layout.bins;
        directions.hidden = !layout.orientations;
        if (layout.bins) colorPalette.setVector(key, layout, vector.stored);
        beforeHeading.hidden = !vector.before_scaling;
        storedHeading.textContent = vector.scaled ? 'Giá trị đã chuẩn hóa (DB)' : 'Giá trị gốc (DB)';
        note.textContent = '';
        if (vector.scaled) {
          note.textContent = vector.before_scaling
            ? 'Giá trị trước chuẩn hóa được khôi phục xấp xỉ bằng bộ chuẩn hóa đã dùng.'
            : 'Chưa có bộ chuẩn hóa để khôi phục giá trị trước chuẩn hóa.';
        }
        const initial = visuals.hidden ? 0 : vector.stored.reduce(
          (best, value, index, values) => value > values[best] ? index : best, 0,
        );
        renderPage(Math.floor(initial / valuesPerPage) + 1, initial);
        status.textContent = '';
        viewer.hidden = false;
        scrollToSelectedCoordinate();
      } catch {
        if (activeSegment === button) {
          status.textContent = 'Không tải được vector. Bấm lại đặc trưng để thử lại.';
        }
      }
    });
  });
  pageNumber.addEventListener('change', () => renderPage(pageNumber.valueAsNumber));
  pageButtons.forEach((button) => {
    button.addEventListener('click', () => renderPage(pageNumber.valueAsNumber + Number(button.dataset.pageStep)));
  });
});
