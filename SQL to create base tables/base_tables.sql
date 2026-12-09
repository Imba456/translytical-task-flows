-- 2-gantt-milestones

CREATE SCHEMA gantt_milestones;

CREATE TABLE gantt_milestones.milestones (
    [id] BIGINT IDENTITY,
    milestone VARCHAR(200) NOT NULL,
    [user] VARCHAR(255) NOT NULL,
    user_id VARCHAR(255) NOT NULL,
    [date_time] DATETIME2(6) NOT NULL,
    CaseID INT NOT NULL
);

-- 3-match-the-distribution-game

CREATE SCHEMA game_records;

CREATE TABLE game_records.distr_game(
    [id] BIGINT IDENTITY,
    [1] INT NOT NULL,
    [2] INT NOT NULL,
    [3] INT NOT NULL,
    [4] INT NOT NULL,
    [5] INT NOT NULL,
    [6] INT NOT NULL,
    [7] INT NOT NULL,
    [8] INT NOT NULL,
    [9] INT NOT NULL,
    [10] INT NOT NULL,
    [user] VARCHAR(255) NOT NULL,
    user_id VARCHAR(255) NOT NULL,
    [date_time] DATETIME2(6) NOT NULL
);

-- 5-submit-feedback-and-trigger-words

CREATE SCHEMA churn_model;

CREATE TABLE churn_model.feedback (
    [id] BIGINT IDENTITY
    ,feedback VARCHAR(500) NOT NULL
    ,[user] VARCHAR(255) NOT NULL
    ,user_id VARCHAR(255) NOT NULL
    ,[date_time] DATETIME2(6) NOT NULL
    ,CustomerID INT NOT NULL
    ,dadjoke BIT NOT NULL
);

CREATE TABLE churn_model.feedback_ai (
    [id] BIGINT IDENTITY
    ,feedback VARCHAR(500) NOT NULL
    ,CustomerID INT NOT NULL
    ,sentiment VARCHAR(255)
    ,sentiment_score FLOAT
    ,subject VARCHAR(255)
    ,emotion VARCHAR(255)
    ,summary VARCHAR(255)
);