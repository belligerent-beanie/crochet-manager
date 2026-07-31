document.addEventListener('DOMContentLoaded', () => {
    const deleteButtons = document.querySelectorAll('.delete-btn');
    const editButtons = document.querySelectorAll('.edit-btn');

    const deleteModal = document.getElementById('delete-confirm-modal');
    const deleteMessage = document.getElementById('delete-confirm-message');
    const deleteCancel = document.getElementById('delete-cancel-btn');
    const deleteConfirm = document.getElementById('delete-confirm-btn');

    let pendingSlug = null;
    let pendingRow = null;

    function openDeleteModal(slug, row, name) {
        pendingSlug = slug;
        pendingRow = row;
        if (name) deleteMessage.textContent = `Delete project "${name}"? This cannot be undone.`;
        deleteModal.style.display = 'block';
    }
    function closeDeleteModal() {
        pendingSlug = null;
        pendingRow = null;
        deleteModal.style.display = 'none';
    }

    deleteButtons.forEach(btn => {
        btn.addEventListener('click', (e) => {
            const slug = btn.getAttribute('data-slug');
            const li = btn.closest('li');
            const name = li ? li.querySelector('h4').innerText : '';
            openDeleteModal(slug, li, name);
        });
    });

    deleteCancel.addEventListener('click', () => {
        closeDeleteModal();
    });

    deleteConfirm.addEventListener('click', async () => {
        if (!pendingSlug) return;
        try {
            const res = await fetch(`/api/projects/${encodeURIComponent(pendingSlug)}`, { method: 'DELETE' });
            const data = await res.json();
            if (res.status === 200) {
                if (pendingRow) pendingRow.remove();
                closeDeleteModal();
            } else {
                alert('Delete failed: ' + (data.error || 'unknown'));
            }
        } catch (e) {
            alert('Network error');
        }
    });

    editButtons.forEach(btn => {
        btn.addEventListener('click', (e) => {
            const slug = btn.getAttribute('data-slug');
            const username = window.__USERNAME__ || '';
            if (!slug) return;
            window.location.href = `/projects/${username}/${encodeURIComponent(slug)}`;
        });
    });

    // Close modal when clicking outside
    window.addEventListener('click', (e) => {
        if (e.target === deleteModal) closeDeleteModal();
    });

});
