console.log("Vaccination Analysis initialized!");

let vaccinationProgressChart = null;
let dailyVaccinationChart = null;

document.addEventListener("DOMContentLoaded", function () {

    const countrySelect = document.getElementById("vaccinationCountry");

    const message = document.getElementById("vaccinationMessage");

    const totalVaccinationsElement =
        document.getElementById("totalVaccinations");

    const peopleVaccinatedElement =
        document.getElementById("peopleVaccinated");

    const fullyVaccinatedElement =
        document.getElementById("fullyVaccinated");

    const totalBoostersElement =
        document.getElementById("totalBoosters");


    function formatNumber(value) {

        if (value === null || value === undefined) {
            return "N/A";
        }

        return Number(value).toLocaleString("en-US");
    }


    function getLatestValue(data, key) {

        for (let i = data.length - 1; i >= 0; i--) {

            const value = data[i][key];

            if (value !== null && value !== undefined) {
                return value;
            }

        }

        return null;
    }


    function destroyCharts() {

        if (vaccinationProgressChart) {
            vaccinationProgressChart.destroy();
            vaccinationProgressChart = null;
        }

        if (dailyVaccinationChart) {
            dailyVaccinationChart.destroy();
            dailyVaccinationChart = null;
        }

    }


    function resetStatistics() {

        totalVaccinationsElement.textContent = "--";
        peopleVaccinatedElement.textContent = "--";
        fullyVaccinatedElement.textContent = "--";
        totalBoostersElement.textContent = "--";

    }


    countrySelect.addEventListener("change", async function () {

        const locationId = countrySelect.value;

        destroyCharts();
        resetStatistics();

        if (!locationId) {

            message.textContent =
                "Select a country to view vaccination statistics.";

            return;
        }

        message.textContent = "Loading vaccination data...";


        try {

            const response = await fetch(
                `/api/vaccination-trends/${locationId}`
            );

            if (!response.ok) {
                throw new Error("Unable to retrieve vaccination data.");
            }

            const data = await response.json();

            if (!Array.isArray(data) || data.length === 0) {
                throw new Error("No vaccination data available.");
            }


            // Latest available statistics

            totalVaccinationsElement.textContent =
                formatNumber(getLatestValue(data, "total_vaccinations"));

            peopleVaccinatedElement.textContent =
                formatNumber(getLatestValue(data, "people_vaccinated"));

            fullyVaccinatedElement.textContent =
                formatNumber(getLatestValue(data, "fully_vaccinated"));

            totalBoostersElement.textContent =
                formatNumber(getLatestValue(data, "boosters"));


            // Chart labels

            const dates = data.map(item => item.date);


            // Vaccination progress chart

            vaccinationProgressChart = new Chart(
                document.getElementById("vaccinationProgressChart"),
                {

                    type: "line",

                    data: {

                        labels: dates,

                        datasets: [

                            {
                                label: "People Vaccinated",

                                data: data.map(
                                    item => item.people_vaccinated
                                ),

                                borderColor: "#168b91",
                                backgroundColor: "rgba(22,139,145,0.10)",

                                borderWidth: 3,
                                pointRadius: 0,
                                tension: 0.3,
                                fill: true
                            },

                            {
                                label: "Fully Vaccinated",

                                data: data.map(
                                    item => item.fully_vaccinated
                                ),

                                borderColor: "#e17b65",
                                backgroundColor: "rgba(225,123,101,0.08)",

                                borderWidth: 3,
                                pointRadius: 0,
                                tension: 0.3,
                                fill: false
                            }

                        ]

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
                            }

                        },

                        scales: {

                            x: {
                                type: "category",

                                ticks: {
                                    maxTicksLimit: 12
                                }
                            },

                            y: {
                                type: "linear",
                                beginAtZero: true,

                                ticks: {
                                    callback: function (value) {
                                        return Number(value)
                                            .toLocaleString("en-US");
                                    }
                                }
                            }

                        }

                    }

                }
            );


            // Daily new vaccinations chart

            dailyVaccinationChart = new Chart(
                document.getElementById("dailyVaccinationChart"),
                {

                    type: "bar",

                    data: {

                        labels: dates,

                        datasets: [

                            {
                                label: "New Vaccinations",

                                data: data.map(
                                    item => item.new_vaccinations
                                ),

                                backgroundColor: "rgba(22,139,145,0.65)",

                                borderColor: "#168b91",
                                borderWidth: 1,

                                borderRadius: 3
                            }

                        ]

                    },

                    options: {

                        responsive: true,
                        maintainAspectRatio: false,

                        plugins: {

                            legend: {
                                display: false
                            }

                        },

                        scales: {

                            x: {
                                type: "category",

                                ticks: {
                                    maxTicksLimit: 12
                                }
                            },

                            y: {
                                type: "linear",
                                beginAtZero: true,

                                ticks: {
                                    callback: function (value) {
                                        return Number(value)
                                            .toLocaleString("en-US");
                                    }
                                }
                            }

                        }

                    }

                }
            );


            message.textContent =
                "Vaccination data loaded successfully!";

        }

        catch (error) {

            console.error("Vaccination error:", error);

            message.textContent =
                "Unable to load vaccination data: " + error.message;

            destroyCharts();
            resetStatistics();

        }

    });

});