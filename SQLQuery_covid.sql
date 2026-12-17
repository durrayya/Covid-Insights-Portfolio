/* =====================================================
   COVID INSIGHTS - DATABASE CREATION
   Database: CovidInsights
   Total Tables: 10
===================================================== */

IF DB_ID('CovidInsights') IS NULL
BEGIN
    CREATE DATABASE CovidInsights;
END;
GO

USE CovidInsights;
GO


/* =====================================================
   TABLE 1: LOCATION
   Source: compact.csv
===================================================== */

CREATE TABLE Location (
    LocationID INT IDENTITY(1,1) PRIMARY KEY,
    LocationName NVARCHAR(150) NOT NULL UNIQUE,
    ISOCode VARCHAR(10),
    Continent NVARCHAR(100),
    Population BIGINT,
    PopulationDensity DECIMAL(18,6),
    MedianAge DECIMAL(18,6),
    LifeExpectancy DECIMAL(18,6),
    GDPPerCapita DECIMAL(18,6),
    ExtremePoverty DECIMAL(18,6),
    DiabetesPrevalence DECIMAL(18,6),
    HandwashingFacilities DECIMAL(18,6),
    HospitalBedsPerThousand DECIMAL(18,6),
    HumanDevelopmentIndex DECIMAL(18,6)
);
GO


/* =====================================================
   TABLE 2: DATE DIMENSION
   Source: compact.csv
===================================================== */

CREATE TABLE DateDimension (
    DateID INT IDENTITY(1,1) PRIMARY KEY,
    FullDate DATE NOT NULL UNIQUE,
    Year SMALLINT,
    Month TINYINT,
    Day TINYINT
);
GO


/* =====================================================
   TABLE 3: COVID CASES AND DEATHS
   Source: compact.csv
===================================================== */

CREATE TABLE CovidCasesDeaths (
    CaseDeathID BIGINT IDENTITY(1,1) PRIMARY KEY,

    LocationID INT NOT NULL,
    DateID INT NOT NULL,

    TotalCases BIGINT,
    NewCases BIGINT,
    NewCasesSmoothed DECIMAL(18,6),

    TotalCasesPerMillion DECIMAL(18,6),
    NewCasesPerMillion DECIMAL(18,6),
    NewCasesSmoothedPerMillion DECIMAL(18,6),

    TotalDeaths BIGINT,
    NewDeaths BIGINT,
    NewDeathsSmoothed DECIMAL(18,6),

    TotalDeathsPerMillion DECIMAL(18,6),
    NewDeathsPerMillion DECIMAL(18,6),
    NewDeathsSmoothedPerMillion DECIMAL(18,6),

    FOREIGN KEY (LocationID)
        REFERENCES Location(LocationID),

    FOREIGN KEY (DateID)
        REFERENCES DateDimension(DateID),

    CONSTRAINT UQ_CovidCasesDeaths
        UNIQUE (LocationID, DateID)
);
GO


/* =====================================================
   TABLE 4: COVID VACCINATIONS
   Source: compact.csv
===================================================== */

CREATE TABLE CovidVaccinations (
    VaccinationID BIGINT IDENTITY(1,1) PRIMARY KEY,

    LocationID INT NOT NULL,
    DateID INT NOT NULL,

    TotalVaccinations BIGINT,
    PeopleVaccinated BIGINT,
    PeopleFullyVaccinated BIGINT,
    TotalBoosters BIGINT,
    NewVaccinations BIGINT,

    NewVaccinationsSmoothed DECIMAL(18,6),

    TotalVaccinationsPerHundred DECIMAL(18,6),
    PeopleVaccinatedPerHundred DECIMAL(18,6),
    PeopleFullyVaccinatedPerHundred DECIMAL(18,6),
    TotalBoostersPerHundred DECIMAL(18,6),

    NewVaccinationsSmoothedPerMillion DECIMAL(18,6),
    NewPeopleVaccinatedSmoothed BIGINT,
    NewPeopleVaccinatedSmoothedPerHundred DECIMAL(18,6),

    FOREIGN KEY (LocationID)
        REFERENCES Location(LocationID),

    FOREIGN KEY (DateID)
        REFERENCES DateDimension(DateID),

    CONSTRAINT UQ_CovidVaccinations
        UNIQUE (LocationID, DateID)
);
GO


