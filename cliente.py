# Importamos las librerias necesarias
import os, sys, asyncio
from pathlib import Path
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langchain_mcp_adapters.client import MultiServerMCPClient
import logging
# Configuramos el logging
logging.basicConfig(filename="cliente.log", level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Definimos la función para limpiar el entorno y evitar conflictos con PYTHONHOME/PYTHONPATH
def _clean_env(env: dict) -> dict:
    env = dict(env)
    env.pop("PYTHONHOME", None)
    env.pop("PYTHONPATH", None)
    return env

# Función principal asincrónica
async def main():
    # Cargamos las variables de entorno
    load_dotenv()
    # Verificamos que la clave de OpenAI esté presente
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ Falta OPENAI_API_KEY en .env"); return

    # Lanza el server local por STDIO usando el Python del venv actual
    python_exe = sys.executable
    cwd = str(Path(__file__).parent.resolve())
    # Configuramos el cliente MCP
    client = MultiServerMCPClient({
        "stock": {
            "command": python_exe,
            "args": ["-u", "server.py"],
            "transport": "stdio",
            "cwd": cwd,
            "env": _clean_env(os.environ),
        }
    })

    try:
        # Obtener herramientas del servidor
        logger.info("Obteniendo herramientas del servidor...")
        tools = await client.get_tools()
        # Crear el agente ReAct con las herramientas obtenidas
        agent = create_react_agent(ChatOpenAI(model="gpt-4o", temperature=0), tools) 
        # Realizamos dos consultas con las que el servidor mcp debe de interactuar
        # usando las herramientas disponibles
        # Primera consulta
        query = "¿Cuál es el precio de las acciones de Nvidia?"
        logger.info(f"Sending query: %s", query)
        resp = await agent.ainvoke({"messages": [{"role": "user", "content": query}]})
        print("Query:", query)
        print("\n🔍  Respuesta del agente:\n", resp["messages"][-1].content)
        print("\n" + "="*50 + "\n")
        # Segunda consulta
        query = "¿Cuál es el precio historico diario de los ultimos 5 dias de las acciones de Grupo Bimbo? Utiliza unicamente las herramientas disponibles."
        logger.info(f"Sending query: %s", query)
        resp = await agent.ainvoke({"messages": [{"role": "user", "content": query}]})
        print("Query:", query)
        print("\n🔍  Respuesta del agente:\n", resp["messages"][-1].content)
        print("\n" + "="*50 + "\n")

    finally:
        # Cerrar procesos/recursos
        try:
            await client.close_all()
        except AttributeError:
            try:
                await client.shutdown()
            except AttributeError:
                pass

# Ejecutamos la función principal
if __name__ == "__main__":
    asyncio.run(main())