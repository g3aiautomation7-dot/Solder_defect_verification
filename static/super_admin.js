
// TEMPORARY LOCK COUNTDOWN

const countdownElement = document.getElementById("lockCountdown");

if (countdownElement) {
    let remainingSeconds = parseInt(countdownElement.textContent, 10);

    const countdownInterval = setInterval(() => {
        remainingSeconds--;

        countdownElement.textContent = Math.max(remainingSeconds, 0);

        if (remainingSeconds <= 0) {
            clearInterval(countdownInterval);
            window.location.reload();
        }
    }, 1000);
}


// SUPER ADMIN UNLOCK MODAL

const unlockModal = document.getElementById("superAdminUnlockModal");
const superAdminPassword = document.getElementById("superAdminPassword");
const unlockMessage = document.getElementById("superAdminUnlockMessage");
const unlockButton = document.getElementById("superAdminUnlockBtn");


// Modal opening function
window.openSuperAdminUnlockModal = function () {
    unlockModal.style.display = "flex";
    superAdminPassword.value = "";
    unlockMessage.style.display = "none";
    superAdminPassword.focus();
};


// SUPER ADMIN PASSWORD VERIFICATION

unlockButton.addEventListener("click", async () => {
    const password = superAdminPassword.value;

    if (!password) {
        unlockMessage.textContent = "Please enter the Super Admin password.";
        unlockMessage.style.display = "block";
        return;
    }

    unlockButton.disabled = true;
    unlockButton.textContent = "Verifying...";

    try {
        const response = await fetch("/api/super-admin-unlock", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                password: password
            })
        });

        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error(result.message || "Unlock failed.");
        }

        window.location.reload();

    } catch (error) {
        unlockMessage.textContent = error.message;
        unlockMessage.style.display = "block";

    } finally {
        unlockButton.disabled = false;
        unlockButton.textContent = "Unlock System";
    }
});


// CHECK FOR WINDOWS SUPER ADMIN SHORTCUT

setInterval(async () => {
    try {
        const response = await fetch("/api/super-admin-hotkey-status");

        if (!response.ok) return;

        const result = await response.json();

        if (result.hotkey_pressed) {
            console.log("[HOTKEY DEBUG] Browser detected shortcut event.");

            console.log(
                "[HOTKEY DEBUG] Modal function:",
                typeof window.openSuperAdminUnlockModal
            );

            window.openSuperAdminUnlockModal();
        }

    } catch (error) {
        console.error("Super Admin shortcut check failed:", error);
    }
}, 500);
