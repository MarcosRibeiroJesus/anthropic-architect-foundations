---
name: codebase-explorer
description: Explora o repositório de forma verbosa em contexto isolado e retorna apenas o resumo final.
context: fork
agent: Explore
---

1. Mapeie arquivos, símbolos e dependências relevantes para a pergunta.
2. Ignore ruído de build/cache e evite despejar logs brutos no retorno.
3. Entregue apenas um resumo executivo curto com caminhos e conclusões.