/* =====================================================
   TABLE 5: COVID TESTING
   Source: compact.csv
===================================================== */

CREATE TABLE CovidTesting (
    TestingID BIGINT IDENTITY(1,1) PRIMARY KEY,

    LocationID INT NOT NULL,
    DateID INT NOT NULL,

    TotalTests BIGINT,
    NewTests BIGINT,

    TotalTestsPerThousand DECIMAL(18,6),
    NewTestsPerThousand DECIMAL(18,6),

    NewTestsSmoothed DECIMAL(18,6),
    NewTestsSmoothedPerThousand DECIMAL(18,6),

    PositiveRate DECIMAL(18,6),
    TestsPerCase DECIMAL(18,6),

    FOREIGN KEY (LocationID)
        REFERENCES Location(LocationID),

    FOREIGN KEY (DateID)
        REFERENCES DateDimension(DateID),

    CONSTRAINT UQ_CovidTesting
        UNIQUE (LocationID, DateID)
);
GO


/* =====================================================
   TABLE 6: COVID HOSPITALIZATIONS
   Source: compact.csv
===================================================== */

CREATE TABLE CovidHospitalizations (
    HospitalID BIGINT IDENTITY(1,1) PRIMARY KEY,

    LocationID INT NOT NULL,
    DateID INT NOT NULL,

    HospitalPatients BIGINT,
    HospitalPatientsPerMillion DECIMAL(18,6),

    WeeklyHospitalAdmissions BIGINT,
    WeeklyHospitalAdmissionsPerMillion DECIMAL(18,6),

    ICUPatients BIGINT,
    ICUPatientsPerMillion DECIMAL(18,6),

    WeeklyICUAdmissions BIGINT,
    WeeklyICUAdmissionsPerMillion DECIMAL(18,6),

    FOREIGN KEY (LocationID)
        REFERENCES Location(LocationID),

    FOREIGN KEY (DateID)
        REFERENCES DateDimension(DateID),

    CONSTRAINT UQ_CovidHospitalizations
        UNIQUE (LocationID, DateID)
);
GO


/* =====================================================
   TABLE 7: EXCESS MORTALITY
   Source: compact.csv
===================================================== */

CREATE TABLE ExcessMortality (
    ExcessMortalityID BIGINT IDENTITY(1,1) PRIMARY KEY,

    LocationID INT NOT NULL,
    DateID INT NOT NULL,

    ExcessMortality DECIMAL(18,6),
    ExcessMortalityCumulative DECIMAL(18,6),
    ExcessMortalityCumulativeAbsolute DECIMAL(18,6),
    ExcessMortalityCumulativePerMillion DECIMAL(18,6),

    FOREIGN KEY (LocationID)
        REFERENCES Location(LocationID),

    FOREIGN KEY (DateID)
        REFERENCES DateDimension(DateID),

    CONSTRAINT UQ_ExcessMortality
        UNIQUE (LocationID, DateID)
);
GO


/* =====================================================
   TABLE 8: REPRODUCTION RATE
   Source: compact.csv
===================================================== */

CREATE TABLE ReproductionRate (
    ReproductionID BIGINT IDENTITY(1,1) PRIMARY KEY,

    LocationID INT NOT NULL,
    DateID INT NOT NULL,

    ReproductionRate DECIMAL(18,6),

    FOREIGN KEY (LocationID)
        REFERENCES Location(LocationID),

    FOREIGN KEY (DateID)
        REFERENCES DateDimension(DateID),

    CONSTRAINT UQ_ReproductionRate
        UNIQUE (LocationID, DateID)
);
GO


/* =====================================================
   TABLE 9: GOVERNMENT POLICY
   Source: government_policy.csv
===================================================== */

