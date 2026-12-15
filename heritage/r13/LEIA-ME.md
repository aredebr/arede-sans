# a.rede — R13 / A precisão do gesto

**Candidato a encerramento da concepção artística.** Não é fonte compilada, certificação Google Fonts, decisão de licença, ordem de publicação nem adoção no produto. A aprovação visual de Marcel é a fronteira para o encaminhamento profissional.

## Apreciar primeiro

Abra `APRECIAR.html` em um navegador local ou os PNGs da pasta `pranchas`. Cada prancha também tem SVG editável; as comparações R10 preservam as imagens originais incorporadas, e as amostras da família própria são referências SVG reais. A Source Serif 4 é renderizada a partir do ZIP fornecido por Marcel; seu arquivo de fonte não é redistribuído neste acervo.

## O patrimônio

- `base/arede-tipografia-R12-para-apreciacao-e-Claude.zip`: original R12 intacto, com a linhagem anterior e as regras de concepção.
- `vetores/`: conjunto completo R13 de referências. Usar este conjunto como ponta do trabalho; não substituir os SVGs por versões anteriores indiscriminadamente.
- `ALTERACOES-R13.csv`: proveniência, hashes anterior e atual e motivo de cada atualização.
- `INVENTARIO-R13.csv`: inventário integral das referências, com estatuto de construção.
- `COBERTURA-REFERENCIA-R12.csv`: lista de trabalho herdada, não certificação de cobertura.
- `MEDICOES-R13.csv`, `MEDICOES-ITALICO-R13.csv`: triagem de amostras, não critério artístico absoluto.
- `ESPACAMENTO-CANDIDATO.csv`, `PARES-CANDIDATOS.csv`: proposta inicial de métricas e pares em unidades de desenho, não GPOS homologado.
- `PARA-CLAUDE.md`: direção de realização; `CONTRATO-R12.md`: condições anteriores que continuam válidas quando não substituídas pela R13.

## Reprodução

Python e dependências de `requirements.txt` (as versões são herdadas da R12). Fontes auxiliares de legenda: resolução local por fonte instalada, com AREDE_AUX_REGULAR, AREDE_AUX_BOLD e AREDE_AUX_SERIF como overrides. Nenhum caminho absoluto de máquina é exigido. A composição SVG de legendas pode variar com fontes auxiliares disponíveis.

```sh
python -m pip install -r requirements.txt
python refinar.py
# opcional, com o ZIP original da Source Serif 4 fornecido pelo usuário:
python refinar.py --serif-zip /caminho/local/Source_Serif_4.zip
# apenas recriar provas, sem substituir os vetores:
python refinar.py --proofs-only --serif-zip /caminho/local/Source_Serif_4.zip
```

O script prepara a cópia de R12 em `base/arede-r12-concepcao` quando necessário. Também aceita `--base /caminho/da/R12/extraida`. A regeneração integral recria `vetores/` nesta pasta, portanto não usar sobre matrizes profissionais posteriormente editadas. Os arquivos originais são preservados. A geração completa e renderização foram realizadas a partir da R12 existente; a extração e preparação da base em pasta independente foram verificadas, mas a segunda execução integral atingiu limite de tempo. Execução nativa no macOS não verificada. As pranchas entregues são as da execução concluída.
