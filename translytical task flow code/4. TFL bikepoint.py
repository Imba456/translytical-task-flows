import fabric.functions as fn
import logging
import requests

#api endpoint used to obtain available rental bikes at selected stations/terminals by the user from within the report
api_endpoint = 'https://api.tfl.gov.uk/BikePoint/'

udf = fn.UserDataFunctions()

@udf.context(argName="myContext")
@udf.function()
def get_bikepoints(myContext: fn.UserDataFunctionContext, Terminals: str) -> str: #terminals are select by the report user within the icon map pro visual
    
    logging.info('UDF executing, please wait')

    #up to three terminals can be selected, each terminal requires one api call. error if it's outside the range of 1-3 and show the relevant message to the report user
    list_of_terminals = Terminals.split(",")
    list_items = len(list_of_terminals)
    if list_items>3:
        raise fn.UserThrownError("Ensure you selected a maximum of 3 Terminals", {"Terminal Count": list_items})
    elif list_items ==0:
        raise fn.UserThrownError("Ensure you selected between 1 and 3 Terminals", {"Terminal Count": list_items})
    else:
        responses = []

        for terminal in list_of_terminals:
            response = requests.get(api_endpoint + terminal)
            status_code = response.status_code

            responses.append({
                "terminal":terminal
                ,"status_code": status_code
                ,"response": response.json()
            })
        
        #process results and if successfull api responses, store them in a dataframe for now
        data_frame = []

        for item in responses:
            if 200<=item["status_code"]<300 and item["response"]:
                data = item["response"]
                # Extract bike count from additionalProperties
                NbBikes_property = next(
                    (
                        prop
                        for prop in data.get("additionalProperties", [])
                        if isinstance(prop, dict) and prop.get("key") == "NbBikes"
                    ),
                    None
                )

                NbBikes = NbBikes_property .get("value")
                Modified = NbBikes_property .get("modified")

                data_frame.append({
                    "Terminal": item["terminal"]
                    ,"StreetName": data.get("commonName")
                    ,"Bikes available": NbBikes
                    ,"Modified": Modified
                })
            if 300<=item["status_code"]<500:
                data_frame.append({
                    "Terminal": item["terminal"]+" not found"
                    ,"StreetName": ""
                    ,"Bikes available":""
                    ,"Modified": ""
                })

        #simple list table for user to see the in a text formatted table, to act on, but not to be stored
        output = []

        #format the user executing details to display
        report_user = myContext.executing_user['PreferredUsername']
        user_thanks = report_user.split("@")[0]
        output.append(f'Deng team appreciate your patience: {user_thanks}')
        output.append("=" * 40) #basic formatting to act as dividers in the message
        output.append("")

        #cycle through the dataframe and parse the results into a text format
        for row in data_frame:
            output.append(
                f"Terminal: {row['Terminal']}\n"
                f"Street Name: {row['StreetName']}\n"
                f"Bikes Available: {row['Bikes available']}\n"
                f"Last Updated: {row['Modified']}\n"
                f"{'-' * 40}" #basic formatting to act as dividers in the message 
            )

        return "\n".join(output)