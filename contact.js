(() => {
  const button = document.querySelector(".copy-email");
  const email = document.querySelector("#email-address");
  const status = document.querySelector(".copy-status");
  if (!button || !email || !status || !navigator.clipboard?.writeText) return;

  button.hidden = false;
  button.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(email.textContent.trim());
      status.textContent = "Email address copied.";
    } catch {
      const selection = window.getSelection();
      if (selection) selection.selectAllChildren(email);
      status.textContent = "Copy the selected address using your device’s Copy command.";
    }
  });
})();
