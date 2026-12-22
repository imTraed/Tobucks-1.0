(() => {
  const form = document.getElementById('movie-form');
  if (!form) return;
  const title = document.getElementById('title');
  const status = document.getElementById('metadata-status');
  const description = document.getElementById('description');
  const poster = document.getElementById('poster-input');
  const trailer = document.getElementById('trailer_url');
  const previewLink = document.getElementById('trailer-preview');
  const genres = document.getElementById('genre-options');
  const dirty = new Set();
  let timer, controller, sequence = 0;
  const link = () => {
    const valid = /^https?:\/\//i.test(trailer.value.trim());
    previewLink.hidden = !valid;
    previewLink.href = valid ? trailer.value.trim() : '#';
  };
  link();
  [description, poster, trailer].forEach(field => field.addEventListener('input', () => {
    dirty.add(field.id); if (field === trailer) link();
  }));
  genres.addEventListener('change', () => dirty.add('genres'));
  async function lookup() {
    const query = title.value.trim();
    if (!query) return;
    const current = ++sequence;
    controller?.abort();
    controller = new AbortController();
    status.textContent = 'Buscando información de la película…';
    try {
      const response = await fetch(form.dataset.metadataUrl, {
        method: 'POST', signal: controller.signal,
        headers: {'Content-Type': 'application/json', 'X-CSRFToken': form.querySelector('[name=csrfmiddlewaretoken]').value},
        body: JSON.stringify({title: query})
      });
      const data = await response.json();
      if (current !== sequence || title.value.trim() !== query) return;
      if (!response.ok) throw new Error(data.error || 'No se pudo consultar la película.');
      if (!dirty.has(description.id)) description.value = data.description || '';
      if (!dirty.has(trailer.id)) { trailer.value = data.trailer_url || ''; link(); }
      if (!dirty.has(poster.id)) {
        poster.value = data.poster || '';
        const preview = document.getElementById('preview');
        preview.replaceChildren();
        const old = document.getElementById('current-poster');
        if (old) old.hidden = true;
        if (poster.value && /^https?:\/\//i.test(poster.value)) {
          const img = document.createElement('img');
          img.src = poster.value; img.alt = 'Portada encontrada';
          img.style.cssText = 'max-width:120px;max-height:160px;object-fit:cover;border-radius:4px';
          preview.append(img);
        }
      }
      if (!dirty.has('genres')) {
        genres.querySelectorAll('[data-suggested]').forEach(node => node.remove());
        genres.querySelectorAll('input').forEach(input => { input.checked = false; });
        data.genres.forEach((genre, index) => {
          const existing = genre.id && genres.querySelector(`input[value="${genre.id}"]`);
          if (existing) { existing.checked = true; return; }
          const row = document.createElement('div'); row.className = 'form-check'; row.dataset.suggested = 'true';
          const input = document.createElement('input');
          input.type = 'checkbox'; input.name = 'new_genres'; input.value = genre.name;
          input.id = `suggested-genre-${index}`; input.className = 'form-check-input'; input.checked = true;
          const label = document.createElement('label'); label.className = 'form-check-label';
          label.htmlFor = input.id; label.textContent = genre.name;
          row.append(input, label); genres.append(row);
        });
      }
      status.textContent = `Datos de ${data.title}${data.year ? ' (' + data.year + ')' : ''}. Revisa antes de guardar.` + (dirty.size ? ' Se conservaron tus cambios manuales.' : '') + (!data.trailer_url ? ' No se encontró tráiler; puedes pegar su enlace.' : '');
    } catch (error) {
      if (error.name !== 'AbortError' && current === sequence) status.textContent = error.message || 'No se pudo buscar. Puedes completar los datos manualmente.';
    }
  }
  title.addEventListener('input', () => {
    clearTimeout(timer); ++sequence; controller?.abort();
    status.textContent = '';
    if (title.value.trim()) timer = setTimeout(lookup, 900);
  });
  document.getElementById('metadata-retry').addEventListener('click', () => { clearTimeout(timer); lookup(); });
  form.addEventListener('submit', () => { clearTimeout(timer); ++sequence; controller?.abort(); });
})();
