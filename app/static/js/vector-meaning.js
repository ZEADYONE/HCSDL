function vectorMeaning(key, layout, index) {
  if (layout.bins) {
    const [hues, saturations, values] = layout.bins;
    const regionSize = hues * saturations * values;
    const bin = index % regionSize;
    const hue = Math.floor(bin / (saturations * values));
    const saturation = Math.floor(bin / values) % saturations;
    const value = bin % values;
    const hueStep = 360 / hues;
    const byteRange = (position, count) => {
      const low = Math.ceil(position * 256 / count);
      const high = Math.ceil((position + 1) * 256 / count) - 1;
      return low + '–' + high;
    };
    const midpointS = (saturation + 0.5) / saturations;
    const midpointV = (value + 0.5) / values;
    const light = midpointV * (1 - midpointS / 2);
    const hslS = (midpointV - light) / Math.min(light, 1 - light);
    const hueRange = 'Sắc ' + hue * hueStep + '–<' + (hue + 1) * hueStep + '°';
    const saturationRange = byteRange(saturation, saturations);
    const brightnessRange = byteRange(value, values);
    return {
      label: layout.regions[Math.floor(index / regionSize)] + ' · ' + hueRange,
      detail: 'Độ bão hòa ' + saturationRange + ' · Độ sáng ' + brightnessRange,
      saturationRange,
      brightnessRange,
      swatch: 'hsl(' + (hue + 0.5) * hueStep + ' ' + hslS * 100 + '% ' + light * 100 + '%)',
    };
  }
  if (key === 'glcm') {
    const [measure, detail] = layout.measures[Math.floor(index / 2)];
    return {
      label: measure + ' · ' + (index % 2 === 0 ? 'Trung bình' : 'Độ lệch chuẩn'),
      detail,
    };
  }
  if (key === 'gabor') {
    const filter = Math.floor(index / 2);
    const wavelength = layout.wavelengths[Math.floor(filter / layout.angles.length)];
    const angle = layout.angles[filter % layout.angles.length];
    return {
      label: 'Bước sóng ' + wavelength + ' px · Góc lọc ' + angle + '°',
      detail: (index % 2 === 0 ? 'Trung bình' : 'Độ lệch chuẩn') + ' của độ lớn đáp ứng',
    };
  }
  if (key === 'hu') {
    return {label: 'Hu ' + (index + 1), detail: layout.labels[index]};
  }
  if (key === 'silhouette') {
    const row = Math.floor(index / layout.grid);
    const col = index % layout.grid;
    return {
      label: 'Ô hàng ' + (row + 1) + ', cột ' + (col + 1),
      detail: 'Tỷ lệ ô được mặt nạ chim phủ',
      cell: [row, col],
    };
  }
  const angle = index % layout.orientations * (180 / layout.orientations);
  const cellsPerBlock = layout.block_cells ** 2;
  // scikit-image flattens (block row, block col, cell row, cell col, orientation).
  const cellIndex = Math.floor(index / layout.orientations);
  const blockIndex = Math.floor(cellIndex / cellsPerBlock);
  const cellInBlock = cellIndex % cellsPerBlock;
  const blockRow = Math.floor(blockIndex / layout.blocks);
  const blockCol = blockIndex % layout.blocks;
  const row = blockRow + Math.floor(cellInBlock / layout.block_cells);
  const col = blockCol + cellInBlock % layout.block_cells;
  return {
    label: 'Ô hàng ' + (row + 1) + ', cột ' + (col + 1) + ' · Hướng gradient ' + angle + '–<' + (angle + 180 / layout.orientations) + '°',
    detail: 'Khối hàng ' + (blockRow + 1) + ', cột ' + (blockCol + 1),
    cell: [row, col],
    block: [blockRow, blockCol],
  };
}

function selectVectorControl(container, selected) {
  container.querySelectorAll('[data-coordinate]').forEach((button) => {
    button.setAttribute('aria-pressed', Number(button.dataset.coordinate) === selected);
  });
}

function coordinateControl(index, select) {
  const button = document.createElement('button');
  button.type = 'button';
  button.dataset.coordinate = index;
  button.addEventListener('click', () => select(index));
  return button;
}

