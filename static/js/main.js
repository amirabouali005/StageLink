// JavaScript de StageLink : menu mobile, confirmations, validation côté client.

// 1. Menu sur smartphone
const navToggle = document.getElementById("navToggle");
const navLinks = document.getElementById("navLinks");
if (navToggle) {
  navToggle.addEventListener("click", () => {
    const open = navLinks.classList.toggle("open");
    navToggle.setAttribute("aria-expanded", open);
  });
}

// 2. Confirmation avant une suppression (formulaires avec data-confirm)
document.querySelectorAll("form[data-confirm]").forEach((form) => {
  form.addEventListener("submit", (event) => {
    if (!confirm(form.dataset.confirm)) event.preventDefault();
  });
});

// 3. Inscription : afficher les champs étudiant ou entreprise selon le choix
const registerForm = document.getElementById("registerForm");
if (registerForm) {
  const updateSections = () => {
    const role = registerForm.querySelector("input[name=role]:checked").value;
    registerForm.querySelectorAll("[data-role-section]").forEach((section) => {
      const active = section.dataset.roleSection === role;
      section.hidden = !active;
      section.querySelectorAll("input").forEach((input) => (input.required = active));
    });
  };
  registerForm.querySelectorAll("input[name=role]").forEach((radio) => radio.addEventListener("change", updateSections));
  updateSections();
}

// 4. Validation côté client (le serveur revalide toujours)
document.querySelectorAll("form[data-validate]").forEach((form) => {
  form.addEventListener("submit", (event) => {
    const messages = [];
    form.querySelectorAll("input, select, textarea").forEach((field) => {
      if (field.willValidate && !field.checkValidity()) {
        const label = form.querySelector(`label[for=${field.id}]`);
        messages.push((label ? label.textContent.replace("*", "").trim() : field.name) + " : " + field.validationMessage);
      }
    });
    const pwd = form.querySelector("#password");
    const confirmPwd = form.querySelector("#confirm_password");
    if (pwd && confirmPwd && pwd.value !== confirmPwd.value) messages.push("Les mots de passe ne sont pas identiques.");
    if (pwd && pwd.autocomplete === "new-password" && !(/[A-Za-z]/.test(pwd.value) && /\d/.test(pwd.value)))
      messages.push("Le mot de passe doit contenir au moins une lettre et un chiffre.");

    const old = form.querySelector(".client-errors");
    if (old) old.remove();
    if (messages.length) {
      event.preventDefault();
      const box = document.createElement("div");
      box.className = "alert alert-danger client-errors";
      box.setAttribute("role", "alert");
      box.innerHTML = "<ul>" + messages.map((m) => "<li></li>").join("") + "</ul>";
      box.querySelectorAll("li").forEach((li, i) => (li.textContent = messages[i]));
      form.prepend(box);
      box.scrollIntoView({ behavior: "smooth", block: "center" });
    }
  });
});
