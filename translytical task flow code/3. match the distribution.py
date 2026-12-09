import datetime
import fabric.functions as fn
import logging 

udf = fn.UserDataFunctions()

#alias refers to the name of the sql connection to the database inside the fabric workspace, these have to be added within the translytical task flow interface by going to manage connections and adding the database so the data function can connect to it
@udf.connection(argName="sqlDB",alias="SQLDB") 
@udf.context(argName="myContext")
@udf.function()
def capture_game_input(
    sqlDB: fn.FabricSqlConnection
    ,myContext: fn.UserDataFunctionContext
    ,one: int
    ,two: int
    ,three: int
    ,four: int
    ,five: int
    ,six: int
    ,seven: int
    ,eight: int
    ,nine: int
    ,ten: int
    ) -> str: #independent input slicers accepting only numbers from the user within the report
    
    logging.info('UDF executing, please wait')

    #ensure there is an integer present
    numbers = [one,two,three,four,five,six,seven,eight,nine,ten]
    for number in numbers:
        try:
            result = number/10
            print(f"Result is {result}")
        except Exception as e:
            raise fn.UserThrownError(f"Ensure you have input a number for every input: {e}")

    #DB connection
    connection = sqlDB.connect()
    cursor = connection.cursor()

    #user executing details
    report_user = myContext.executing_user['PreferredUsername']
    report_user_id = myContext.executing_user['Oid']
    report_datetime = datetime.datetime.now()

    #append game data into a seperate distr_game table with incremental ID and capture user details, row level security is setup within the report and the workspace so users can only see their own results but can keep playing the game. This table has to be pre-created within a database (in this example I used a SQL database with SQL endpoint within the same Fabric workspace)
    append_game_data = "INSERT INTO [game_records].[distr_game] (date_time, user_id, [user], [1],[2],[3],[4],[5],[6],[7],[8],[9],[10]) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);"
    cursor.execute(append_game_data, (report_datetime, report_user_id, report_user,one,two,three,four,five,six,seven,eight,nine,ten))

    #commit the data to the DB
    connection.commit() 
    cursor.close() 
    connection.close()  

    #message displayed to the report user
    return "Values submitted, select your latest Game ID to see your results!"
