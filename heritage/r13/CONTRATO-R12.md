# a.rede — R12 | Concepção artística e contrato de realização

**Estado:** candidato para apreciação artística de Marcel. Este pacote complementa R10/R11; não é ordem para começar a realização antes da decisão do proprietário. Não substituir fontes institucionais nem publicar a família. A marca aprovada é intocável. Fonte de decisão: https://docs.arede.dev.br/doc/marca-e-sistema-visual-dHYRfO64Ej . Referência técnica a confirmar na realização: https://googlefonts.github.io/gf-guide/ e https://github.com/googlefonts/glyphsets . Não confundir meta de qualidade com aprovação de licença OFL, nome, submissão ou distribuição.

## 1. Natureza do desenho

A assinatura original inspira a família, mas conserva sua liberdade e vetor próprio. O a principal não tem perninha; preserva a diagonal ascendente, o bojo e a contraforma. O desenho do a R08/600 é âncora provisória, com escala e posição normalizadas; não impor o peso 600 caso a percepção final indique outra posição. O e preserva a diagonal boleada e a abertura, o r o arco curto e fluido; d e demais letras não devem ter saliências ornamentais. Não substituir por uma sans pronta. A Light é referência de delicadeza. Usar redondeza de precisão, não cápsulas infladas ou terminais arredondados mecanicamente. Conferir cada forma nas pranchas, em palavras e em texto. Manter o a alternativo com perninha apenas opcional.

## 2. Prioridades da redonda

Refinar curvas cúbicas, encontros haste/bojo de b,d,p,q,g e haste/ombro de n,m,h. As construções R12 já investigam a geometria comum e a união suavizada; completar a limpeza de tangência, continuidade, extremos, densidade local e preservação das contraformas. Não apagar hastes ou descendentes essenciais. Revisar g/9 (altura, cauda), u/w (número de arcos e abertura), i/l/I/1 (ponto, retorno discreto, barras e bandeira), O/0 (proporção, opção de zero cortado). O w curvilíneo permanece candidato; assegurar reconhecimento no texto corrido. Comparar s com a redondeza do a/e sem impor simetria matemática. Avaliar a qualidade dos traçados recuperados, que podem apresentar irregularidades de vetorização.

Capitais A,M,N,R,S,G,Q possuem propostas próprias, com diagonal, gesto, curvas e transições mais presentes. Preservar reconhecimento de cada letra e evitar que uma geometria genérica substitua essa expressão. Refinar o restante das capitais em relação à altura-x, ascendentes e largura visual. As pranchas 05–07 registram propostas a serem apreciadas, não contornos homologados.

## 3. Pesos, dimensões e uso óptico

Nove pesos investigados: 100–900. A régua R12 utiliza altura-x de referência 500, altura de capitais 700 e descendentes de referência 190 em unidades de desenho; não são UPM ou métricas finais aprovados. A espessura nominal de construção segue [25,35,45,57,69,81.4,95,108,121], com compensações por glifo, curvas e interseções; não impor esses números à fonte. Consultar o CSV de medições para detectar desvios; abrir contraformas e reduzir acúmulo quando necessário. Preservar a intensidade distintiva de cada peso. Testar 100/200 e 800/900, reduzir alcance se o mérito artístico exigir, sem sacrificar os pesos centrais. Definir mestres por mérito, não simplesmente nove arquivos independentes. Preservar topologia e correspondência de pontos. Verificar interpolação em instâncias intermediárias.

Investigar Text/Display e eixo opsz, mantendo a assinatura e o gesto: nos tamanhos pequenos, ampliar aberturas e espaçamento, corrigir traços finos e colisões, evitar pontos demasiado pequenos; nos grandes, maior delicadeza, compensações e tensão controlada. A prancha 15 demonstra escala e respiro, não desenho de mestre óptico. Larguras variáveis permanecem investigação, não obrigação. Implementar wght inicialmente e itálico verdadeiro, não inclinação CSS. Decidir demais eixos depois de provar o valor.

## 4. Numerais, acentos, símbolos e idiomas

