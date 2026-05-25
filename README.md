1. Instala Git en el otro computador.

2. Clona el repositorio:
git clone https://github.com/Juanrp7/baxter_powerBi.git

3. cd baxter_powerBi

4. Si vas a usar el MCP de Power BI (Python):

pip install -r mcp/powerbi_desktop/requirements.txt

5. Abre Baxter.pbix en Power BI Desktop.

6. Levanta el servidor MCP:
python mcp/powerbi_desktop/server.py
