// Modals - Image Lightbox Functions

function openImageLightbox(src, alt) {
    const lightbox = document.getElementById('imageLightbox');
    const img = document.getElementById('lightboxImage');
    img.src = src;
    img.alt = alt || 'Image';
    lightbox.classList.add('active');
}

function closeImageLightbox() {
    document.getElementById('imageLightbox').classList.remove('active');
}
