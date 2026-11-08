document.querySelectorAll('[data-student-toggle]').forEach((toggleStudents) => {
    const studentList = document.getElementById(toggleStudents.getAttribute('aria-controls'));

    toggleStudents.addEventListener('click', () => {
        studentList.hidden = !studentList.hidden;
        toggleStudents.textContent = studentList.hidden ? 'Show students' : 'Hide students';
        toggleStudents.setAttribute('aria-expanded', String(!studentList.hidden));
    });
});
