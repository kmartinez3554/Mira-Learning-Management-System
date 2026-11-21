const statisticsToggles = document.querySelectorAll('[data-student-toggle], [data-section-toggle]');

statisticsToggles.forEach((toggle) => {
    const targetId = toggle.getAttribute('aria-controls');
    const section = document.getElementById(targetId);

    toggle.addEventListener('click', () => {
        section.hidden = !section.hidden;

        // Keep the top and bottom buttons synchronized when they control the same section.
        statisticsToggles.forEach((button) => {
            if (button.getAttribute('aria-controls') === targetId) {
                button.textContent = section.hidden
                    ? button.dataset.showLabel || 'Show students'
                    : button.dataset.hideLabel || 'Hide students';
                button.setAttribute('aria-expanded', String(!section.hidden));
            }
        });
    });
});
