//
// Create a function that returns no value but a Promise.
async function get_active_clients(): Promise<void> {
    //
    // Search for the input elements in the HTML DOM
    const month_element: HTMLInputElement | null = document.querySelector("#month");
    const year_element: HTMLInputElement | null = document.querySelector("#year");
    // 
    // If the input elements return null, then then the function should return/stop running.
    if (!month_element || !year_element) return;
    //
    // Read the values from the input fields (these values are received as string regardless of user typing number).
    const month: string = month_element.value;
    const year: string = year_element.value;
    // 
    // Create a data object to send to the Uvicorn server. (Servers understand stringified objects format i.e., "{ month:1, year:2024 }").
    const payload = JSON.stringify({ month:month, year:year });
    //
    // Send request to FastAPI's Uvicorn server (which is on port 8000 above) using fetch().
    // fetch() is the browser's built-in way of talking to a server without reloading the page.
    const response: Response = await fetch("http://127.0.0.1:8000/get_clients",
        // 
        // Configure the request using the options object (second parameter of fetch()).
        {
            //
            // Tell the server that I am sending data (i.e., month = 1 and year = 2024).
            method: "POST",
            //
            // Tell the server that the data is in JSON format.
            headers: { "Content-Type": "application/json" },
            // 
            // The actual data I am sending to the server.
            body: payload
        }
    )
    //
    // Parse/convert the stringified object to a usable JS object i.e., {"result": [50]} instead of "{result": [50]}"".
    const data: { result: number[] } = await response.json();
}