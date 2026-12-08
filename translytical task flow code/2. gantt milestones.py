import datetime
import fabric.functions as fn
import logging 

udf = fn.UserDataFunctions()

#alias refers to the name of the sql connection to the database inside the fabric workspace, these have to be added within the translytical task flow interface by going to manage connections and adding the database so the data function can connect to it
@udf.connection(argName="sqlDB",alias="SQLDB") 
@udf.context(argName="myContext")
@udf.function()
def capture_milestone(sqlDB: fn.FabricSqlConnection, myContext: fn.UserDataFunctionContext, CaseID: int, milestone: str) -> str: #CaseID is set by the user clicking on a visual, milestone is inputted by the user through an input slicer.
    
    logging.info('UDF executing, please wait')

    #ensure milestones string being within 200 characters, if not the UserThrownError message is displayed to the report user.
    if( len(milestone) > 200):
        raise fn.UserThrownError("Ensure milestones are within 200 characters, please shorten your milestone",{"milestone":milestone})

    #ensure the user has selected a CaseID, DAX measure returns -1 if more than 1 or 0 cases are selected
    if( CaseID == -1):
        raise fn.UserThrownError("Ensure you selected a single CaseID before submitting a milestone", {"CaseID": CaseID})

    #DB connection
    connection = sqlDB.connect()
    cursor = connection.cursor()

    #user executing details
    report_user = myContext.executing_user['PreferredUsername']
    report_user_id = myContext.executing_user['Oid']
    report_datetime = datetime.datetime.now()

    #append milestone into seperate milestone table with incremental ID and capture user details, in the report we only ever display the latest message within the gantt visual, with a full historic picture available through a bookmark show/hide button. This table has to be pre-created within a database (in this example I used a SQL database with SQL endpoint within the same Fabric workspace)
    append_milestone = "INSERT INTO [gantt_milestones].[milestones] (date_time, user_id, [user], milestone, CaseID) VALUES (?, ?, ?, ?, ?);"
    cursor.execute(append_milestone, (report_datetime, report_user_id, report_user, milestone, CaseID))

    #commit the data to the DB and close the connection
    connection.commit() 
    cursor.close() 
    connection.close()  

    #message displayed to the report user
    return "Milestone was added"