function drawVectorMap(grid, caption, layout, meaning, occupancy, select) {
  const size = layout.grid;
  const [row, col] = meaning.cell;
  const selected = row * size + col;
  const hadFocus = grid.contains(document.activeElement);
  const cells = document.createDocumentFragment();
  const coverage = (index) => (occupancy[index] * 100).toLocaleString('vi-VN', {maximumFractionDigits: 2}) + '%';
  grid.style.setProperty('--grid-size', size);
  grid.setAttribute('aria-hidden', String(!occupancy));
  grid.classList.toggle('is-interactive', Boolean(occupancy));
  for (let y = 0; y < size; y += 1) {
    for (let x = 0; x < size; x += 1) {
      const index = y * size + x;
      const cell = occupancy ? coordinateControl(index, select) : document.createElement('span');
      if (occupancy) {
        cell.style.setProperty('--coverage', occupancy[index]);
        const label = 'Hàng ' + (y + 1) + ', cột ' + (x + 1) + ' · Phủ ' + coverage(index);
        cell.setAttribute('aria-label', label);
        cell.title = label;
      }
      if (meaning.block) {
        const [by, bx] = meaning.block;
        const width = layout.block_cells;
        if (y >= by && y < by + width && x >= bx && x < bx + width) {
          cell.classList.add('in-block');
        }
      }
      cell.classList.toggle('selected-cell', y === row && x === col);
      cells.append(cell);
    }
  }
  grid.replaceChildren(cells);
  if (occupancy) {
    selectVectorControl(grid, selected);
    if (hadFocus) grid.querySelector('[aria-pressed="true"]').focus({preventScroll: true});
  }
  caption.textContent = occupancy
    ? meaning.label + ' · Phủ ' + coverage(selected)
    : 'Lưới ' + size + '×' + size + ' · Ô viền đậm trong khối tô xanh';
}

const paletteNames = [
  'Đỏ cam', 'Cam vàng', 'Vàng lục', 'Lục vàng', 'Xanh lá', 'Lục lam',
  'Xanh ngọc', 'Xanh lam', 'Lam tím', 'Tím', 'Tím hồng', 'Hồng đỏ',
];

function paletteShare(value) {
  return value > 0 && value < 0.0005
    ? '<0,1%'
    : (value * 100).toLocaleString('vi-VN', {maximumFractionDigits: 1}) + '%';
}

function paletteSwatch(color) {
  const swatch = document.createElement('span');
  swatch.className = 'vector-swatch';
  swatch.style.backgroundColor = color;
  swatch.setAttribute('aria-hidden', 'true');
  return swatch;
}

