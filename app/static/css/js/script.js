// ================================
// Auto Close Flash Messages
// ================================

setTimeout(() => {
    const alerts = document.querySelectorAll(".alert");

    alerts.forEach(alert => {
        alert.style.transition = "0.5s";
        alert.style.opacity = "0";

        setTimeout(() => {
            alert.remove();
        }, 500);
    });

}, 3000);


// ================================
// Delete Confirmation
// ================================

const deleteButtons = document.querySelectorAll(".btn-delete");

deleteButtons.forEach(button => {

    button.addEventListener("click", function (event) {

        const confirmDelete = confirm(
            "Are you sure you want to delete this employee?"
        );

        if (!confirmDelete) {
            event.preventDefault();
        }

    });

});


// ================================
// Search Employees
// ================================

const searchInput = document.getElementById("searchEmployee");

if (searchInput) {

    searchInput.addEventListener("keyup", function () {

        const value = this.value.toLowerCase();

        const rows = document.querySelectorAll("tbody tr");

        rows.forEach(row => {

            row.style.display =
                row.innerText.toLowerCase().includes(value)
                    ? ""
                    : "none";

        });

    });

}


// ================================
// Preview Employee Photo
// ================================

const photoInput = document.getElementById("photo");

if (photoInput) {

    photoInput.addEventListener("change", function () {

        const preview = document.getElementById("preview");

        if (this.files.length > 0) {

            preview.src = URL.createObjectURL(this.files[0]);
            preview.style.display = "block";

        }

    });

}


// ================================
// Toggle Password Visibility
// ================================

const passwordField = document.getElementById("password");
const togglePassword = document.getElementById("togglePassword");

if (passwordField && togglePassword) {

    togglePassword.addEventListener("click", () => {

        if (passwordField.type === "password") {

            passwordField.type = "text";
            togglePassword.innerHTML = "Hide";

        } else {

            passwordField.type = "password";
            togglePassword.innerHTML = "Show";

        }

    });

}


// ================================
// Form Validation
// ================================

const employeeForm = document.getElementById("employeeForm");

if (employeeForm) {

    employeeForm.addEventListener("submit", function (e) {

        const salary = document.getElementById("salary");

        if (salary && Number(salary.value) < 0) {

            alert("Salary cannot be negative.");

            e.preventDefault();

        }

    });

}