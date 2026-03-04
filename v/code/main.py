#
# Import FastAPI (used to create APIs)
from fastapi import FastAPI, Request
#
# Import StaticFiles to help serve static files e.g., HTML, JS, CSS from the
#   folder named 'static'
from fastapi.staticfiles import StaticFiles
#
# Import Calculator class
from active_clients import Client
#
# Create the FastAPI app
app = FastAPI()


#
# Define an API route.
# When someone visits 'htps://.../get_clients?month=3&year=2023', the get_client
#   function runs.
@app.post("/get_clients")
#
# Create async route function
async def get_clients(request: Request):
    #
    #
    json_data = await request.json()
    #
    # Get the month and year values from the response object and convert them
    #   from string to integer
    month = int(json_data.get("month"))
    year = int(json_data.get("year"))
    #
    # Create an instance of the Client class
    client = Client(month, year)
    #
    # Call the class method
    active_clients_df = client.get_active_clients()
    #
    # Convert DataFrame to a format that can be JSON serialized
    result = active_clients_df.to_dict(orient='records')
    #
    # Send Python object but FastAPI automatically converts this Python 
    #   dictionary into a JSON response and sends it back to the browser.
    return {"result": result}


#
# Serve the homepage of the app when user requests the index route
#   i.e., index.html from the static folder
app.mount("/", StaticFiles(directory="../static", html=True))