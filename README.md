# translytical-task-flows

Fabric Translytical Task flows are a Microsoft feature that allows us to connect User Data Functions to Power BI Reports. This repo contains examples of these data functions and reports showcased at the London Fabric Usergroup in Nov 2026.

## How to implement them in your own Fabric workspace

The python scripts (user data function) are shared in this repo, in order to utilise them in your own Fabric workspace you need to create a user data function, setup the relevant connections (additional python libraries, dependencies and database connections) and setup them up in your Power BI reports.

Below is an outline, plan and report screenshot for each of the functions highlighting relevant connections and setup within the Power BI reports. Feel free to use implement and/or alter it for your own usecase.

Sample data sets are provided for the static data for each report, data appended into seperate tables by the data functions are to be setup prior to running these translytical task flows. Sample data is therefore not provided but field names are within each data function and a SQL file is instead provided as a refence.

### 1. the fundamentals

Report & plan examples

<img src="assets/1-fundemantals.png" height="500">

<img src="assets/1-fundemantals-cont-plan.png" width="500">

<img src="assets/1-fundemantals-cont.png" height="500">

create a new data function, add the code from this repo

no requires connections
public libraries: 
- fabric-user-data-functions version ~=1.0

In the Power BI report:
both functions require an input slicers set to text

the button action is set to data function
- hello_fabric: name > link to input slicer
- howOld: How old are you? > link to input slicer

<img src="assets/1-fundemantals-report-action.png" height="350">

### 2. Gantt Milestones

Report & plan examples

![alt text](assets/2-gantt-milestones-plan.png)

![alt text](assets/2-gantt-milestones.png)

create a new data function, add the code from this repo

required connections:
- database connection, note down the alias and place it in the above code
public libraries: 
- fabric-user-data-functions version ~=1.0
- datetime version 6.0

In the Power BI report:
an input slicers set submit the milestone text

the button action is set to data function
- capture_milestone: CaseID > link a measure: 
    Selected Case = 
        SELECTEDVALUE(TableName[CaseID],-1)
- capture_milestone: milestone > link to input slicer

<img src="assets/2-gantt-milestones-report-action.png" height="350">

### 3. Match the Distribution

Report & plan examples

![alt text](assets/3-match-the-distribution-game-plan.png)

![alt text](assets/3-match-the-distribution-game.png)

create a new data function, add the code from this repo

required connections:
- database connection, note down the alias and place it in the above code
public libraries: 
- fabric-user-data-functions version ~=1.0

In the Power BI report:
ten input slicers set submit a value for each
two data sources, one containing the distribution data to match, one to record user inputs.

the button action is set to data function
- capture_game_input: one through to ten > link each slicer to the relevant number

<img src="assets/3-match-the-distribution-game-report-action.png" height="350">

### 4. TFL bikepoint

Plan, report and diagram examples

![alt text](assets/4-TFL-bikepoint-plan.png)

![alt text](assets/4-TFL-bikepoint.png)

![alt text](assets/4-TFL-bikepoint-diagram.png)

create a new data function, add the code from this repo

required connections:
- database connection, note down the alias and place it in the above code
public libraries: 
- fabric-user-data-functions version ~=1.0
- jinja2 version 3.1.6
- pandas version 3.1.1
- requests version 2.34.2

In the Power BI report:

the button action is set to data function
- get_bikepoints: set to DAX calculation that is the concatenated list of the selected bikepoints
Terminals to Request = 
CONCATENATEX(
    VALUES('bikepoint_2026-11-11-2104'[ID])
    ,'bikepoint_2026-11-11-2104'[ID]
    ,","
)

<img src="assets/4-TFL-bikepoint-report-action.png" height="350">

### 5. submit feedback & trigger words

Plan, report and diagram examples

![alt text](assets/5-submit-feedback-and-trigger-words-plan.png.png)

![alt text](assets/5-submit-feedback-and-trigger-words.png.png)

![alt text](assets/5-submit-feedback-and-trigger-words-diagram.png)

create a new variable library containing:
- AI_API_KEY
- AI_API_VERSION
- AI_API_ENDPOINT
- REPORT_URL
- TEAMS_WEBHOOK_URL
create a new data function, add the code from this repo

required connections:
- database connection, note down the alias and place it in the above code
- variable library, created above

public libraries: 
- fabric-user-data-functions version ~=1.0
- openai version = 3.51.0
- requests version 2.34.2

In the Power BI report:
one input slicer to capture the feedback text.

the button action is set to data function
- capture_feedback: CustomerID, set to DAX function:
Selected Customer = 
SELECTEDVALUE('Churn Model'[Customer.ID],-1)
- capture_feedback: feedback set to the feedback input slicer

<img src="assets/5-submit-feedback-and-trigger-words-report-action.png" height="350">
