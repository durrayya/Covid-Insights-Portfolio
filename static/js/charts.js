console.log("COVID Insights Global Charts initialized!");

document.addEventListener("DOMContentLoaded", function () {

    const chartCanvas = document.getElementById("globalTrendsChart");

    // Only run on pages containing the global chart
    if (!chartCanvas) {
        console.log("Global trends chart not present on this page.");
        return;
    }

    if (typeof Chart === "undefined") {
        console.error("Chart.js library not loaded!");
        return;
    }

    // Load global COVID data
    fetch("/api/global-trends")

        .then(response => {
            if (!response.ok) {
                throw new Error("Unable to retrieve global COVID data.");
            }

            return response.json();
        })

        .then(data => {

            console.log("Global COVID data received:", data);

            if (!Array.isArray(data) || data.length === 0) {
                throw new Error("No global COVID data available.");
            }

            const months = data.map(item => item.month);
            const cases = data.map(item => Number(item.cases) || 0);
            const deaths = data.map(item => Number(item.deaths) || 0);

            const ctx = chartCanvas.getContext("2d");

            // Cases gradient
            const casesGradient = ctx.createLinearGradient(0, 0, 0, 400);

            casesGradient.addColorStop(0, "rgba(22, 139, 145, 0.25)");
            casesGradient.addColorStop(1, "rgba(22, 139, 145, 0.01)");

            // Deaths gradient
            const deathsGradient = ctx.createLinearGradient(0, 0, 0, 400);

            deathsGradient.addColorStop(0, "rgba(225, 123, 101, 0.15)");
            deathsGradient.addColorStop(1, "rgba(225, 123, 101, 0.01)");

            // Create chart
            new Chart(ctx, {

                type: "line",

                data: {

                    labels: months,

                    datasets: [

                        {
                            label: "New COVID-19 Cases",

                            data: cases,

                            borderColor: "#168b91",
                            backgroundColor: casesGradient,

                            borderWidth: 3,

                            pointRadius: 2,
                            pointHoverRadius: 6,

                            pointBackgroundColor: "#168b91",
                            pointBorderColor: "#ffffff",
                            pointBorderWidth: 2,

                            fill: true,
                            tension: 0.35,

                            yAxisID: "y"
                        },

                        {
                            label: "New COVID-19 Deaths",

                            data: deaths,

                            borderColor: "#e17b65",
                            backgroundColor: deathsGradient,

                            borderWidth: 2.5,

                            pointRadius: 2,
                            pointHoverRadius: 6,

                            pointBackgroundColor: "#e17b65",
                            pointBorderColor: "#ffffff",
                            pointBorderWidth: 2,

                            fill: false,
                            tension: 0.35,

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

                    animation: {
                        duration: 1200,
                        easing: "easeOutQuart"
                    },

                    layout: {
                        padding: {
                            top: 12,
                            right: 15,
                            bottom: 5,
                            left: 10
                        }
                    },

                    plugins: {

                        legend: {

                            display: true,
                            position: "top",
                            align: "start",

                            labels: {

                                usePointStyle: true,
                                pointStyle: "circle",
                                padding: 22,

                                color: "#536579",

                                font: {
                                    family: "Inter",
                                    size: 12,
                                    weight: "600"
                                }

                            }

                        },

                        tooltip: {

                            enabled: true,

                            backgroundColor: "#102a43",

                            titleColor: "#ffffff",
                            bodyColor: "#dce8ef",

                            padding: 14,
                            cornerRadius: 9,

                            displayColors: true,

                            callbacks: {

                                label: function (context) {

                                    return context.dataset.label + ": " +
                                        Number(context.parsed.y).toLocaleString("en-US");

                                }

                            }

                        }

                    },

                    scales: {

                        x: {

                            grid: {
                                display: false
                            },

                            ticks: {

                                color: "#8190a0",

                                maxTicksLimit: 12,

                                maxRotation: 0,

                                font: {
                                    family: "Inter",
                                    size: 10
                                }

                            }

                        },

                        y: {

                            type: "linear",
                            position: "left",

                            beginAtZero: true,

                            title: {

                                display: true,
                                text: "New cases",
                                color: "#168b91",

                                font: {
                                    family: "Inter",
                                    weight: "600"
                                }

                            },

                            grid: {
                                color: "#edf1f5"
                            },

                            ticks: {

                                color: "#8190a0",

                                callback: function (value) {
                                    return Number(value).toLocaleString("en-US");
                                },

                                font: {
                                    family: "Inter",
                                    size: 10
                                }

                            }

                        },

                        y1: {

                            type: "linear",
                            position: "right",

                            beginAtZero: true,

                            title: {

                                display: true,
                                text: "New deaths",
                                color: "#e17b65",

                                font: {
                                    family: "Inter",
                                    weight: "600"
                                }

                            },

                            grid: {
                                drawOnChartArea: false
                            },

                            ticks: {

                                color: "#8190a0",

                                callback: function (value) {
                                    return Number(value).toLocaleString("en-US");
                                },

                                font: {
                                    family: "Inter",
                                    size: 10
                                }

                            }

                        }

                    }

                }

            });

        })

        .catch(error => {

            console.error("Global chart loading error:", error);

            const container = chartCanvas.parentElement;

            container.innerHTML = `
                <p style="
                    text-align:center;
                    color:#e17b65;
                    padding:40px;
                ">
                    Unable to load global COVID-19 chart data.
                    Please refresh the page.
                </p>
            `;

        });

});