// ---- Loading spinner (1500ms) ----
(function initLoader() {
    const overlay = document.createElement('div');
    overlay.className = 'loading-overlay';
    overlay.setAttribute('aria-hidden', 'true');
    overlay.innerHTML = '<div class="spinner"></div>';
    document.body.appendChild(overlay);

    setTimeout(() => {
        overlay.style.opacity = '0';
        overlay.style.transition = 'opacity 0.3s ease';
        setTimeout(() => overlay.remove(), 300);
    }, 1500);
})();

// ---- Scroll: aggiunge .scrolled alla navbar ----
(function initNavbarScroll() {
    var nav = document.querySelector('.navbar');
    if (!nav) return;
    window.addEventListener('scroll', function() {
        nav.classList.toggle('scrolled', window.scrollY > 0);
    }, { passive: true });
})();

// ---- Tilt parallax sulle forecast card ----
document.querySelectorAll(".forecast-card").forEach((card) => {
    card.addEventListener("mousemove", (e) => {
        const rect = card.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;
        const cx = rect.width / 2;
        const cy = rect.height / 2;
        const ry = ((x - cx) / cx) * 10;
        const rx = -((y - cy) / cy) * 10;
        card.style.transform = `perspective(600px) rotateX(${rx}deg) rotateY(${ry}deg) translate(-3px, -3px)`;
    });
    card.addEventListener("mouseleave", () => {
        card.style.transform = "";
    });
});

// ---- Konami code easter egg ----
const KONAMI = [
    "ArrowUp", "ArrowUp",
    "ArrowDown", "ArrowDown",
    "ArrowLeft", "ArrowRight",
    "ArrowLeft", "ArrowRight",
    "b", "a",
];
let konamiProgress = 0;

document.addEventListener("keydown", (e) => {
    const expected = KONAMI[konamiProgress];
    const got = e.key.length === 1 ? e.key.toLowerCase() : e.key;
    if (got === expected) {
        konamiProgress++;
        if (konamiProgress === KONAMI.length) {
            triggerPartyMode();
            konamiProgress = 0;
        }
    } else {
        konamiProgress = got === KONAMI[0] ? 1 : 0;
    }
});

function triggerPartyMode() {
    if (document.body.classList.contains("party-mode")) return;
    document.body.classList.add("party-mode");

    const sticker = document.createElement("div");
    sticker.className = "party-sticker";
    sticker.textContent = "FESTA!!!";
    document.body.appendChild(sticker);

    setTimeout(() => {
        document.body.classList.remove("party-mode");
        sticker.remove();
    }, 5000);
}

// ---- Confirm modal for delete city ----
(() => {
    const modal = document.getElementById("delete-modal");
    if (!modal) return;

    const cityLabel = modal.querySelector(".modal-city");
    const cancelBtn = modal.querySelector("#modal-cancel");
    const confirmBtn = modal.querySelector("#modal-confirm");
    let pendingForm = null;

    function openModal(form, cityName) {
        pendingForm = form;
        if (cityLabel) cityLabel.textContent = cityName;
        modal.setAttribute("aria-hidden", "false");
        document.body.classList.add("modal-open");
        requestAnimationFrame(() => modal.classList.add("is-open"));
    }

    function closeModal() {
        modal.classList.remove("is-open");
        modal.setAttribute("aria-hidden", "true");
        document.body.classList.remove("modal-open");
        pendingForm = null;
    }

    document.querySelectorAll(".delete-city-form").forEach((form) => {
        form.addEventListener("submit", (e) => {
            e.preventDefault();
            const cityName =
                form.closest(".saved-city")?.querySelector("h3")?.textContent?.trim() ||
                "this city";
            openModal(form, cityName);
        });
    });

    cancelBtn?.addEventListener("click", closeModal);

    confirmBtn?.addEventListener("click", () => {
        const form = pendingForm;
        closeModal();
        if (form) form.submit();
    });

    // click sul backdrop chiude
    modal.addEventListener("click", (e) => {
        if (e.target === modal) closeModal();
    });

    // ESC chiude
    document.addEventListener("keydown", (e) => {
        if (e.key === "Escape" && modal.classList.contains("is-open")) {
            closeModal();
        }
    });
})();
