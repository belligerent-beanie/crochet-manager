// Enhanced JS for project slug validation and modal project creation (includes image preview)
(() => {
    // Modal form elements
    const openBtn = document.getElementById('open-create-project');
    const modal = document.getElementById('create-project-modal');
    const closeBtn = document.getElementById('close-create-project');
    const cancelBtn = document.getElementById('modal-cancel');
    const nameInput = document.getElementById('modal-project-name');
    const slugInput = document.getElementById('modal-project-slug');
    const descInput = document.getElementById('modal-project-description');
    const statusInput = document.getElementById('modal-project-status');
    let imageInput = document.getElementById('modal-project-image');
    const imagePreview = document.getElementById('modal-image-preview');
    const completedAtInput = document.getElementById('modal-project-completed-at');
    const spinner = document.getElementById('modal-slug-spinner');
    const suggest = document.getElementById('modal-slug-suggest');
    const warnings = document.getElementById('modal-slug-warnings');
    const statusWrap = document.getElementById('modal-slug-status');
    const form = document.getElementById('modal-create-project-form');
    const createBtn = document.getElementById('modal-create-project-btn');

    // Helper to attach image change handler
    function attachImageHandler() {
        if (!imageInput) return;
        // remove existing handler by replacing with clone, then reattach
        try {
            const clone = imageInput.cloneNode(true);
            imageInput.parentNode.replaceChild(clone, imageInput);
            imageInput = clone;
        } catch (e) {
            // fallback
        }

        imageInput.addEventListener('change', async () => {
            if (!imageInput.files || !imageInput.files.length) {
                if (imagePreview) { imagePreview.style.display = 'none'; imagePreview.src = ''; }
                return;
            }
            try {
                const dataUrl = await imageFileToBase64Resized(imageInput.files[0], 600);
                if (imagePreview) { imagePreview.src = dataUrl; imagePreview.style.display = 'block'; }
            } catch (e) {
                console.error('Preview error', e);
                if (imagePreview) imagePreview.style.display = 'none';
            }
        });
    }

    // Clear any persisted file input values on load (replace with clone)
    function clearFileInputs() {
        try {
            document.querySelectorAll('input[type=file]').forEach(f => {
                try {
                    const clone = f.cloneNode(true);
                    f.parentNode.replaceChild(clone, f);
                } catch (e) {
                    try { f.value = ''; } catch (e) { }
                }
            });
            // reassign imageInput and attach handler
            imageInput = document.getElementById('modal-project-image');
            attachImageHandler();
        } catch (e) {
            // ignore
        }
    }

    // Some browsers restore form state via bfcache/pageshow; clear on pageshow too
    window.addEventListener('pageshow', () => {
        clearFileInputs();
        // also ensure previews are hidden
        try { if (imagePreview) { imagePreview.src = ''; imagePreview.style.display = 'none'; } } catch (e) { }
    });

    document.addEventListener('DOMContentLoaded', () => {
        clearFileInputs();
    });

    if (!openBtn || !modal) return; // nothing to do

    let timeout = null;

    function showModal() {
        // ensure inputs are cleared and preview reset each time modal opens
        try { form.reset(); } catch (e) { }
        if (imagePreview) { imagePreview.src = ''; imagePreview.style.display = 'none'; }
        // reattach handler in case input was replaced elsewhere
        imageInput = document.getElementById('modal-project-image');
        attachImageHandler();

        modal.style.display = 'block';
        if (nameInput) nameInput.focus();
    }
    function hideModal() {
        modal.style.display = 'none';
        // reset the whole form to clear file inputs and other values
        try {
            form.reset();
        } catch (e) {
            if (nameInput) nameInput.value = '';
            if (slugInput) slugInput.value = '';
            if (descInput) descInput.value = '';
            if (statusInput) statusInput.value = 'Sketching/Designing';
            if (completedAtInput) completedAtInput.value = '';
            if (imageInput) {
                try { imageInput.value = ''; } catch (e) { }
            }
        }

        // clear preview
        if (imagePreview) {
            imagePreview.src = '';
            imagePreview.style.display = 'none';
        }

        if (suggest) suggest.textContent = '';
        if (warnings) warnings.textContent = '';
        if (statusWrap) statusWrap.style.display = 'none';

        if (createBtn) {
            createBtn.disabled = false;
            createBtn.textContent = 'Create';
        }
    }

    function showSpinner(v) {
        if (!spinner) return;
        spinner.style.display = v ? 'inline-block' : 'none';
        statusWrap.style.display = 'block';
        if (v) spinner.className = 'spinner'; else spinner.className = '';
    }

    async function checkAvailability(suggested) {
        try {
            const res = await fetch('/api/projects/check_slug', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ project_slug: suggested })
            });
            return await res.json();
        } catch (e) {
            return { available: false };
        }
    }

    async function validate() {
        const name = nameInput ? nameInput.value : '';
        const providedSlug = slugInput && slugInput.value && slugInput.value.trim().length ? slugInput.value.trim() : null;
        if (!name && !providedSlug) {
            if (suggest) suggest.textContent = '';
            if (warnings) warnings.textContent = '';
            return;
        }
        showSpinner(true);
        try {
            const res = await fetch('/api/projects/validate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ name, project_slug: providedSlug })
            });
            const data = await res.json();
            if (!data) throw new Error('no data');
            showSpinner(false);
            if (data.suggested_slug && suggest) {
                suggest.textContent = 'Suggested URL slug: ' + data.suggested_slug;
            } else if (suggest) {
                suggest.textContent = '';
            }
            if (warnings) warnings.textContent = data.warnings && data.warnings.length ? data.warnings.join('; ') : '';

            // Now check availability
            showSpinner(true);
            const avail = await checkAvailability(data.suggested_slug);
            showSpinner(false);
            if (avail && avail.available) {
                if (suggest) { suggest.className = 'available'; suggest.textContent = suggest.textContent + ' (available)'; }
            } else {
                if (suggest) { suggest.className = 'unavailable'; suggest.textContent = suggest.textContent + ' (not available)'; }
            }
        } catch (e) {
            showSpinner(false);
            if (suggest) suggest.textContent = '';
            if (warnings) warnings.textContent = 'Validation failed';
        }
    }

    if (nameInput) nameInput.addEventListener('input', () => {
        clearTimeout(timeout);
        timeout = setTimeout(validate, 600);
    });
    if (slugInput) slugInput.addEventListener('input', () => {
        clearTimeout(timeout);
        timeout = setTimeout(validate, 600);
    });

    // Convert selected image to base64 when submitting, and show a preview resized
    async function imageFileToBase64Resized(file, maxDim = 600) {
        return new Promise((resolve, reject) => {
            const reader = new FileReader();
            reader.onload = () => {
                const img = new Image();
                img.onload = () => {
                    // Resize to maxDim preserving aspect
                    const canvas = document.createElement('canvas');
                    let { width, height } = img;
                    if (width > height) {
                        if (width > maxDim) {
                            height = Math.round((height *= maxDim / width));
                            width = maxDim;
                        }
                    } else {
                        if (height > maxDim) {
                            width = Math.round((width *= maxDim / height));
                            height = maxDim;
                        }
                    }
                    canvas.width = width;
                    canvas.height = height;
                    const ctx = canvas.getContext('2d');
                    ctx.drawImage(img, 0, 0, width, height);
                    const dataUrl = canvas.toDataURL('image/jpeg', 0.85);
                    resolve(dataUrl);
                };
                img.onerror = reject;
                img.src = reader.result;
            };
            reader.onerror = reject;
            reader.readAsDataURL(file);
        });
    }

    form.addEventListener('submit', async (ev) => {
        ev.preventDefault();
        createBtn.disabled = true;
        createBtn.textContent = 'Creating...';

        let imageB64 = null;
        if (imageInput && imageInput.files && imageInput.files.length) {
            try {
                imageB64 = await imageFileToBase64Resized(imageInput.files[0], 1200);
            } catch (e) {
                console.error('Image read error', e);
            }
        }

        const payload = {
            name: nameInput ? nameInput.value : '',
            project_slug: slugInput && slugInput.value && slugInput.value.trim() ? slugInput.value.trim() : undefined,
            description: descInput ? descInput.value : '',
            status: statusInput ? statusInput.value : 'Sketching/Designing',
            image: imageB64,
            completed_at: completedAtInput && completedAtInput.value ? completedAtInput.value : undefined
        };

        try {
            const res = await fetch('/api/projects', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            const data = await res.json();
            if (res.status === 201) {
                // redirect to project detail
                const slug = data.project_slug;
                const username = window.__USERNAME__ || '';
                window.location.href = `/projects/${username}/${slug}`;
            } else {
                if (warnings) warnings.textContent = data.error || 'Create failed';
                createBtn.disabled = false;
                createBtn.textContent = 'Create';
            }
        } catch (e) {
            if (warnings) warnings.textContent = 'Network error';
            createBtn.disabled = false;
            createBtn.textContent = 'Create';
        }
    });

    openBtn.addEventListener('click', showModal);
    closeBtn.addEventListener('click', hideModal);
    cancelBtn.addEventListener('click', hideModal);

    // Close modal when clicking outside
    window.addEventListener('click', (e) => {
        if (e.target === modal) hideModal();
    });

})();