CREATE TABLE GovernmentPolicy (
    PolicyID BIGINT IDENTITY(1,1) PRIMARY KEY,

    LocationID INT NOT NULL,
    DateID INT NOT NULL,

    C1mSchoolClosing DECIMAL(18,6),
    C2mWorkplaceClosing DECIMAL(18,6),
    C3mCancelPublicEvents DECIMAL(18,6),
    C4mRestrictionsOnGatherings DECIMAL(18,6),
    C5mClosePublicTransport DECIMAL(18,6),
    C6mStayAtHomeRequirements DECIMAL(18,6),
    C7mRestrictionsOnInternalMovement DECIMAL(18,6),
    C8evInternationalTravelControls DECIMAL(18,6),

    E1IncomeSupport DECIMAL(18,6),
    E2DebtContractRelief DECIMAL(18,6),
    E3FiscalMeasures DECIMAL(18,6),
    E4InternationalSupport DECIMAL(18,6),

    H1PublicInformationCampaigns DECIMAL(18,6),
    H2TestingPolicy DECIMAL(18,6),
    H3ContactTracing DECIMAL(18,6),
    H4EmergencyInvestmentInHealthcare DECIMAL(18,6),
    H5InvestmentInVaccines DECIMAL(18,6),
    H6mFacialCoverings DECIMAL(18,6),
    H7VaccinationPolicy DECIMAL(18,6),

    V2aVaccineAvailabilitySummary DECIMAL(18,6),
    V2bVaccineAgeEligibilityGeneral DECIMAL(18,6),
    V2cVaccineAgeEligibilityAtRisk DECIMAL(18,6),

    StringencyIndex DECIMAL(18,6),
    ContainmentHealthIndex DECIMAL(18,6),

    V2VaccineAvailabilitySummary DECIMAL(18,6),
    V2PregnantPeople DECIMAL(18,6),

    StringencyIndexNonVax DECIMAL(18,6),
    StringencyIndexVax DECIMAL(18,6),
    StringencyIndexWeightedAverage DECIMAL(18,6),

    FOREIGN KEY (LocationID)
        REFERENCES Location(LocationID),

    FOREIGN KEY (DateID)
        REFERENCES DateDimension(DateID),

    CONSTRAINT UQ_GovernmentPolicy
        UNIQUE (LocationID, DateID)
);
GO


/* =====================================================
   TABLE 10: GOOGLE MOBILITY
   Source: google_mobility.csv
===================================================== */

CREATE TABLE GoogleMobility (
    MobilityID BIGINT IDENTITY(1,1) PRIMARY KEY,

    LocationID INT NOT NULL,
    DateID INT NOT NULL,

    RetailRecreation DECIMAL(18,6),
    GroceryPharmacy DECIMAL(18,6),
    Parks DECIMAL(18,6),
    TransitStations DECIMAL(18,6),
    Workplaces DECIMAL(18,6),
    Residential DECIMAL(18,6),

    FOREIGN KEY (LocationID)
        REFERENCES Location(LocationID),

    FOREIGN KEY (DateID)
        REFERENCES DateDimension(DateID),

    CONSTRAINT UQ_GoogleMobility
        UNIQUE (LocationID, DateID)
);
GO


/* =====================================================
   INDEXES
===================================================== */

CREATE INDEX IX_CasesDeaths_LocationID
ON CovidCasesDeaths(LocationID);

CREATE INDEX IX_CasesDeaths_DateID
ON CovidCasesDeaths(DateID);

CREATE INDEX IX_Vaccinations_LocationID
ON CovidVaccinations(LocationID);

CREATE INDEX IX_Testing_LocationID
ON CovidTesting(LocationID);

CREATE INDEX IX_Hospitalizations_LocationID
ON CovidHospitalizations(LocationID);

CREATE INDEX IX_Policy_LocationID
ON GovernmentPolicy(LocationID);

CREATE INDEX IX_Mobility_LocationID
ON GoogleMobility(LocationID);
GO


/* =====================================================
   FINAL VERIFICATION
===================================================== */

SELECT
    TABLE_NAME
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_TYPE = 'BASE TABLE'
ORDER BY TABLE_NAME;
GO

SELECT
    TABLE_NAME,
    TABLE_TYPE
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_TYPE = 'BASE TABLE'
ORDER BY TABLE_NAME;

---check relationships
SELECT
    fk.name AS ForeignKeyName,
    tp.name AS ParentTable,
    tr.name AS ReferencedTable
