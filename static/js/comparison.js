console.log("Country Comparison initialized!");

let casesChart = null;
let deathsChart = null;

document.addEventListener("DOMContentLoaded", function () {

    const compareButton = document.getElementById("compareButton");
    const countryASelect = document.getElementById("countryA");
    const countryBSelect = document.getElementById("countryB");
    const message = document.getElementById("comparisonMessage");
    const results = document.getElementById("comparisonResults");

    if (!compareButton || !countryASelect || !countryBSelect) {
        console.error("Comparison page elements are missing.");
        return;
    }

    compareButton.addEventListener("click", async function () {

        const countryA = countryASelect.value;
        const countryB = countryBSelect.value;

        if (!countryA || !countryB) {
            message.textContent = "Please select both countries.";
            results.style.display = "none";
            return;
        }

        if (countryA === countryB) {
            message.textContent = "Please select two different countries.";
            results.style.display = "none";
            return;
        }

        if (typeof Chart === "undefined") {
            message.textContent = "Chart.js could not be loaded.";
            console.error("Chart.js is missing.");
            return;
        }

        message.textContent = "Loading comparison...";
        compareButton.disabled = true;

        try {

            const response = await fetch(
                `/api/compare/${countryA}/${countryB}`
            );

            if (!response.ok) {
                throw new Error(`API error: ${response.status}`);
            }

            const data = await response.json();
console.log("Selected country IDs:", countryA, countryB);
console.log("API response:", data);
            if (!Array.isArray(data) || data.length === 0) {
                throw new Error("No comparison data available.");
            }

            // Identify both countries
            const countries = [...new Set(
                data.map(item => item.country)
            )];

            if (countries.length !== 2) {
                throw new Error("The API did not return data for both countries.");
            }

            // Create a common date list
            const dates = [...new Set(
                data.map(item => String(item.date).substring(0, 10))
            )].sort();

            const colors = ["#168b91", "#e17b65"];

            const casesDatasets = [];
            const deathsDatasets = [];

            countries.forEach((country, index) => {

                const countryData = data.filter(
                    item => item.country === country
                );

                const records = {};

                countryData.forEach(item => {
                    const date = String(item.date).substring(0, 10);
                    records[date] = item;
                });

                casesDatasets.push({
                    label: country,
                    data: dates.map(date =>
                        records[date] ? Number(records[date].cases) : null
                    ),
                    borderColor: colors[index],
                    backgroundColor: colors[index],
                    borderWidth: 3,
                    pointRadius: 0,
                    pointHoverRadius: 5,
                    tension: 0.3,
                    spanGaps: true
                });

                deathsDatasets.push({
                    label: country,
                    data: dates.map(date =>
                        records[date] ? Number(records[date].deaths) : null
                    ),
                    borderColor: colors[index],
                    backgroundColor: colors[index],
                    borderWidth: 3,
                    pointRadius: 0,
                    pointHoverRadius: 5,
                    tension: 0.3,
                    spanGaps: true
                });

            });

            // Show chart section
            results.style.display = "block";

            // Remove previous charts
            if (casesChart) {
                casesChart.destroy();
                casesChart = null;
            }

            if (deathsChart) {
                deathsChart.destroy();
                deathsChart = null;
            }

            // Chart options - category axis, NOT time axis
            const chartOptions = {
                responsive: true,
                maintainAspectRatio: false,

                interaction: {
                    mode: "index",
                    intersect: false
                },

                plugins: {
                    legend: {
                        position: "top",
                        labels: {
                            usePointStyle: true,
                            padding: 20,
                            color: "#536579"
                        }
                    },

                    tooltip: {
                        backgroundColor: "#102a43",
                        padding: 12,

                        callbacks: {
                            label: function (context) {
                                const value = context.parsed.y;

                                return context.dataset.label + ": " +
                                    (value === null
                                        ? "No data"
                                        : value.toLocaleString("en-US"));
                            }
                        }
                    }
                },

                scales: {
                    x: {
                        type: "category",

                        grid: {
                            display: false
                        },

                        ticks: {
                            maxTicksLimit: 12,
                            color: "#8190a0"
                        }
                    },

                    y: {
                        type: "linear",
                        beginAtZero: true,

                        ticks: {
                            color: "#8190a0",

                            callback: function (value) {
                                return Number(value).toLocaleString("en-US");
                            }
                        },

                        grid: {
                            color: "#edf1f5"
                        }
                    }
                }
            };

            // Cases chart
            const casesCanvas = document.getElementById("casesComparisonChart");

            casesChart = new Chart(casesCanvas, {
                type: "line",
                data: {
                    labels: dates,
                    datasets: casesDatasets
                },
                options: chartOptions
            });

            // Deaths chart
            const deathsCanvas = document.getElementById("deathsComparisonChart");

            deathsChart = new Chart(deathsCanvas, {
                type: "line",
                data: {
                    labels: dates,
                    datasets: deathsDatasets
                },
                options: chartOptions
            });

            message.textContent = "Comparison loaded successfully!";

        } catch (error) {

            console.error("Comparison error:", error);

            message.textContent =
                "Unable to load comparison: " + error.message;

            results.style.display = "none";

        } finally {
            compareButton.disabled = false;
        }

    });

});