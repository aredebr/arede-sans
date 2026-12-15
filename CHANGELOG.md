# Changelog

## Não publicado

- Fundação do repositório privado `aredebr/arede-sans` (nome de trabalho).
- Patrimônio R13 copiado para `heritage/r13` com manifesto de checksums. O zip base R12 não é versionado; só o hash.
- Auditoria dos 9.540 SVGs: itálico 526/526 glifos compatíveis entre os 9 pesos; romano 439 compatíveis e 87 incompatíveis (10 letras base `a c e g o r s v x y` e seus compostos), que vêm de vetorização de raster e serão redesenhadas.
- Conversor analítico de traço em contorno (`scripts/arede_sans`): estrutura idêntica entre pesos, terminais e junções redondos. Validado contra o Skia em 8.685 contornos (romano compatível e itálico): sem erros, mediana de divergência 0,05% a 0,08%, máximo 1,25% (anéis finos do peso 100).
