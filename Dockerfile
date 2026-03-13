FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml README.md ./
COPY bokmal_samisk_mcp/ bokmal_samisk_mcp/
COPY dictionaries/ dictionaries/

RUN pip install --no-cache-dir .

ENV MCP_HOST=0.0.0.0
EXPOSE 8000

CMD ["bokmal-samisk-mcp"]
