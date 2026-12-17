console.log("Mobility Trends initialized!");

let mobilityChart = null;

document.addEventListener("DOMContentLoaded", function () {

    const countrySelect = document.getElementById("mobilityCountry");
    const message = document.getElementById("mobilityMessage");

    function formatValue(value) {
        if (value === null || value === undefined) {
            return "N/A";
        }

        return Number(value).toFixed(1) + "%";
    }

    function latestValue(data, key) {
        for (let i = data.length - 1; i >= 0; i--) {
            if (data[i][key] !== null && data[i][key] !== undefined) {
                return data[i][key];
            }
        }
        return null;
    }

    function resetStatistics() {
        document.getElementById("retailValue").textContent = "--";
        document.getElementById("groceryValue").textContent = "--";
        document.getElementById("parksValue").textContent = "--";
        document.getElementById("transitValue").textContent = "--";
        document.getElementById("workplaceValue").textContent = "--";
        document.getElementById("residentialValue").textContent = "--";
    }

    function destroyChart() {
        if (mobilityChart) {
            mobilityChart.destroy();
            mobilityChart = null;
        }
    }

    countrySelect.addEventListener("change", async function () {

        const locationId = countrySelect.value;

        const countryName =
            countrySelect.options[countrySelect.selectedIndex].text;

        destroyChart();
        resetStatistics();

        if (!locationId) {
            message.textContent =
                "Select a country to explore mobility trends.";
            return;
        }

        message.textContent = "Loading mobility data...";

        try {

            const response = await fetch(
                `/api/mobility-trends/${locationId}`
            );

            if (!response.ok) {
                throw new Error("Unable to retrieve mobility data.");
            }

            const data = await response.json();

            // Handle countries without mobility records
            if (!Array.isArray(data) || data.length === 0) {

                message.textContent =
                    `Mobility data is not available for ${countryName}. Please select another country.`;

                return;
            }

            // Update statistics
            document.getElementById("retailValue").textContent =
                formatValue(latestValue(data, "retail_recreation"));

            document.getElementById("groceryValue").textContent =
                formatValue(latestValue(data, "grocery_pharmacy"));

            document.getElementById("parksValue").textContent =
                formatValue(latestValue(data, "parks"));

            document.getElementById("transitValue").textContent =
                formatValue(latestValue(data, "transit_stations"));

            document.getElementById("workplaceValue").textContent =
                formatValue(latestValue(data, "workplaces"));

            document.getElementById("residentialValue").textContent =
                formatValue(latestValue(data, "residential"));

            // Prepare chart categories
            const categories = [
                {
                    label: "Retail & Recreation",
                    key: "retail_recreation",
                    color: "#168b91"
                },
                {
                    label: "Grocery & Pharmacy",
                    key: "grocery_pharmacy",
                    color: "#e17b65"
                },
                {
                    label: "Parks",
                    key: "parks",
                    color: "#7c6bc4"
                },
                {
                    label: "Transit Stations",
                    key: "transit_stations",
                    color: "#d5a13b"
                },
                {
                    label: "Workplaces",
                    key: "workplaces",
                    color: "#4779bd"
                },
                {
                    label: "Residential",
                    key: "residential",
                    color: "#d16a9c"
                }
            ];

            const datasets = categories.map(category => ({
                label: category.label,
                data: data.map(item => item[category.key]),
                borderColor: category.color,
                backgroundColor: category.color,
                borderWidth: 2,
                pointRadius: 0,
                pointHoverRadius: 5,
                tension: 0.3,
                spanGaps: true
            }));

            const canvas = document.getElementById("mobilityChart");

            if (typeof Chart === "undefined" || !canvas) {
                throw new Error("Chart.js or chart canvas is unavailable.");
            }

            // Create chart
            mobilityChart = new Chart(canvas, {

                type: "line",

                data: {
                    labels: data.map(item => item.date),
                    datasets: datasets
                },

                options: {

                    responsive: true,
                    maintainAspectRatio: false,

                    interaction: {
                        intersect: false,
                        mode: "index"
                    },

                    plugins: {
                        legend: {
                            position: "top"
                        },

                        tooltip: {
                            callbacks: {
                                label: function (context) {
                                    const value = context.parsed.y;

                                    return context.dataset.label + ": " +
                                        (value === null
                                            ? "No data"
                                            : value.toFixed(1) + "%");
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
                                maxTicksLimit: 12
                            }
                        },

                        y: {
                            title: {
                                display: true,
                                text: "Change from baseline (%)"
                            }
                        }
                    }
                }
            });

            message.textContent =
                `Mobility data loaded successfully for ${countryName}!`;

        }

        catch (error) {

            console.error("Mobility API error:", error);

            message.textContent =
                "Unable to retrieve mobility data. Please try again.";

        }

    });

});