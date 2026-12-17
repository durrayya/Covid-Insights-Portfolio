document.addEventListener("DOMContentLoaded", function () {

    const datasetSelect = document.getElementById("datasetSelect");
    const countrySelect = document.getElementById("countrySelect");
    const startDate = document.getElementById("startDate");
    const endDate = document.getElementById("endDate");

    const searchButton = document.getElementById("searchButton");
    const resetButton = document.getElementById("resetButton");
    const exportButton = document.getElementById("exportButton");

    const tableHead = document.getElementById("tableHead");
    const tableBody = document.getElementById("tableBody");

    const message = document.getElementById("explorerMessage");

    const totalRecords = document.getElementById("totalRecords");
    const currentPage = document.getElementById("currentPage");
    const totalPages = document.getElementById("totalPages");

    const previousButton = document.getElementById("previousButton");
    const nextButton = document.getElementById("nextButton");

    let currentPageNumber = 1;
    let lastResponse = null;

    const pageSize = 25;


    function formatValue(value) {

        if (value === null || value === undefined) {
            return "—";
        }

        if (typeof value === "number") {
            return value.toLocaleString("en-US", {
                maximumFractionDigits: 3
            });
        }

        return value;

    }


    async function loadRecords(page = 1) {

        if (startDate.value && endDate.value &&
            startDate.value > endDate.value) {

            message.textContent =
                "Start date cannot be later than end date.";

            return;
        }

        currentPageNumber = page;

        message.textContent = "Loading database records...";

        searchButton.disabled = true;

        try {

            const params = new URLSearchParams({

                dataset: datasetSelect.value,

                country: countrySelect.value,

                start_date: startDate.value,

                end_date: endDate.value,

                page: currentPageNumber,

                page_size: pageSize

            });

            const response = await fetch(
                `/api/data-explorer?${params.toString()}`
            );

            if (!response.ok) {
                throw new Error("Unable to retrieve database records.");
            }

            const result = await response.json();

            lastResponse = result;

            renderTable(result);

            totalRecords.textContent =
                Number(result.total_records).toLocaleString();

            currentPage.textContent = result.page;

            totalPages.textContent = result.total_pages;

            document.getElementById("pageInformation").textContent =
                `Page ${result.page} of ${result.total_pages}`;

            previousButton.disabled = result.page <= 1;

            nextButton.disabled =
                result.page >= result.total_pages;

            message.textContent =
                result.total_records === 0
                    ? "No records found for the selected filters."
                    : "Records loaded successfully!";

        }

        catch (error) {

            console.error("Data Explorer error:", error);

            message.textContent =
                "Unable to load records. Check the browser console.";

        }

        finally {

            searchButton.disabled = false;

        }

    }


    function renderTable(result) {

        tableHead.innerHTML = "";
        tableBody.innerHTML = "";

        const headerRow = document.createElement("tr");

        result.columns.forEach(column => {

            const th = document.createElement("th");

            th.textContent = column.replaceAll("_", " ");

            headerRow.appendChild(th);

        });

        tableHead.appendChild(headerRow);


        result.data.forEach(record => {

            const row = document.createElement("tr");

            result.columns.forEach(column => {

                const cell = document.createElement("td");

                cell.textContent = formatValue(record[column]);

                row.appendChild(cell);

            });

            tableBody.appendChild(row);

        });

    }


    searchButton.addEventListener("click", function () {

        loadRecords(1);

    });


    previousButton.addEventListener("click", function () {

        if (currentPageNumber > 1) {
            loadRecords(currentPageNumber - 1);
        }

    });


    nextButton.addEventListener("click", function () {

        if (lastResponse &&
            currentPageNumber < lastResponse.total_pages) {

            loadRecords(currentPageNumber + 1);

        }

    });


    resetButton.addEventListener("click", function () {

        datasetSelect.value = "cases";

        countrySelect.value = "";

        startDate.value = "";

        endDate.value = "";

        loadRecords(1);

    });


    exportButton.addEventListener("click", function () {

        if (!lastResponse || lastResponse.data.length === 0) {

            message.textContent =
                "There are no records available to export.";

            return;

        }

        const columns = lastResponse.columns;

        const rows = lastResponse.data;

        const csvEscape = value => {

            if (value === null || value === undefined) {
                return "";
            }

            return '"' + String(value).replaceAll('"', '""') + '"';

        };

        const csv = [

            columns.map(csvEscape).join(","),

            ...rows.map(row =>
                columns.map(column =>
                    csvEscape(row[column])
                ).join(",")
            )

        ].join("\n");


        const blob = new Blob(
            ["\uFEFF" + csv],
            { type: "text/csv;charset=utf-8;" }
        );

        const url = URL.createObjectURL(blob);

        const link = document.createElement("a");

        link.href = url;

        link.download =
            `covid_insights_${datasetSelect.value}_page_${currentPageNumber}.csv`;

        link.click();

        URL.revokeObjectURL(url);

    });


    // Load initial records
    loadRecords(1);

});