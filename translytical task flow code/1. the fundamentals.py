import datetime
import fabric.functions as fn
import logging

udf = fn.UserDataFunctions()

#basic function allowing you to showcase this data function being executed from within the workspace, returning results inside the power bi report based on an input slicer where the user types their text input (locally or in the workspace)
@udf.function()
def hello_fabric(name: str) -> str:
    logging.info('Python UDF trigger function processed a request.')

    return f"Welcome to my talk on Translytical Data Flows, {name}, at {datetime.datetime.now()}!"


#adapting one of the sample codes that can be inserted through the translytical task flow interface from within a fabric workspace. UDF Data Types > UserDataFunctionContext. In Power BI we ask for their age as a joke to showcase we can return their user details based on who's accessing the report.
@udf.context(argName="myContext")
@udf.function()
def all_user_details(myContext: fn.UserDataFunctionContext, howOld: str) -> str:
    logging.info('Let us have a look')
    return f"Are you sure you are {howOld} years old {myContext.executing_user['PreferredUsername']}? I know everything... oid = {myContext.executing_user['Oid']}, TenantId = {myContext.executing_user['TenantId']}, InvocationId = {myContext.invocation_id}"


