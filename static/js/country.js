const countrySelect = document.getElementById("countrySelect");

let countryChart = null;

countrySelect.addEventListener("change", function () {

    const locationId = this.value;

    const results = document.getElementById("countryResults");
    const message = document.getElementById("countryMessage");

    if (!locationId) {
        results.style.display = "none";
        message.textContent = "";
        return;
    }

    message.textContent = "Loading country data...";

    fetch(`/api/country-trends/${locationId}`)

        .then(response => {
            if (!response.ok) {
                throw new Error("Unable to load country data.");
            }

            return response.json();
        })

        .then(data => {

            if (data.length === 0) {
                results.style.display = "none";
                message.textContent = "No COVID-19 records found for this country.";
                return;
            }

            const latest = [...data].reverse().find(
                item => item.total_cases > 0 || item.total_deaths > 0
            ) || data[data.length - 1];

            document.getElementById("countryCases").textContent =
                latest.total_cases.toLocaleString();

            document.getElementById("countryDeaths").textContent =
                latest.total_deaths.toLocaleString();

            results.style.display = "block";
            message.textContent = "";

            const dates = data.map(item => item.date);
            const cases = data.map(item => item.cases);
            const deaths = data.map(item => item.deaths);

            const ctx = document.getElementById("countryChart");

            if (countryChart) {
                countryChart.destroy();
            }

            countryChart = new Chart(ctx, {

                type: "line",

                data: {
                    labels: dates,

                    datasets: [
                        {
                            label: "New Cases",
                            data: cases,
                            borderColor: "#168b91",
                            backgroundColor: "rgba(22,139,145,0.10)",
                            fill: true,
                            tension: 0.3,
                            yAxisID: "y"
                        },
                        {
                            label: "New Deaths",
                            data: deaths,
                            borderColor: "#e17b65",
                            fill: false,
                            tension: 0.3,
                            yAxisID: "y1"
                        }
                    ]
                },

                options: {
                    responsive: true,
                    maintainAspectRatio: false,

                    interaction: {
                        mode: "index",
                        intersect: false
                    },

                    scales: {
                        y: {
                            beginAtZero: true,
                            position: "left"
                        },

                        y1: {
                            beginAtZero: true,
                            position: "right",
                            grid: {
                                drawOnChartArea: false
                            }
                        }
                    }
                }

            });

        })

        .catch(error => {
            console.error(error);
            message.textContent = "Unable to load country data. Please try again.";
        });

});