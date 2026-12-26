document.addEventListener("DOMContentLoaded", () => {
    const form = document.querySelector(".merge-form");
    if (!form) return;

    const ingredients = Array.from(form.querySelectorAll(".picker-item"));
    const slots = Array.from(form.querySelectorAll(".merge-slot"));
    const feedback = form.querySelector(".selection-feedback");
    const clearButton = form.querySelector("[data-clear-selection]");
    const selected = [];

    function renderSelection() {
        slots.forEach((slot, index) => {
            const ingredient = selected[index];
            const label = slot.querySelector(".slot-value");
            const icon = slot.querySelector(".slot-icon-image");
            label.textContent = ingredient ? ingredient.name : "Choose from below";
            icon.hidden = !ingredient || !ingredient.icon;
            icon.removeAttribute("src");
            if (ingredient && ingredient.icon) icon.src = ingredient.icon;
            slot.classList.toggle("is-filled", Boolean(ingredient));
            slot.setAttribute(
                "aria-label",
                ingredient
                    ? `Remove ${ingredient.name} from slot ${index + 1}`
                    : `Empty ingredient slot ${index + 1}`,
            );
        });

        ingredients.forEach((button) => {
            const isSelected = selected.some(
                (ingredient) => ingredient.id === button.dataset.ingredientId,
            );
            button.classList.toggle("is-selected", isSelected);
            button.disabled = isSelected || selected.length === slots.length;
        });

        feedback.textContent =
            selected.length === slots.length
                ? "Three ingredients selected. Ready to experiment."
                : `${slots.length - selected.length} more ingredient${slots.length - selected.length === 1 ? "" : "s"} needed.`;
    }

    ingredients.forEach((button) => {
        button.addEventListener("click", () => {
            if (selected.length >= slots.length) return;
            selected.push({
                id: button.dataset.ingredientId,
                name: button.dataset.ingredientName,
                icon: button.dataset.ingredientIcon,
            });

            const input = document.createElement("input");
            input.type = "hidden";
            input.name = "ingredients";
            input.value = button.dataset.ingredientId;
            form.appendChild(input);
            renderSelection();
        });
    });

    slots.forEach((slot, index) => {
        slot.addEventListener("click", () => {
            if (!selected[index]) return;
            selected.splice(index, 1);
            form.querySelectorAll('input[name="ingredients"]').forEach((input) => input.remove());
            selected.forEach((ingredient) => {
                const input = document.createElement("input");
                input.type = "hidden";
                input.name = "ingredients";
                input.value = ingredient.id;
                form.appendChild(input);
            });
            renderSelection();
        });
    });

    clearButton.addEventListener("click", () => {
        selected.length = 0;
        form.querySelectorAll('input[name="ingredients"]').forEach((input) => input.remove());
        renderSelection();
    });

    renderSelection();
});