FROM sys.foreign_keys fk
JOIN sys.tables tp
    ON fk.parent_object_id = tp.object_id
JOIN sys.tables tr
    ON fk.referenced_object_id = tr.object_id
ORDER BY tp.name;

---checking for python only
USE CovidInsights;
GO

SELECT
    COLUMN_NAME,
    DATA_TYPE,
    NUMERIC_PRECISION,
    NUMERIC_SCALE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'Location'
ORDER BY ORDINAL_POSITION;

USE CovidInsights;
GO

SELECT COUNT(*) AS LocationRecords
FROM Location;

USE CovidInsights;
GO

SELECT COUNT(*) AS LocationRecords FROM Location;
SELECT COUNT(*) AS DateRecords FROM DateDimension;
USE CovidInsights;
GO

SELECT COUNT(*) AS LocationRecords FROM Location;
SELECT COUNT(*) AS DateRecords FROM DateDimension;
----
USE CovidInsights;
GO

---alter table gov policy decimal place needed more
ALTER TABLE GovernmentPolicy
ALTER COLUMN E3FiscalMeasures DECIMAL(24,6) NULL;
GO

USE CovidInsights;
GO

SELECT
    COUNT(*) AS GovernmentPolicyRecords,
    MIN(PolicyID) AS FirstPolicyID,
    MAX(PolicyID) AS LastPolicyID
FROM GovernmentPolicy;

----- Both vaccine age-eligibility columns contain text categories, not numeric values.
USE CovidInsights;
GO

ALTER TABLE GovernmentPolicy
ALTER COLUMN V2bVaccineAgeEligibilityGeneral NVARCHAR(50) NULL;
GO

ALTER TABLE GovernmentPolicy
ALTER COLUMN V2cVaccineAgeEligibilityAtRisk NVARCHAR(50) NULL;
GO

---
USE CovidInsights;
GO

SELECT 'Location' AS TableName, COUNT(*) AS TotalRecords FROM Location
UNION ALL
SELECT 'DateDimension', COUNT(*) FROM DateDimension
UNION ALL
SELECT 'CovidCasesDeaths', COUNT(*) FROM CovidCasesDeaths
UNION ALL
SELECT 'CovidVaccinations', COUNT(*) FROM CovidVaccinations
UNION ALL
SELECT 'CovidTesting', COUNT(*) FROM CovidTesting
UNION ALL
SELECT 'CovidHospitalizations', COUNT(*) FROM CovidHospitalizations
UNION ALL
SELECT 'ExcessMortality', COUNT(*) FROM ExcessMortality
UNION ALL
SELECT 'ReproductionRate', COUNT(*) FROM ReproductionRate
UNION ALL
SELECT 'GovernmentPolicy', COUNT(*) FROM GovernmentPolicy
UNION ALL
SELECT 'GoogleMobility', COUNT(*) FROM GoogleMobility;

--
USE CovidInsights;
GO

-- Check columns in the cases and deaths table
SELECT
    COLUMN_NAME,
    DATA_TYPE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'CovidCasesDeaths';

-- Check columns in the vaccination table
SELECT
    COLUMN_NAME,
    DATA_TYPE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'CovidVaccinations';

-- Check columns in the location table
SELECT
    COLUMN_NAME,
    DATA_TYPE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'Location';

----complete column names
USE CovidInsights;
GO

SELECT
    TABLE_NAME,
    ORDINAL_POSITION,
    COLUMN_NAME,
    DATA_TYPE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME IN (
    'CovidCasesDeaths',
    'CovidVaccinations',
    'Location'
)
ORDER BY TABLE_NAME, ORDINAL_POSITION;

USE CovidInsights;
GO

-- Get complete column names for vaccination and date tables
SELECT
    TABLE_NAME,
    COLUMN_NAME
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME IN (
    'CovidVaccinations',
    'DateDimension'
)
ORDER BY TABLE_NAME, ORDINAL_POSITION;

-- Check whether a World aggregate exists
SELECT
    LocationID,
    LocationName,
    ISOCode,
    Continent
