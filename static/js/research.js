// ======================================
// RESEARCH REQUEST SUBMISSION
// ======================================

const researchForm = document.getElementById("researchForm");
const researchMessage = document.getElementById("researchMessage");

researchForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const formData = Object.fromEntries(new FormData(researchForm));

    try {
        const response = await fetch("/api/research-request", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(formData)
        });

        const result = await response.json();

        researchMessage.style.display = "block";
        researchMessage.textContent = result.message;

        if (result.success) {
            researchMessage.style.background = "#dcfce7";
            researchMessage.style.color = "#166534";
            researchForm.reset();
        } else {
            researchMessage.style.background = "#fee2e2";
            researchMessage.style.color = "#991b1b";
        }

    } catch (error) {
        researchMessage.style.display = "block";
        researchMessage.textContent = "Unable to connect to the server.";
        researchMessage.style.background = "#fee2e2";
        researchMessage.style.color = "#991b1b";
    }
});


// ======================================
// CSV DATA DOWNLOAD
// ======================================

const downloadForm = document.getElementById("downloadForm");
const downloadMessage = document.getElementById("downloadMessage");

downloadForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const data = new FormData(downloadForm);
    const params = new URLSearchParams(data);

    const startDate = new Date(data.get("start_date"));
    const endDate = new Date(data.get("end_date"));

    if (startDate > endDate) {
        downloadMessage.style.display = "block";
        downloadMessage.textContent = "Start date cannot be after end date.";
        downloadMessage.style.background = "#fee2e2";
        downloadMessage.style.color = "#991b1b";
        return;
    }

    try {
        const response = await fetch("/research-download?" + params.toString());

        if (!response.ok) {
            const result = await response.json();
            throw new Error(result.error || "Download failed.");
        }

        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);

        const link = document.createElement("a");
        link.href = url;
        link.download = "covid_research_data.csv";

        document.body.appendChild(link);
        link.click();
        link.remove();

        window.URL.revokeObjectURL(url);

        downloadMessage.style.display = "block";
        downloadMessage.textContent = "Your CSV file has been downloaded successfully!";
        downloadMessage.style.background = "#dcfce7";
        downloadMessage.style.color = "#166534";

    } catch (error) {
        downloadMessage.style.display = "block";
        downloadMessage.textContent = error.message;
        downloadMessage.style.background = "#fee2e2";
        downloadMessage.style.color = "#991b1b";
    }
});