function createColorPalette(panel, revealCoordinate) {
  const regionField = panel.querySelector('[data-palette-region]');
  const regionSelect = regionField.querySelector('select');
  const hues = panel.querySelector('[data-palette-hues]');
  const variants = panel.querySelector('[data-palette-variants]');
  const title = panel.querySelector('[data-palette-title]');
  const entries = panel.querySelector('[data-palette-values]');
  let key, layout, values, binSize, regionSize, selectedCoordinate;

  function showPalette(region, requestedHue) {
    const count = layout.bins[0];
    const hueStep = 360 / count;
    const start = region * regionSize;
    const focusedHue = hues.contains(document.activeElement);
    const focusedVariant = entries.contains(document.activeElement);
    const groups = Array.from({length: count}, (_, hue) => {
      const offset = start + hue * binSize;
      const bins = values.slice(offset, offset + binSize);
      const share = bins.reduce((sum, value) => sum + value, 0);
      const midpoint = (hue + 0.5) * hueStep;
      return {
        hue, offset, bins, share, midpoint,
        name: paletteNames[Math.floor(midpoint / 30)],
        range: hue * hueStep + '–<' + (hue + 1) * hueStep + '°',
      };
    }).filter((group) => group.share > 0 || group.hue === requestedHue)
      .sort((first, second) => second.share - first.share);
    const active = groups.find((group) => group.hue === requestedHue) ?? groups[0];
    regionSelect.value = region;
    if (!active) {
      hues.textContent = 'Không có dữ liệu màu trong vùng này.';
      variants.hidden = true;
      return;
    }
    const buttons = groups.map((group) => {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'palette-hue';
      button.setAttribute('aria-pressed', group === active);
      button.setAttribute('aria-label', group.name + ' · ' + group.range + ' · Tỷ trọng ' + paletteShare(group.share));
      const amount = document.createElement('strong');
      amount.textContent = paletteShare(group.share);
      button.append(
        paletteSwatch('hsl(' + group.midpoint + ' 70% 48%)'),
        group.name + ' ' + group.range,
        amount,
      );
      button.addEventListener('click', () => showPalette(region, group.hue));
      return button;
    });
    hues.replaceChildren(...buttons);
    const activeButton = hues.querySelector('[aria-pressed="true"]');
    if (focusedHue) activeButton.focus({preventScroll: true});
    hues.scrollTop += activeButton.getBoundingClientRect().top - hues.getBoundingClientRect().top - hues.clientHeight / 2;

    variants.hidden = false;
    title.textContent = 'Biến thể · ' + active.name + ' ' + active.range;
    const controls = active.bins.map((value, bin) => ({value, index: active.offset + bin}))
      .filter(({value, index}) => value > 0 || index === selectedCoordinate)
      .sort((first, second) => second.value - first.value)
      .map(({value, index}) => {
        const meaning = vectorMeaning(key, layout, index);
        const button = coordinateControl(index, revealCoordinate);
        button.className = 'vector-color-bin';
        const label = document.createElement('span');
        const detail = document.createElement('small');
        label.textContent = 'Độ sáng ' + meaning.brightnessRange;
        detail.textContent = 'Bão hòa ' + meaning.saturationRange + ' · #' + (index + 1);
        label.append(detail);
        button.setAttribute('aria-label', 'Dòng ' + (index + 1) + ' · ' + meaning.label + ' · ' + meaning.detail + ' · Tỷ trọng ' + paletteShare(value));
        button.append(paletteSwatch(meaning.swatch), label, paletteShare(value));
        return button;
      });
    entries.replaceChildren(...controls);
    selectVectorControl(entries, selectedCoordinate);
    const activeEntry = entries.querySelector('[aria-pressed="true"]');
    entries.scrollTop = 0;
    if (activeEntry) {
      entries.scrollTop = activeEntry.getBoundingClientRect().top - entries.getBoundingClientRect().top - entries.clientHeight / 2;
      if (focusedVariant) activeEntry.focus({preventScroll: true});
    }
  }

  regionSelect.addEventListener('change', () => showPalette(Number(regionSelect.value)));
  return {
    setVector(newKey, newLayout, newValues) {
      key = newKey;
      layout = newLayout;
      values = newValues;
      binSize = layout.bins[1] * layout.bins[2];
      regionSize = layout.bins[0] * binSize;
      selectedCoordinate = undefined;
      regionField.hidden = layout.regions.length === 1;
      regionSelect.replaceChildren(...layout.regions.map((name, index) => new Option(name, index)));
    },
    select(index) {
      selectedCoordinate = index;
      showPalette(Math.floor(index / regionSize), Math.floor(index % regionSize / binSize));
    },
  };
}

function drawDirectionBars(bars, location, layout, values, meaning, index, select) {
  const {orientations} = layout;
  const start = Math.floor(index / orientations) * orientations;
  const [row, col] = meaning.cell;
  const hadFocus = bars.contains(document.activeElement);
  const controls = document.createDocumentFragment();
  location.textContent = 'Ô (' + (row + 1) + ', ' + (col + 1) + ') · ' + meaning.detail;
  for (let bin = 0; bin < orientations; bin += 1) {
    const coordinate = start + bin;
    const angle = bin * 180 / orientations;
    const range = angle + '–<' + (angle + 180 / orientations) + '°';
    const value = values[coordinate];
    const button = coordinateControl(coordinate, select);
    const label = document.createElement('span');
    label.textContent = range;
    const bar = document.createElement('progress');
    bar.max = 1;
    bar.value = value;
    bar.setAttribute('aria-hidden', 'true');
    const amount = document.createElement('span');
    amount.textContent = value.toFixed(3);
    button.append(label, bar, amount);
    controls.append(button);
  }
  bars.replaceChildren(controls);
  selectVectorControl(bars, index);
  if (hadFocus) bars.querySelector('[aria-pressed="true"]').focus({preventScroll: true});
}
