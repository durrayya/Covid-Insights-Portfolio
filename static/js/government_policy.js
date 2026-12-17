console.log("Government Policy Analysis initialized!");

let stringencyChart = null;
let closureChart = null;
let healthPolicyChart = null;


document.addEventListener("DOMContentLoaded", function () {

    const countrySelect = document.getElementById("policyCountry");

    const message = document.getElementById("policyMessage");


    // Format numbers

    function formatNumber(value) {

        if (value === null || value === undefined) {
            return "N/A";
        }

        return Number(value).toFixed(2);

    }


    // Get latest non-null value

    function latestValue(data, key) {

        for (let i = data.length - 1; i >= 0; i--) {

            if (data[i][key] !== null &&
                data[i][key] !== undefined) {

                return data[i][key];

            }

        }

        return null;

    }


    // Destroy old charts

    function destroyCharts() {

        if (stringencyChart) {
            stringencyChart.destroy();
            stringencyChart = null;
        }

        if (closureChart) {
            closureChart.destroy();
            closureChart = null;
        }

        if (healthPolicyChart) {
            healthPolicyChart.destroy();
            healthPolicyChart = null;
        }

    }


    // Common chart options

    function chartOptions() {

        return {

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
                    },

                    grid: {
                        display: false
                    }

                },

                y: {
                    type: "linear",

                    beginAtZero: true

                }

            }

        };

    }


    // Country selection

    countrySelect.addEventListener("change", async function () {

        const locationId = countrySelect.value;

        destroyCharts();

        document.getElementById("stringencyValue").textContent = "--";

        document.getElementById("containmentValue").textContent = "--";

        document.getElementById("schoolValue").textContent = "--";


        if (!locationId) {

            message.textContent =
                "Select a country to explore government policies.";

            return;

        }


        message.textContent = "Loading government policy data...";


        try {

            const response = await fetch(
                `/api/government-policy/${locationId}`
            );


            if (!response.ok) {

                throw new Error("Unable to retrieve government policy data.");

            }


            const data = await response.json();


            if (!Array.isArray(data) || data.length === 0) {

                throw new Error("No government policy data available.");

            }


            // Update statistics

            document.getElementById("stringencyValue").textContent =
                formatNumber(latestValue(data, "stringency_index"));


            document.getElementById("containmentValue").textContent =
                formatNumber(latestValue(data, "containment_health_index"));


            document.getElementById("schoolValue").textContent =
                formatNumber(latestValue(data, "school_closing"));


            const dates = data.map(item => item.date);


            // 1. STRINGENCY CHART

            stringencyChart = new Chart(
                document.getElementById("stringencyChart"),
                {

                    type: "line",

                    data: {

                        labels: dates,

                        datasets: [

                            {
                                label: "Stringency Index",

                                data: data.map(
                                    item => item.stringency_index
                                ),

                                borderColor: "#168b91",

                                backgroundColor: "rgba(22,139,145,0.10)",

                                borderWidth: 3,

                                pointRadius: 0,

                                tension: 0.3,

                                fill: true
                            },

                            {
                                label: "Containment & Health Index",

                                data: data.map(
                                    item => item.containment_health_index
                                ),

                                borderColor: "#e17b65",

                                borderWidth: 3,

                                pointRadius: 0,

                                tension: 0.3,

                                fill: false
                            }

                        ]

                    },

                    options: chartOptions()

                }

            );


            // 2. SCHOOL AND WORKPLACE CLOSURE CHART

            closureChart = new Chart(
                document.getElementById("closureChart"),
                {

                    type: "line",

                    data: {

                        labels: dates,

                        datasets: [

                            {
                                label: "School Closing",

                                data: data.map(
                                    item => item.school_closing
                                ),

                                borderColor: "#168b91",

                                borderWidth: 2,

                                pointRadius: 0,

                                tension: 0.3
                            },

                            {
                                label: "Workplace Closing",

                                data: data.map(
                                    item => item.workplace_closing
                                ),

                                borderColor: "#e17b65",

                                borderWidth: 2,

                                pointRadius: 0,

                                tension: 0.3
                            }

                        ]

                    },

                    options: chartOptions()

                }

            );


            // 3. PUBLIC HEALTH POLICY CHART

            healthPolicyChart = new Chart(
                document.getElementById("healthPolicyChart"),
                {

                    type: "line",

                    data: {

                        labels: dates,

                        datasets: [

                            {
                                label: "Testing Policy",

                                data: data.map(
                                    item => item.testing_policy
                                ),

                                borderColor: "#168b91",

                                borderWidth: 2,

                                pointRadius: 0,

                                tension: 0.3
                            },

                            {
                                label: "Contact Tracing",

                                data: data.map(
                                    item => item.contact_tracing
                                ),

                                borderColor: "#e17b65",

                                borderWidth: 2,

                                pointRadius: 0,

                                tension: 0.3
                            },

                            {
                                label: "Facial Coverings",

                                data: data.map(
                                    item => item.facial_coverings
                                ),

                                borderColor: "#7c6bc4",

                                borderWidth: 2,

                                pointRadius: 0,

                                tension: 0.3
                            },

                            {
                                label: "Vaccination Policy",

                                data: data.map(
                                    item => item.vaccination_policy
                                ),

                                borderColor: "#d5a13b",

                                borderWidth: 2,

                                pointRadius: 0,

                                tension: 0.3
                            }

                        ]

                    },

                    options: chartOptions()

                }

            );


            message.textContent =
                "Government policy data loaded successfully!";


        }

        catch (error) {

            console.error("Government Policy Error:", error);

            message.textContent =
                "Unable to load policy data: " + error.message;

            destroyCharts();

        }

    });

});