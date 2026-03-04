//
// This function is called when the user clicks the button
async function callPythonAPI() {
    //
    // Get values from the input fields
    const a = document.getElementById("valueA").value;
    const b = document.getElementById("valueB").value;
    //
    // Build the URL with query parameters i.e.,
    // host.ip.address:port_num/route_name?parameters_for_route_function
    const url = `http://127.0.0.1:8000/calculate-sum?a=${a}&b=${b}`;
    //
    // Send request to FastAPI's Uvicorn server (which is on port 8000 above) using fetch()
    // fetch() is the browser's built-in way of talking to a server without reloading the page.
    const response = await fetch(url);
    //
    // Parse the JSON object to a usable JS object i.e., data = {"result": [50]}
    const data = await response.json();
    //
    // DEBUG
    console.log(data);
    //
    // Show result on the page
    document.getElementById("output").innerText = "Result from Python: " + data.result[0];
}