FROM Location
WHERE LocationName = 'World';

---checks whether the World record contains the daily information needed for charts
USE CovidInsights;
GO

SELECT TOP 10
    l.LocationName,
    d.FullDate,
    cd.NewCases,
    cd.NewDeaths,
    cd.TotalCases,
    cd.TotalDeaths
FROM CovidCasesDeaths cd
JOIN Location l
    ON cd.LocationID = l.LocationID
JOIN DateDimension d
    ON cd.DateID = d.DateID
WHERE l.LocationName = 'World'
ORDER BY d.FullDate DESC;

---
SELECT COLUMN_NAME, DATA_TYPE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'CovidVaccinations'
ORDER BY ORDINAL_POSITION;

SELECT
    COLUMN_NAME,
    DATA_TYPE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'GovernmentPolicy'
ORDER BY ORDINAL_POSITION;

USE CovidInsights;
GO

SELECT
    DB_NAME() AS DatabaseName,
    TABLE_NAME,
    COLUMN_NAME
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'GovernmentPolicy'
  AND (
      COLUMN_NAME LIKE 'C3%'
      OR COLUMN_NAME LIKE 'C4%'
      OR COLUMN_NAME LIKE 'C5%'
      OR COLUMN_NAME LIKE 'C6%'
      OR COLUMN_NAME LIKE 'C7%'
      OR COLUMN_NAME LIKE 'C8%'
  )
ORDER BY ORDINAL_POSITION;

---mobility trends
SELECT
    COLUMN_NAME,
    DATA_TYPE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'GoogleMobility'
ORDER BY ORDINAL_POSITION;


----Check which countries actually have mobility data
SELECT
    l.LocationName,
    COUNT(gm.MobilityID) AS MobilityRecords
FROM Location l
LEFT JOIN GoogleMobility gm
    ON l.LocationID = gm.LocationID
WHERE l.LocationName <> 'World'
GROUP BY l.LocationName
ORDER BY MobilityRecords DESC, l.LocationName;


----database columns
USE CovidInsights;
GO

SELECT
    TABLE_NAME,
    COLUMN_NAME,
    DATA_TYPE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME IN (
    'CovidCasesDeaths',
    'CovidVaccinations',
    'CovidTesting',
    'CovidHospitalizations',
    'ExcessMortality',
    'GovernmentPolicy',
    'GoogleMobility'
)
ORDER BY TABLE_NAME, ORDINAL_POSITION;


----FORM FEEDBACK

USE CovidInsights;
GO

CREATE TABLE Feedback (
    FeedbackID INT IDENTITY(1,1) PRIMARY KEY,
    Name NVARCHAR(100) NOT NULL,
    Email NVARCHAR(150) NOT NULL,
    Category NVARCHAR(50) NOT NULL,
    Rating INT NOT NULL CHECK (Rating BETWEEN 1 AND 5),
    Message NVARCHAR(1000) NOT NULL,
    SubmittedAt DATETIME2 DEFAULT GETDATE()
);
GO

SELECT * FROM Feedback;

--- check submitted feedback
USE CovidInsights;
GO

SELECT *
FROM Feedback
ORDER BY SubmittedAt DESC;

---Research REQUEST FORM
USE CovidInsights;
GO

CREATE TABLE ResearchRequests (
    RequestID INT IDENTITY(1,1) PRIMARY KEY,
    FullName NVARCHAR(100) NOT NULL,
    Email NVARCHAR(150) NOT NULL,
    Institution NVARCHAR(150),
    ResearchTopic NVARCHAR(200) NOT NULL,
    Dataset NVARCHAR(100) NOT NULL,
    Country NVARCHAR(100) NOT NULL,
    StartDate DATE NOT NULL,
    EndDate DATE NOT NULL,
    Purpose NVARCHAR(500) NOT NULL,
    AdditionalDetails NVARCHAR(1000),
    Status NVARCHAR(30) DEFAULT 'Pending',
    SubmittedAt DATETIME2 DEFAULT GETDATE()
);
GO

SELECT *
FROM ResearchRequests;

---check research req
SELECT *
FROM ResearchRequests
ORDER BY SubmittedAt DESC;





