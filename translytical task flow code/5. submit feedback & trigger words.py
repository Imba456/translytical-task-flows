import datetime
import fabric.functions as fn
import logging
import requests
import json
import openai

udf = fn.UserDataFunctions()

#alias refers to the name of the sql connection to the database inside the fabric workspace, these have to be added within the translytical task flow interface by going to manage connections and adding the database so the data function can connect to it
@udf.connection(argName="sqlDB",alias="SQLDB") 

#this function requires a variable library, created within the fabric workspace, to call upon the api endpoint/version/key, report url and microsoft teams webhook
@udf.connection(argName="varLib", alias="dotenvVar")
@udf.context(argName="myContext")
@udf.function()
def capture_feedback(
    sqlDB: fn.FabricSqlConnection
    ,myContext: fn.UserDataFunctionContext
    ,varLib: fn.FabricVariablesClient
    ,CustomerID: int
    ,feedback: str) -> str: #customer id is selected by the report user by selecting it from within the table visual, feedback is provided by the report user through an input slicer
    
    logging.info('UDF executing, please wait')

    #ensure milestones string being within 500 characters
    if( len(feedback) > 500):
        raise fn.UserThrownError("Ensure feedback is within 500 characters, please shorten your message",{"feedback":feedback})

    #ensure the user has selected a Customer ID, DAX measure returns -1 if more than 1 or 0 cases are selected
    if( CustomerID == -1):
        raise fn.UserThrownError("Ensure you selected a single Customer ID before submitting a milestone", {"CustomerID": CustomerID})
    
    logging.info('checked relevant customer id and feedback info, proceeding to writing to database')
    
    #DB connection
    connection = sqlDB.connect()
    cursor = connection.cursor()

    #user executing details
    report_user = myContext.executing_user['PreferredUsername']
    report_user_id = myContext.executing_user['Oid']
    feedback_datetime = datetime.datetime.now()
    dadjoke = "#dadjoke" in feedback.lower() #checks whether the user asked for a dadjoke to be added to their request

    logging.info('data captured, checking for dadjoke request')

    #request the dadjoke of they asked for it (their own fault)
    dadjoke_return = []
    endpoint = "https://icanhazdadjoke.com/"
    headers = {"User-Agent":"robbin.vernooij@theinformationlab.co.uk used for demoing user data functions in Microsoft Fabric","Accept":"text/plain"}
    if dadjoke:
        response = requests.get(endpoint,headers=headers)
        status_code = response.status_code
        if 200<=status_code<300:
            dadjoke_return.append("#dadjoke: " + response.text)
        else:
            dadjoke_return.append("apologies there was an issue requesting the joke this time")
    else:
        dadjoke_return.append("no joke requested")

    #append feedback into seperate churn data feedback table with an incremental ID and capture user details. This table has to be pre-created within a database (in this example I used a SQL database with SQL endpoint within the same Fabric workspace)
    append_feedback = "INSERT INTO [churn_model].[feedback] (date_time, user_id, [user], feedback, CustomerID, dadjoke) VALUES (?, ?, ?, ?, ?, ?);"
    cursor.execute(append_feedback, (feedback_datetime, report_user_id, report_user, feedback, CustomerID, dadjoke))
    
    #openAI simple analysis of feedback on gpt-5-mini
    #Submit prompt to Azure OpenAI and get an AI suggestion
    variables = varLib.getVariables()
    ai_api_key = variables.get("AI_API_KEY")
    ai_api_endpoint = variables.get("AI_API_ENDPOINT")
    ai_version = variables.get("AI_API_VERSION")

    #predefined simple prompt and requested response to provide a sentiment analysis on the provided feedback on the churn model
    prompt = f"""
    Analyse the following feedback sentiment given by customer service agents
    who reached out to clients based on our churn model prediction.

    Return ONLY valid JSON with these fields:
    {{
        "sentiment": "Positive, Negative or Neutral",
        "sentiment_score": 0.0,
        "subject": "Short topic",
        "emotion": "Primary emotion",
        "summary": "One sentence summary"
    }}

    Feedback:
    {feedback}
    """

    deployment = "gpt-5-mini"
    openai_client = openai.OpenAI(
     api_key=ai_api_key,
     #api_version = ai_version,
     base_url = ai_api_endpoint +"/openai/v1"
    )
    try:
        # Submit prompt to Azure OpenAI
        response = openai_client.chat.completions.create(
            model=deployment,
            messages=[
                {
                    "role": "system",
                    "content": "You are a customer feedback sentiment analysis assistant. Return valid JSON only."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        # Extract AI response
        result = response.choices[0].message.content

        # Parse JSON response
        data = json.loads(result)

        # Store results in individual variables
        sentiment = data["sentiment"]
        sentiment_score = float(data["sentiment_score"])
        subject = data["subject"]
        emotion = data["emotion"]
        summary = data["summary"]

    except (json.JSONDecodeError, TypeError, KeyError, ValueError) as e:
        print(f"AI response parsing error: {e}")

        sentiment = "Unknown"
        sentiment_score = 0.0
        subject = None
        emotion = None
        summary = None

    #append feedback sentiment to a seperate table, within the report the table will show a ✓ the indicate feedback has been added and the user will be able to see their feedback and any historical feedback within the tooltip. This table has to be pre-created within a database (in this example I used a SQL database with SQL endpoint within the same Fabric workspace)
    append_feedback_ai = "INSERT INTO [churn_model].[feedback_ai] (feedback, CustomerID, sentiment, sentiment_score, subject, emotion, summary) VALUES (?, ?, ?, ?, ?, ?, ?);"
    cursor.execute(append_feedback_ai, (feedback,CustomerID, sentiment, sentiment_score, subject, emotion, summary))
    
    logging.info('data written to databases, teams message next')

    #commit the data to the DB
    connection.commit() 
    cursor.close() 
    connection.close()

    #generate a microsoft teams message to notify the team responsible for maintaining the churn model that new feedback has come through

    logging.info('forming teams notifications and invoking webhook')
    #sent a teams message using the webhook from the variable library, the _send_teams_update is a seperate function below that formats it into a microsoft teams card

    _send_teams_update(varLib,report_user,feedback_datetime,CustomerID,feedback,dadjoke,dadjoke_return)

    #report user will be shown a thank you message on successfull execution of the function and if requested the dadjoke is displayed to them. 
    return f'Feedback for Customer ID: {CustomerID} submitted, thank you! {dadjoke_return[0]}.'

#Function for teams message seperated below for reference, it's formatted into a microsoft teams card
def _send_teams_update(
    varLib
    ,report_user
    ,feedback_datetime
    ,CustomerID
    ,feedback
    ,dadjoke
    ,dadjoke_return):
    """Helper function to send status update request via Teams."""
    # import requests #added to start of function
    # import json  #added to start of function

    variables = varLib.getVariables()
    webhook_url = variables.get("TEAMS_WEBHOOK_URL")
    report_url = variables.get("REPORT_URL")

    if not webhook_url:
        return

    adaptive_card = {
        "type": "message",
        "attachments": [{
            "contentType": "application/vnd.microsoft.card.adaptive",
            "content": {
                "$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
                "type": "AdaptiveCard",
                "version": "1.4",
                "body": [
                    {
                        "type": "TextBlock",
                        "size": "Large",
                        "weight": "Bolder",
                        "text": "📢 Churn Model Feedback Alert"
                    },
                    {
                        "type": "FactSet",
                        "facts": [
                            {"title": "CustomerID:", "value": CustomerID},
                            {"title": "Submitted by:", "value": report_user},
                            {"title": "Submitted at:", "value": feedback_datetime.strftime('%Y-%m-%d %H:%M:%S')},
                            {"title": "dadjoke request?:", "value": dadjoke},
                        ]
                    },
                    {
                        "type": "TextBlock",
                        "text": f"**Message:** {feedback}" if feedback else "",
                        "wrap": True
                    }
                    ,                    
                    {
                        "type": "TextBlock",
                        "text": f"**Dadjoke:** {dadjoke_return[0]}" if dadjoke else "",
                        "wrap": True
                    }
                ],
                "actions": [
                    {"type": "Action.OpenUrl", "title": "Open Report to get...", "url": report_url}
                ] if report_url else []
            }
        }]
    }

    requests.post(webhook_url, headers={"Content-Type": "application/json"}, 
                  data=json.dumps(adaptive_card), timeout=30)