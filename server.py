# Importamos las librerias necesarias
import logging
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
import yfinance as yf
from typing import Dict, Any

"""Servidor MCP que proporciona herramientas para obtener cotizaciones de acciones 
y series de tiempo diarias usando las librerias yfinance."""

# Configuramos el logging
logging.basicConfig(filename="server.log", level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)
# Cargamos las variables de entorno desde el archivo .env
load_dotenv()
# Creamos la instancia del servidor MCP
mcp = FastMCP("AI Agent Server (MCP) Reto 4")


# Definimos la herramienta para obtener la cotización de una acción
@mcp.tool("get_stock_quote")
async def get_stock_quote(ticker: str) -> Dict[str, Any]:
    """Obtiene la cotización actual de una acción dada su ticker.
    ️Args:
        ticker (str): Símbolo bursátil de la acción (por ejemplo, AAPL para Apple).
    Returns:
        Dict[str, Any]: precio de la acción e información adicional."""
    try:
        logger.info(f"Fetching stock quote for {ticker}")
        stock = yf.Ticker(ticker)
        info = stock.info
        if not info:
            return {"error": f"No se encontró información para el ticker: {ticker}"}
        return {
            "ticker": ticker,
            "current_price": info.get("currentPrice"),
            "currency": info.get("currency"),
            "market": info.get("market"),
            "longName": info.get("longName")
        }
        
    except Exception as e:
        logger.error(f"Error al obtener la cotización para {ticker}: {e}")
        return {"error": f"Error al obtener la cotización para {ticker}: {e}"}

# Definimos la herramienta para obtener la serie de tiempo diaria de una acción
@mcp.tool("get_time_series_daily")
async def get_time_series_daily(ticker: str, outputsize: str = "compact") -> Dict[str, Any]:
    """Obtiene la serie de tiempo diaria de la acción
    Args:
        ticker (str):  ticker (str): Símbolo bursátil de la acción (por ejemplo, AAPL para Apple).
    Returns:
        Dict[str, Any]: precio historico de la acción (diario)"""
    try:
        logger.info(f"Fetching time series for {ticker} with outputsize {outputsize}")
        stock = yf.Ticker(ticker)
        period = "3mo" if outputsize == "compact" else "max"
        history = stock.history(period=period)
        
        data = []
        for date, row in history.iterrows():
            data.append({
                "date": date.isoformat(),
                "open": row["Open"],
                "high": row["High"],
                "low": row["Low"],
                "close": row["Close"],
                "volume": row["Volume"]
            })
        
        return {
            "ticker": ticker,
            "timeSeriesDaily": data
        }
    except Exception as e:
        logger.error(f"Error fetching time series for {ticker}: {str(e)}")
        return {"error": f"Failed to fetch time series for {ticker}"}
    
if __name__ == "__main__":
    mcp.run() 




    


