(() => {
    // Display the current saved roster.
    let students = new Map(
        JSON.parse(document.getElementById('initial-roster').textContent)
            .map(student => [student.id, student])
    );

    // Page controls and Bootstrap components.
    const input = document.getElementById('student-search');
    const picker = document.getElementById('student-picker');
    const dropdown = document.getElementById('student-dropdown');
    const options = document.getElementById('student-options');
    const searchStatus = document.getElementById('search-status');
    const roster = document.getElementById('roster-list');
    const emailButton = document.getElementById('add-by-email');
    const editor = document.getElementById('roster-editor');
    const searchUrl = editor.dataset.searchUrl;
    const updateUrl = editor.dataset.updateUrl;
    const csrfToken = editor.querySelector('[name=csrfmiddlewaretoken]').value;
    const confirmRemove = document.getElementById('confirm-remove');
    let saving = false;
    const modalElement = document.getElementById('remove-student-modal');
    const modal = bootstrap.Modal.getOrCreateInstance(modalElement);
    const toast = bootstrap.Toast.getOrCreateInstance(
        document.getElementById('roster-toast')
    );

    let pendingRemoval = null;
    let removalTrigger = null;
    let timer;
    let searchController;
    let searchVersion = 0;
    let candidates = [];

    function notify(message) {
        document.getElementById('roster-toast-message').textContent = message;
        toast.show();
    }

    function closeDropdown() {
        // Cancel old searches before closing the menu.
        clearTimeout(timer);
        searchController?.abort();
        searchVersion++;
        dropdown.hidden = true;
        dropdown.classList.remove('show');
        input.setAttribute('aria-expanded', 'false');
    }

    function matches(student) {
        const haystack = `${student.first_name} ${student.last_name} ${student.email}`.toLowerCase();
        return input.value
            .trim()
            .toLowerCase()
            .split(/\s+/)
            .every(term => haystack.includes(term));
    }

    // Render the saved roster with the current search filter.
    function renderRoster() {
        roster.replaceChildren();
        const visibleStudents = [...students.values()]
            .filter(matches)
            .sort((a, b) =>
                a.last_name.localeCompare(b.last_name) ||
                a.first_name.localeCompare(b.first_name) ||
                a.id - b.id
            );

        for (const student of visibleStudents) {
            const row = document.createElement('li');
            row.className = 'list-group-item';

            const wrapper = document.createElement('div');
            wrapper.className = 'd-flex align-items-center gap-3';

            const details = document.createElement('div');
            details.className = 'd-flex flex-column flex-sm-row justify-content-between flex-grow-1 gap-1 gap-sm-3 overflow-hidden';

            const name = document.createElement('span');
            name.className = 'fw-semibold text-break';
            name.textContent = student.name;

            const email = document.createElement('a');
            email.className = 'small text-break';
            email.href = `mailto:${student.email}`;
            email.textContent = student.email;

            const remove = document.createElement('button');
            remove.type = 'button';
            remove.className = 'btn btn-sm btn-outline-danger flex-shrink-0';
            remove.dataset.studentId = student.id;
            remove.setAttribute('aria-label', `Remove ${student.name}`);
            remove.textContent = '−';
            details.append(name, email);
            wrapper.append(details, remove);
            row.append(wrapper);
            roster.append(row);
        }

        if (!visibleStudents.length) {
            const empty = document.createElement('li');
            empty.className = 'list-group-item text-body-secondary';
            empty.textContent = students.size
                ? 'No roster students match your search.'
                : 'No students are enrolled in this course.';
            roster.append(empty);
        }
    }

    // Save one change, then display the server's roster.
    async function updateRoster(values) {
        if (saving) {
            return;
        }
        saving = true;
        emailButton.disabled = true;
        confirmRemove.disabled = true;
        closeDropdown();
        try {
            const response = await fetch(updateUrl, {
                method: 'POST',
                headers: { 'X-CSRFToken': csrfToken, Accept: 'application/json' },
                body: new URLSearchParams(values),
            });
            const data = await readResponse(response);
            students = new Map(data.students.map(student => [student.id, student]));
            renderRoster();
            modal.hide();
            notify(data.message);
        } catch (error) {
            notify(error instanceof TypeError ? 'Unable to connect. Please try again.' : error.message);
        } finally {
            saving = false;
            emailButton.disabled = false;
            confirmRemove.disabled = false;
        }
    }

    function addStudent(student) {
        updateRoster({ action: 'add', email: student.email });
    }

    // Read student data without changing enrollment.
    async function getData(params, signal) {
        const response = await fetch(`${searchUrl}?${params}`, {
            signal,
            headers: { Accept: 'application/json' },
        });

        return readResponse(response);
    }

    async function readResponse(response) {
        if (
            response.redirected ||
            !response.headers.get('content-type')?.includes('application/json')
        ) {
            throw new Error('Your session may have expired. Reload the page and sign in again.');
        }
        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || 'Unable to update the roster. Try again.');
        }
        return data;
    }

    function prepareSearch() {
        closeDropdown();
        candidates = [];
        options.replaceChildren();
        dropdown.hidden = false;
        dropdown.classList.add('show');
        input.setAttribute('aria-expanded', 'true');
        searchStatus.textContent = 'Looking up students…';
    }

    // Search students who are not enrolled.
    async function searchStudents() {
        const version = searchVersion;
        searchController = new AbortController();
        const params = new URLSearchParams({
            q: input.value.trim(),
        });

        try {
            const data = await getData(params, searchController.signal);
            // Ignore results from an outdated search.
            if (version !== searchVersion) {
                return;
            }
            candidates = data.students;
            options.replaceChildren();
            candidates.forEach((student, index) => {
                const option = document.createElement('button');
                option.type = 'button';
                option.className = 'dropdown-item text-wrap';
                option.id = `student-option-${index}`;
                option.setAttribute('role', 'option');
                option.textContent = `${student.name} — ${student.email}`;
                option.addEventListener('click', () => {
                    addStudent(student);
                    input.focus();
                    closeDropdown();
                });
                options.append(option);
            });

            searchStatus.textContent = data.has_more
                ? 'Showing the first 20 matches. Type to narrow results.'
                : candidates.length
                    ? `${candidates.length} available student(s).`
                    : 'No available students match your search.';
        } catch (error) {
            if (error.name === 'AbortError' || version !== searchVersion) {
                return;
            }
            searchStatus.textContent = 'Unable to load students. Type or focus the search to retry.';
            notify(error instanceof TypeError ? 'Unable to connect. Please try again.' : error.message);
        }
    }

    // The server validates the email and adds the student.
    function addByEmail() {
        updateRoster({ action: 'add', email: input.value.trim() });
    }

    // Open on focus and briefly delay searches while typing.
    input.addEventListener('focus', () => {
        prepareSearch();
        searchStudents();
    });
    input.addEventListener('input', () => {
        renderRoster();
        prepareSearch();
        timer = setTimeout(searchStudents, 250);
    });
    emailButton.addEventListener('click', addByEmail);

    // Close suggestions when focus or clicks leave the picker.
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

    // Keep input focus until mouse selection is processed.
    options.addEventListener('mousedown', event => event.preventDefault());

    // Confirm before removing course access.
    roster.addEventListener('click', event => {
        const button = event.target.closest('button[data-student-id]');
        if (!button || saving) {
            return;
        }
        pendingRemoval = students.get(Number(button.dataset.studentId));
        if (!pendingRemoval) {
            return;
        }
        removalTrigger = button;
        closeDropdown();
        document.getElementById('remove-description').textContent =
            `Remove ${pendingRemoval.name} (${pendingRemoval.email}) from the class? They will lose course access, but their submissions, quiz attempts, and grades won't be deleted.`;
        modal.show();
    });

    confirmRemove.addEventListener('click', () => {
        if (pendingRemoval) {
            updateRoster({ action: 'remove', student_id: pendingRemoval.id });
        }
    });

    // Return focus after the modal closes.
    modalElement.addEventListener('hidden.bs.modal', () => {
        pendingRemoval = null;
        if (removalTrigger?.isConnected) {
            removalTrigger.focus();
        } else {
            input.focus();
            closeDropdown();
        }
    });
})();
