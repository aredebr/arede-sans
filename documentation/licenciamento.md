# Arede Sans: condições de licenciamento para decisão

## Decisão (2026-12-16)

Marcel decidiu por **código aberto, com o Google Fonts em vista**: SIL Open Font License 1.1 (opção B), **sem Reserved Font Name** porque o Google Fonts não aceita. Titulares do copyright: Marcel Arêde e Márcio Arêde (`AUTHORS.txt`). Em 2026-12-16, em seguida, o Marcel autorizou a publicação pública sob a OFL 1.1 e a submissão ao Google Fonts (versão 1.000, repositório aberto).

Aplicado: `OFL.txt`, `AUTHORS.txt` e as strings de licença (nameID 13 e 14) em todas as fontes. O texto de copyright (nameID 0) e a primeira linha de `OFL.txt` agora levam a URL do repositório (`Copyright 2026 The Arede Sans Project Authors (https://github.com/aredebr/arede-sans)`), a versão é 1.000 e `scripts/qa.sh` não exclui mais nenhuma checagem. O vendor ID fica vazio: o Google Fonts o define na entrada. Resta, e é ato pessoal dos titulares, o acordo de contribuinte (CLA) do Google Fonts e as declarações da submissão. Sobre o nome, Marcel pesquisou no Google e não encontrou nada igual; uma busca de anterioridade no INPI é opcional e não bloqueia.

O texto abaixo é o documento de apoio original, mantido como registro das opções.

---

Documento de apoio à decisão do Marcel. Não é parecer jurídico.

## O que está fixado

- Nome definitivo: **Arede Sans** (aprovado em 2026-12-16).
- Versão atual: 0.004, aprovada artisticamente. Uso institucional privado.
- O repositório `aredebr/arede-sans` é privado e não tem arquivo de licença de propósito.

## Procedência (o que eu conferi)

| Ponto | Resultado |
| --- | --- |
| Contornos | Todos saem dos vetores da R13 (`heritage/r13/vetores`) por scripts do repositório. Nenhum contorno vem de fonte de terceiros. |
| Source Serif 4, Source Sans 3, Manrope | Usadas só como referência de medição e de comparação visual (`scripts/medir*.py`, provas). Nenhum contorno foi copiado e nenhum arquivo dessas fontes está no Git (ficam em `build/refs`, fora do repositório). Medir uma fonte para comparar não a torna origem da Arede Sans. |
| Fontes de terceiros embutidas | Nenhuma no Git, fora a própria Arede Sans no espécime HTML. O pacote R13 em `heritage` cita a Source Serif 4 só em texto e em comparação. |
| Ferramentas de construção | fontTools, fontmake, ufo2ft e gftools (MIT ou Apache 2.0) e ttfautohint (FreeType License ou GPLv2). O ttfautohint tem exceção própria: o bytecode que ele embute nas fontes pode ser copiado, distribuído e modificado sem seguir a FTL nem a GPL. Nada disso condiciona a licença da fonte. |
| Titular no arquivo da fonte | O campo de copyright hoje diz "Copyright 2026 The Arede Sans Project Authors". É texto provisório: não nomeia o titular. Precisa ser trocado depois que você definir quem é. |
| Vendor ID, URL de copyright, texto de licença nas tabelas `name` | Ausentes de propósito. Entram quando a licença for decidida. |

Conclusão: a a.rede tem, até onde o repositório mostra, domínio integral sobre o desenho. Isso permite escolher qualquer das opções abaixo e mudar depois (a titular pode relicenciar o que é só dela).

## Um ponto que muda o que "privado" significa

Fonte usada em site ou aplicativo web é baixada pelo navegador de quem visita. Qualquer pessoa consegue extrair o WOFF2. Então "uso institucional privado" é real para documentos, apresentações e materiais internos, mas colocar a Arede Sans em arede.me, arede.dev ou em site público é, na prática, distribuir o arquivo. A licença escolhida precisa cobrir isso desde já, mesmo sem publicação formal.

## Opções

**A. Proprietária, uso licenciado pela a.rede.** Todos os direitos reservados. Um termo de uso curto autoriza: colaboradores, fornecedores e parceiros contratados (agências, gráficas, designers) a usar em trabalhos da a.rede; uso em sites e produtos da a.rede (incluindo servir o WOFF2); incorporação em PDF e apresentações; proíbe redistribuir o arquivo, vender, modificar e renomear fora da a.rede.
Efeito: controle total e coerência com "uso privado". Custo: redigir e manter o termo, e cada terceiro que receber a fonte aceita o termo. Quem extrair o WOFF2 de um site fica em zona cinzenta, como acontece com qualquer fonte proprietária.

**B. SIL Open Font License 1.1.** Livre para usar, estudar, modificar e redistribuir, inclusive em comercial, com a regra de que a fonte não pode ser vendida sozinha e derivadas não podem usar o nome reservado. Pode reservar o nome "Arede Sans" (Reserved Font Name). É a licença exigida para entrar no Google Fonts.
Efeito: nenhuma barreira para ninguém. Custo: não dá para revogar para quem já recebeu; outros podem forkar (com outro nome) e redistribuir. Exige publicar o texto da licença e o copyright junto com a fonte.

**C. Caminho em duas etapas (minha recomendação).** Começar com A para o uso institucional já iniciado e deixar B como decisão futura, se e quando houver uma decisão de publicação. Como a titular é só a a.rede, passar de A para B depois é possível; o inverso não é, porque o que sai sob B continua livre. Começar por A não fecha nenhuma porta.

**Descartadas:** Apache 2.0 e MIT, que não foram feitas para fontes e deixam de fora questões como nome e uso embutido; Creative Commons (as próprias CC desaconselham para software e fontes).

## O que preciso de você para qualquer opção

1. Quem é a titular dos direitos no campo de copyright (a a.rede ou a pessoa jurídica que a administra) e o texto exato do copyright.
2. A opção: A, B ou C.
3. Se for A ou C: quem pode receber a fonte (só equipe, também fornecedores, também clientes da arede.me que vejam materiais com a fonte) e se o uso em arede.me e arede.dev está dentro do termo.
4. Se algum dia for B: as 4 letras do vendor ID, a versão 1.000 e a URL de copyright, e a retirada das três exclusões de `scripts/qa.sh`.
5. Nome como marca: se você quer proteger "Arede Sans" como marca, a pesquisa de anterioridade no INPI vem antes de qualquer publicação. É decisão e pedido seus, não está feito.

## O que eu faço quando você decidir

Troco o copyright e acrescento licença e URL às tabelas da fonte (nameID 0, 13, 14 e vendor ID, quando couber), coloco o arquivo de licença no repositório, reconstruo, rodo toda a verificação e publico a versão interna correspondente. Nada disso foi feito agora.
