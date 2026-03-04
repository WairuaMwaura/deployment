#
# Import FastAPI (used to create APIs)
from fastapi import FastAPI
#
# Import StaticFiles to help serve static files e.g., HTML, JS, CSS from the
#   folder named 'static'
from fastapi.staticfiles import StaticFiles
#
# Import Calculator class
from calculator import Calculator
#
# Create the FastAPI app
app = FastAPI()


#
# Define an API route.
# When someone visits 'htps://.../calculate-sum?a=3&b=4', the calculate_sum_route
#   function runs.
@app.get("/calculate-sum")
def calculate_sum_route(a: int, b: int):
    #
    # Create an instance of the Calculator class
    calc = Calculator()
    #
    # Call the class method
    result = calc.sum(a, b)
    #
    # Send Python object but FastAPI automatically converts this Python 
    #   dictionary into a JSON response and sends it back to the browser.
    return {"result": [result]}


#
# Serve the homepage of the app when user requests the index route
#   i.e., index.html from the static folder
app.mount("/", StaticFiles(directory="static", html=True))