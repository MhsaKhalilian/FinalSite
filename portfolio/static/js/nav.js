function fixNavOverlap() {
    const containers = document.querySelectorAll('.admin-container, .about-container, .shop-container, .comics-container, .comic-detail-container');
    const nav = document.querySelector('.nav');
    
    if (nav && containers.length > 0) {
        const navHeight = nav.offsetHeight;
        containers.forEach(container => {
            container.style.paddingTop = (navHeight + 20) + 'px';
        });
    }
}

document.addEventListener('DOMContentLoaded', fixNavOverlap);