function setupStatisticsPicker(kind, allLabel) {
    const search = document.getElementById(`statistics-${kind}-search`);
    const availability = document.getElementById(`statistics-${kind}-status`);
    const selectedItem = document.getElementById(`statistics-${kind}`);
    const picker = document.getElementById(`statistics-${kind}-picker`);
    const dropdown = document.getElementById(`statistics-${kind}-list`);
    const items = JSON.parse(document.getElementById(`statistics-${kind}-options`).textContent);

    function closeDropdown() {
        dropdown.hidden = true;
        dropdown.classList.remove('show');
        search.setAttribute('aria-expanded', 'false');
    }

    function matchesAvailability(item) {
        return !availability || availability.value === 'all' ||
            (availability.value === 'open' && item.is_open) ||
            (availability.value === 'ended' && !item.is_open);
    }

    function addChoice(title, id) {
        const option = document.createElement('button');
        option.type = 'button';
        option.className = 'dropdown-item text-wrap';
        option.setAttribute('role', 'option');
        option.setAttribute('aria-selected', String(selectedItem.value === id));
        option.textContent = title;
        option.addEventListener('click', () => {
            selectedItem.value = id;
            search.value = id ? title : '';
            search.focus();
            closeDropdown();
        });
        dropdown.append(option);
    }

    function updateChoices() {
        const terms = search.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
        dropdown.replaceChildren();

        // This choice always stays available and clears both the query and selection.
        addChoice(allLabel, '');

        for (const item of items) {
            if (matchesAvailability(item) && terms.every(term => item.title.toLowerCase().includes(term))) {
                addChoice(item.title, item.id);
            }
        }

        dropdown.hidden = false;
        dropdown.classList.add('show');
        search.setAttribute('aria-expanded', 'true');
    }

    search.addEventListener('focus', updateChoices);
    search.addEventListener('click', updateChoices);
    search.addEventListener('input', () => {
        selectedItem.value = '';
        updateChoices();
    });
    if (availability) {
        availability.addEventListener('change', () => {
            const item = items.find(item => item.id === selectedItem.value);
            if (item && !matchesAvailability(item)) {
                selectedItem.value = '';
                search.value = '';
            }
            updateChoices();
            closeDropdown();
        });
    }

    // Keep the dropdown usable with the keyboard as well as the mouse.
    picker.addEventListener('keydown', event => {
        if (event.key === 'Escape') {
            event.preventDefault();
            search.focus();
            closeDropdown();
        } else if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
            event.preventDefault();
            if (dropdown.hidden) {
                updateChoices();
            }
            const options = [...dropdown.children];
            const current = options.indexOf(document.activeElement);
            const direction = event.key === 'ArrowDown' ? 1 : -1;
            const next = current < 0 ? (direction === 1 ? 0 : options.length - 1) :
                (current + direction + options.length) % options.length;
            options[next].focus();
        }
    });

    document.addEventListener('click', event => {
        if (!picker.contains(event.target)) {
            closeDropdown();
        }
    });
    picker.addEventListener('focusout', event => {
        if (!picker.contains(event.relatedTarget)) {
            closeDropdown();
        }
    });
}

setupStatisticsPicker('quiz', 'All matching quizzes');

