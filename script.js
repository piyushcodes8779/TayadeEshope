/* ==========================================================================
   TayadeEshop Client-Side JavaScript
   ========================================================================== */

document.addEventListener("DOMContentLoaded", function () {
  // 1. Bootstrap form validation + password match check on signup
  const forms = document.querySelectorAll(".needs-validation");
  forms.forEach(function (form) {
    form.addEventListener("submit", function (event) {
      const passwordInput = form.querySelector("#password");
      const confirmInput = form.querySelector("#confirm_password");

      if (passwordInput && confirmInput) {
        if (passwordInput.value !== confirmInput.value) {
          confirmInput.setCustomValidity("Passwords do not match.");
        } else {
          confirmInput.setCustomValidity("");
        }
      }

      if (!form.checkValidity()) {
        event.preventDefault();
        event.stopPropagation();
      }
      form.classList.add("was-validated");
    });
  });

  // Reset confirm password validity dynamically while typing
  const signupPassword = document.getElementById("password");
  const signupConfirm = document.getElementById("confirm_password");
  if (signupPassword && signupConfirm) {
    const syncPasswordMatch = function () {
      if (signupConfirm.value && signupPassword.value !== signupConfirm.value) {
        signupConfirm.setCustomValidity("Passwords do not match.");
      } else {
        signupConfirm.setCustomValidity("");
      }
    };
    signupPassword.addEventListener("input", syncPasswordMatch);
    signupConfirm.addEventListener("input", syncPasswordMatch);
  }

  // 2. Toggle password visibility buttons
  const toggleButtons = document.querySelectorAll("[data-toggle-password]");
  toggleButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      const targetId = btn.getAttribute("data-toggle-password");
      const input = document.getElementById(targetId);
      const icon = btn.querySelector("i");
      if (!input) return;

      if (input.type === "password") {
        input.type = "text";
        if (icon) {
          icon.classList.remove("bi-eye");
          icon.classList.add("bi-eye-slash");
        }
      } else {
        input.type = "password";
        if (icon) {
          icon.classList.remove("bi-eye-slash");
          icon.classList.add("bi-eye");
        }
      }
    });
  });

  // 3. Live total price calculation on Product Details page
  const qtyInput = document.getElementById("quantity");
  const totalDisplay = document.getElementById("live-total-price");
  if (qtyInput && totalDisplay) {
    const unitPrice = parseFloat(qtyInput.getAttribute("data-unit-price")) || 0;

    const updateTotal = function () {
      let qty = parseInt(qtyInput.value, 10);
      if (isNaN(qty) || qty < 1) qty = 1;
      if (qty > 10) qty = 10;
      const total = Math.round(unitPrice * qty);
      totalDisplay.textContent = "₹" + total.toLocaleString("en-IN");
    };

    qtyInput.addEventListener("input", updateTotal);
    qtyInput.addEventListener("change", updateTotal);
    updateTotal();
  }
});