Reconciliar o inventário de 528 posições com os glyphsets oficiais vigentes (GF Latin Core como objetivo mínimo; Latin Plus e vietnamita por mérito), registrar a versão e a diferença real. Construir cmap, espaço e NBSP, glifos não codificados, .notdef, marcas combinantes, ancoragem, mark/mkmk e normalização Unicode, testar texto decomposto e pré-composto. Atenção a cedilha, ogonek, horn, caron lateral, i sem ponto, marcas vietnamitas sobrepostas, capitais acentuadas, espaçamento e colisões. Os caracteres independentes Æ/æ, Œ/œ, ß/ẞ, þ/Þ, ð/Ð, ø/Ø, ł/Ł, đ/Đ, ħ/Ħ e outros têm construções candidatas; validar convenções com leitores competentes. Validar sinais monetários específicos, operadores, setas, frações, subscritos/sobrescritos e diacríticos de espaçamento; não tratar todas as construções complementares como aprovadas. Rever pesos fortes de símbolos para evitar manchas e manter legibilidade. Implementar numerais proporcionais e tabulares, zero cortado opcional, ordinais e frações por mérito. Provar datas, horas, unidades, BRL/EUR e tabelas numéricas sem saltos de alinhamento.

## 5. Itálico

As 26 minúsculas têm esqueletos próprios, desenvolvidos a partir da direção R08–R11 e estudos R02. Sete capitais A M N R S G Q e seis cifras 2 3 5 6 7 9 receberam traçados específicos. Outros 19 capitais e quatro numerais são adaptações estreitas/inclinadas de construção: completar seu desenho individual antes de considerar a concepção do itálico consolidada. A inclinação é provisória, não um valor final aprovado. Redefinir gesto, ritmo, entrada e saída dos traços, especialmente nas junções e descendentes. Não obrigar as duas variantes a ter os mesmos pontos de desenho; assegurar compatibilidade entre os mestres de cada estilo. Manter caracteres internacionais e marcas em harmonia com o ritmo itálico.

## 6. Liberdade criativa e OpenType

As oito formas alternativas/ligaturas por peso são referências redondas: a.alt, zero.slash, fi, fl, ff, ffi, ffl, re.dlig. Preservar principal e alternativo do a; não ligar automaticamente a assinatura nos textos. Fi/fl/ff/ffi/ffl devem resolver colisões sem prejudicar legibilidade. re.dlig é facultativa. Implementar GSUB após desenho, prever conjuntos estilísticos identificados, liga/dlig e zero, qualificar também no itálico. Não inventar uma variante de texto para a marca. GPOS e kerning por classes e exceções; revisar pares de referência a/e/r, diagonais, caixa alta, acentos e pontuação. Diferenciar design de comportamento no software.

## 7. Provas e realização

As pranchas 08,11,15,16,22 mostram composições, não legibilidade comprovada da fonte. Comparar com a Source Serif 4 autêntica em instalação própria (a referência inclusa é somente a palavra Mais). Não incorporar arquivos de fonte de terceiros neste acervo. Provar hierarquia alternada, texto longo, editorial, sistemas, documentos, publicidade, tabelas, fundos claros/escuros, zoom e tamanhos pequenos. Rever ritmo, distinção, conforto visual e eventual vocação funcional. Não substituir Manrope, Arede Display ou Source Serif 4 sem decisão posterior baseada em mérito.

Construir fontes profissionais com UFO/Glyphs ou outro formato editável, designspace e pipeline reproduzível com FontTools/fontmake e ferramentas adequadas. Não vetorizar cegamente máscaras nem converter todos os traços para contornos sem revisão. Limpar sobreposições, direções e autointerseções, extrema, curvas, componentes e pontos redundantes; conferir todas as instâncias. Produzir TTF/WOFF2 e, por necessidade, estáticas; testes de FontBakery/Fontspector no perfil Google Fonts vigente, HarfBuzz e renderizações reais em navegadores e sistemas operacionais, validação de cobertura e ancoragem. Corrigir avisos relevantes; documentar exceções com justificativa. Produzir prova comparativa de fontes compiladas e preservar versões. Não presumir aceite artístico por validação técnica.

## 8. Material de entrada e prioridade de fontes

1. Vetor mestre imutável em originais/Arede-R-Ajuste-Final.svg.
2. Decisões expressas em Marca e sistema visual e aprovações artísticas anteriores, preservadas nos ZIPs originais.
3. R12 como evolução candidata: vetores com proveniência, pranchas e inventários. Se houver discrepância, não substituir a referência aprovada por aproximação de raster. Apresentar a divergência com prova comparativa.
4. R10/R11/R08 e estudos anteriores para recuperação e verificação. Nunca apagar patrimônio.

Não iniciar submissão, adoção institucional, publicação, contratação ou gasto. A conclusão artística depende da apreciação das propostas, incluindo os pontos pendentes acima. O presente acervo não constitui licença de terceiros ou fonte homologada.
