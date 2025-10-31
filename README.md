# AI Stock Analysis Agent

This project demonstrates a client-server architecture where an AI agent, built with LangChain and LangGraph, uses a set of tools provided by a separate server process to answer questions about financial stock data.

The communication between the client (agent) and the server (tools) is handled using the Multi-Process Communication (MCP) library, allowing for a clean separation of concerns.

## Components

### 1. `server.py` - The Tool Server

This script acts as a dedicated server that exposes financial data tools to any connected client.

-   **Framework**: Built using `FastMCP`.
-   **Functionality**: It connects to the `yfinance` library to provide real-world financial data.
-   **Tools Exposed**:
    -   `get_stock_quote(ticker: str)`: Fetches the current stock price and company information for a given ticker symbol.
    -   `get_time_series_daily(ticker: str)`: Retrieves historical daily stock data (open, high, low, close, volume) for a given ticker.
-   **Logging**: All server activity, including tool requests and potential errors, is logged to `server.log`.

### 2. `cliente.py` - The AI Agent Client

This is the main application that users interact with. It contains the AI agent's logic.

-   **Framework**: Uses `langgraph.prebuilt.create_react_agent` to create a ReAct (Reason+Act) agent.
-   **Functionality**:
    1.  Starts the `server.py` process automatically in the background using `MultiServerMCPClient`.
    2.  Connects to the server and dynamically discovers the available tools (`get_stock_quote`, `get_time_series_daily`).
    3.  Takes user queries about stocks.
    4.  The agent reasons about the query, decides which tool to use, and calls it.
    5.  Receives the data from the server and formulates a final, human-readable answer.
-   **Logging**: The agent's decision-making process and interactions with the server are logged to `cliente.log`.

## How It Works

1.  The user executes `python cliente.py`.
2.  The `MultiServerMCPClient` in `cliente.py` launches `server.py` as a separate, managed subprocess. Communication is established over standard input/output (stdio).
3.  The client asks the server for its list of available tools.
4.  The ReAct agent is initialized with these tools.
5.  The agent receives a query, for example: *"What is the price of Nvidia stock?"*
6.  The agent's LLM (e.g., GPT-4o) determines that it needs to use the `get_stock_quote` tool with the input `"NVDA"`.
7.  The client sends a tool-call request to the server.
8.  The server receives the request, executes the `get_stock_quote` function, fetches the data from `yfinance`, and sends the result back to the client.
9.  The agent receives the stock data, determines it has enough information, and generates the final answer for the user.
10. The `finally` block in `cliente.py` ensures the server process is shut down cleanly when the program exits.

## Setup and Installation

1.  **Prerequisites**: Python 3.8+

2.  **Environment**: It is highly recommended to use a virtual environment.
    ```bash
    python -m venv .venv
    source .venv/bin/activate  # On Windows, use `.venv\Scripts\activate`
    ```

3.  **Dependencies**: Install the required Python libraries.
    ```bash
    pip install langchain langgraph langchain-openai langchain-mcp-adapters mcp yfinance python-dotenv
    ```

4.  **API Key**: Create a `.env` file in the root of the project and add your OpenAI API key:
    ```
    # .env
    OPENAI_API_KEY="sk-..."
    ```

## How to Run

You only need to run the client script. It will handle starting the server automatically.

```bash
python cliente.py
```

You will see the agent's thought process and final answers printed to the console.

## Logging

This project generates two log files, which are invaluable for debugging:

-   **`cliente.log`**: Shows the agent's lifecycle, including when it fetches tools and the queries it processes.
-   **`server.log`**: Shows when the server starts, which tools are being called, the parameters they receive, and any errors encountered during execution (e.g., from the `yfinance` API).

By inspecting these logs, you can trace the entire flow of a query from the agent's initial thought to the tool's execution and the final response.
