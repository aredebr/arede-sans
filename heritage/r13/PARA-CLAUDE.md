# a.rede — Concepção R13 para realização profissional

## Mandato e autoridade

Este material deve ser consumido após a aprovação artística de Marcel. Usar o documento institucional vigente https://docs.arede.dev.br/doc/marca-e-sistema-visual-dHYRfO64Ej e o Guia Mestre Arede. A marca mestra R — Ajuste Final é intocável. O objetivo é construir uma família tipográfica profissional com qualidade compatível com Google Fonts, sem decidir publicação, licença aberta, nome definitivo ou substituição das fontes institucionais. Source Serif 4 continua como voz institucional. Não iniciar publicação ou adoção nos produtos sem decisão própria.

## 1. Referências e continuidade

Preservar todo o acervo; R13 é um refinamento seletivo de R12, não um novo desenho. Usar `vetores/` da R13 e `INVENTARIO-R13.csv` como ponto de partida. A R12 original, com R10/R11 e patrimônio anterior, permanece no ZIP de base. `CONTRATO-R12.md` contém o contrato amplo de repertório e realização. As provas de R13 e o manifesto de alterações prevalecem nas formas efetivamente revisadas. Não adotar cegamente aproximações de máscaras raster ou traços SVG como contornos profissionais.

## 2. Decisões artísticas a preservar

- a sem perninha, e inclinado e boleado, r fluido: os vetores redondos R12 de todos os nove pesos foram mantidos byte a byte. Também A e R foram mantidos. A posição da assinatura em 600 permanece referência provisória; não impor o número se a qualidade óptica exigir outra interpretação. Nenhuma alteração no SVG mestre da marca.
- Precisão geométrica nas regiões retas. Junções curvas com tangência e transições controladas. Não confundir organicidade com irregularidade, nem arredondamento com qualidade.
- R13 redesenha seletivamente i,l,b,d,p,q,n,h,m,z,f,t,u,w,j,k nos nove pesos, corrigindo abaulamentos, descontinuidades, acúmulo local e terminais. As formas com haste e bojo conservam os descendentes e ascendentes essenciais. u/w preservam a linguagem curvilínea; revisar a distinção em leitura real.
- Light como referência de delicadeza; Regular, Medium e SemiBold como transição equilibrada; intensidades fortes com contraformas abertas e sem aparência inflada. A compensação de espessuras em R13 é instrumento de desenho, não fórmula que se deva impor à família toda.
- Itálico autoral: as 26 minúsculas próprias da R12 e seus sete capitais e seis numerais específicos foram mantidos. A R13 acrescenta esqueletos específicos às 19 capitais e quatro numerais restantes. São referências de construção, não glifos interpoláveis; preservar o gesto, o ritmo e a relação com a redonda. Inclinação provisória comum, não simples oblíquo da redonda. Rever contornos e junções de todos os pesos, sem reabrir as decisões artísticas gratuitamente.

## 3. Construção profissional

A família ainda precisa de desenho final dos contornos, controle de extremos, curvas cúbicas/quadráticas conforme a fonte escolhida, remoção de sobreposições, direção de contornos, limpeza de nós e coerência topológica entre mestres de cada estilo. Selecionar mestres e eixos por mérito, não converter automaticamente nove SVGs em nove fontes. Desenvolver wght variável, redonda e verdadeiro itálico. Investigar Text/Display e opsz; a prova em escala não constitui mestre óptico. Investigar largura apenas se agregar valor. Conservar compatibilidade geométrica ao interpolar e validar instâncias intermediárias.

As formas acentuadas e numerais compostos dependentes de bases revisadas foram atualizados em parte para manter a continuidade. Rever integralmente ancoragem, mark/mkmk, locl, normalização, componentes, diacríticos empilhados, i/j sem ponto, frações, ordinais e variantes tabulares. Os demais símbolos, alternativos e ligaturas conservam a direção R12, com limpeza profissional ainda necessária. Atualizar dependências que não foram recompostas nesta rodada (inclusive formas independentes/derivadas, ligaturas e sinais que reutilizem traços revisados).

Reconciliar as 528 posições da lista herdada com os glyphsets oficiais vigentes: GF Latin Core como meta mínima, Latin Plus e vietnamita por mérito. O inventário SVG não comprova cmap, shaping ou cobertura. Validar idiomas com leitores competentes quando necessário. Separar a.alt, zero.slash, fi, fl, ff, ffi, ffl e re.dlig; ligatura facultativa não deve afetar leitura ordinária. Não converter a marca numa ligação automática.

## 4. Espaçamento e utilização

O CSV de espaçamentos contém uma régua inicial para letras e algarismos nos dois estilos e nove pesos. O CSV de pares contém ajustes experimentais. A prova de R13 utiliza espaçamento diferenciado por tipo de forma; a R12 usava intervalo constante. Desenvolver métricas definitivas, kerning de classes, exceções, GPOS e shaping; usar o conjunto visual como referência, não como especificação numérica absoluta. Provar pares AV/VA/Ta/To/Wa/Yo, ar/re/ro/ra, fi/fl, il, g/9, u/w, O/0 e i/l/I/1. Verificar textos longos, tamanhos pequenos, documentos, editorial, interfaces e tabelas, fundo claro/escuro, zoom e leitura em contexto. A convivência com Source Serif 4 real está demonstrada na prancha 10, sem substituir a verificação com fontes instaladas.

## 5. Qualidade e evidências

Entregar originais editáveis (UFO/Glyphs ou formato equivalente), designspace, build reproduzível, fontes estáticas se necessárias e variáveis TTF/WOFF2 para uso admitido. Verificar requisitos vigentes do guia https://googlefonts.github.io/gf-guide/ e os glyphsets oficiais; executar validação com Fontspector/FontBakery no perfil pertinente, HarfBuzz, renderização real, testes de interpolação, acentos e métricas. Distinguir prova de desenho, fonte compilada, fonte qualificada e decisão de adoção. Não declarar pronto para Google Fonts antes de evidências. A direção é artística; decisões técnicas de produção delegadas devem preservá-la e explicitar compromissos materiais.

## 6. Evidência R13 e limites

9.540 referências SVG: 7.983 idênticas à R12; 1.557 atualizadas, incluindo composições dependentes. 144 formas redondas revisadas (16 letras x 9 pesos), 207 construções itálicas novas (23 x 9). Verificação de massa e componentes/contraformas em raster, não homologação geométrica. Um vazio de um pixel no Z itálico/600 foi identificado como artefato de amostragem e está explicitamente registrado. As formas ainda requerem desenho profissional, compatibilidade dos mestres, qualidade óptica e testes de fonte. A geração completa ocorreu no ambiente de trabalho; a extração independente foi verificada, a reexecução integral independente não terminou no limite disponível. A Source Serif 4 foi renderizada a partir da família autêntica fornecida por Marcel, mas os binários dessa fonte não acompanham o pacote.
