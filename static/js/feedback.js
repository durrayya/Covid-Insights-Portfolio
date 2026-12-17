document.addEventListener("DOMContentLoaded", function () {

    const form = document.getElementById("feedbackForm");
    const messageBox = document.getElementById("feedbackMessage");
    const submitButton = document.getElementById("submitFeedback");

    form.addEventListener("submit", async function (event) {

        event.preventDefault();

        const selectedRating =
            document.querySelector('input[name="rating"]:checked');

        if (!selectedRating) {
            messageBox.className = "error";
            messageBox.textContent = "Please select a rating.";
            return;
        }

        const feedbackData = {

            name: document.getElementById("name").value.trim(),

            email: document.getElementById("email").value.trim(),

            category: document.getElementById("category").value,

            rating: selectedRating.value,

            message: document.getElementById("message").value.trim()

        };

        submitButton.disabled = true;
        submitButton.textContent = "Submitting...";

        messageBox.className = "";
        messageBox.style.display = "none";

        try {

            const response = await fetch("/api/submit-feedback", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(feedbackData)

            });

            const result = await response.json();

            if (!response.ok || !result.success) {
                throw new Error(result.message || "Submission failed.");
            }

            messageBox.className = "success";
            messageBox.textContent = result.message;

            form.reset();

        }

        catch (error) {

            console.error("Feedback submission error:", error);

            messageBox.className = "error";
            messageBox.textContent = error.message;

        }

        finally {

            submitButton.disabled = false;
            submitButton.textContent = "Submit Feedback";

        }

    });

});