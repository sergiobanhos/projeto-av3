Proposta de Trabalho — Computação Distribuída
Título provisório
Escalabilidade em Inferência de Visão Computacional com Computação Distribuída e
Balanceamento de Carga
1. Contexto do trabalho
O presente trabalho será desenvolvido para a disciplina de Computação Distribuída e terá como
objetivo estudar, demonstrar e analisar uma arquitetura distribuída aplicada a um problema moderno
de alta demanda computacional: o processamento de imagens por modelos de visão computacional.
A proposta une dois temas importantes da computação atual: inteligência artificial aplicada à visão
computacional e infraestrutura distribuída para escalabilidade. O foco principal não será criar um
novo modelo de inteligência artificial, mas sim demonstrar como uma aplicação que utiliza inferência
de IA pode se beneficiar de uma arquitetura distribuída para lidar com grande volume de requisições.
A ideia central é simular um cenário semelhante ao de sistemas inteligentes de trânsito, nos quais
câmeras espalhadas por uma cidade capturam imagens ou frames continuamente. Essas imagens
podem ser usadas para identificar veículos, detectar padrões de tráfego, reconhecer situações de risco
ou auxiliar na fiscalização urbana. Como esse tipo de sistema pode gerar milhares ou milhões de
imagens ao longo do tempo, uma arquitetura centralizada pode não ser suficiente para processar tudo
com bom desempenho.
Dessa forma, o trabalho irá propor e implementar uma aplicação prática capaz de receber imagens,
executar uma inferência de visão computacional e comparar o desempenho da aplicação em dois
cenários: uma execução centralizada, com apenas uma instância da API, e uma execução distribuída,
com múltiplas instâncias balanceadas por carga.
2. Problema central
Com o crescimento das cidades inteligentes, sistemas de monitoramento por câmeras passaram a
gerar uma quantidade cada vez maior de dados visuais. Em um cenário de trânsito urbano, por
exemplo, diversas câmeras podem capturar imagens de ruas, avenidas, cruzamentos e semáforos em
tempo quase real.
Essas imagens podem ser processadas por modelos de visão computacional para identificar veículos,
estimar fluxo de trânsito, detectar possíveis infrações ou apoiar decisões automatizadas. No entanto,
esse processamento costuma ser computacionalmente pesado, principalmente quando envolve
modelos de inteligência artificial.
O problema central estudado neste trabalho é:
Como uma arquitetura distribuída pode melhorar o desempenho e a escalabilidade
de uma aplicação de inferência de visão computacional submetida a um grande
volume de imagens?
1
Em uma arquitetura centralizada, todas as imagens são enviadas para uma única instância da
aplicação. Isso pode gerar gargalos, aumento do tempo de resposta, filas de espera, falhas por
sobrecarga e baixa disponibilidade. Já em uma arquitetura distribuída, o processamento pode ser
dividido entre múltiplas instâncias, permitindo melhor aproveitamento dos recursos computacionais e
maior capacidade de atendimento.
3. Objetivo geral
O objetivo geral do trabalho é analisar o impacto da computação distribuída no desempenho de uma
aplicação de inferência de visão computacional, comparando uma arquitetura centralizada com uma
arquitetura distribuída baseada em múltiplas instâncias e balanceamento de carga.
4. Objetivos específicos
Estudar conceitos de computação distribuída aplicados a aplicações modernas em nuvem.
Explicar o papel do balanceamento de carga em sistemas escaláveis.
Demonstrar como múltiplas instâncias de uma API podem dividir o processamento de
requisições.
Implementar uma API capaz de receber imagens e executar uma inferência de visão
computacional.
Simular uma carga elevada de requisições representando múltiplas câmeras enviando imagens
simultaneamente.
Comparar métricas de desempenho entre uma execução centralizada e uma execução
distribuída.
Relacionar os resultados obtidos com conceitos de escalabilidade, disponibilidade e paralelismo
em sistemas distribuídos.
5. O que será desenvolvido na aplicação prática
A aplicação prática será uma API de inferência de visão computacional inspirada em um sistema de
análise de imagens de trânsito.
A aplicação receberá imagens por meio de uma requisição HTTP e executará uma inferência para
identificar objetos presentes na imagem, como carros, ônibus, caminhões, motos ou pessoas. Para isso,
poderá ser utilizado um modelo pronto e leve de visão computacional, como YOLO em uma versão
reduzida, ou uma inferência simulada caso o foco da entrega fique mais direcionado à arquitetura
distribuída e aos testes de desempenho.
A aplicação será organizada em containers, permitindo que várias instâncias da API sejam executadas
ao mesmo tempo. Um balanceador de carga, como o Nginx, ficará responsável por receber as
requisições e distribuí-las entre as instâncias disponíveis.
A arquitetura prática proposta será:
Simulador de câmeras / Teste de carga
 ↓
Balanceador de carga
 ↓
Instância 1 da API de inferência
•
•
•
•
•
•
•
2
Instância 2 da API de inferência
Instância 3 da API de inferência
 ↓
Modelo de visão computacional
A API poderá retornar uma resposta contendo informações como:
{
"instance": "inference-api-2",
"processingTimeMs": 240,
"detections": [
{
"class": "car",
"confidence": 0.91
},
{
"class": "truck",
"confidence": 0.84
}
]
}
O campo instance será importante para demonstrar que diferentes instâncias estão processando as
imagens, evidenciando o funcionamento do balanceamento de carga.
6. Cenários de comparação
O trabalho irá comparar o comportamento da aplicação em diferentes cenários.
Cenário 1 — Execução centralizada
Neste cenário, apenas uma instância da API estará disponível para processar todas as imagens
recebidas.
Cliente / Simulador → API única → Modelo de visão computacional
Esse cenário representa uma aplicação centralizada, na qual todo o processamento depende de um
único ponto de execução. Serão observados possíveis gargalos, aumento do tempo médio de resposta
e limitação na quantidade de imagens processadas por segundo.
Cenário 2 — Execução distribuída com múltiplas instâncias
Neste cenário, várias instâncias da API estarão em execução simultaneamente, e um balanceador de
carga distribuirá as requisições entre elas.
3
Cliente / Simulador → Load Balancer → API 1
 → API 2
 → API 3
Esse cenário representa uma arquitetura distribuída, permitindo que o processamento seja realizado de
forma paralela por diferentes instâncias.
Cenário 3 — Escalabilidade horizontal
Caso haja tempo, também poderá ser feito um terceiro cenário aumentando o número de instâncias,
por exemplo de 3 para 5, com o objetivo de observar se a aplicação consegue melhorar sua vazão ao
adicionar novos nós de processamento.
7. Métricas analisadas
Para comparar os cenários, serão utilizadas métricas simples de desempenho, como:
tempo total para processar um conjunto de imagens;
tempo médio de resposta por requisição;
quantidade de requisições processadas por segundo;
número de falhas ou timeouts;
distribuição das requisições entre as instâncias;
diferença de desempenho entre uma e múltiplas instâncias.
Essas métricas permitirão observar, de forma prática, como a distribuição de carga pode melhorar o
desempenho de uma aplicação submetida a muitas requisições simultâneas.
8. Relação com Computação Distribuída
A proposta possui relação direta com Computação Distribuída, pois envolve a divisão de uma carga de
trabalho entre múltiplos processos ou serviços executando de forma independente.
Os principais conceitos da disciplina presentes no trabalho serão:
sistemas distribuídos: a aplicação será composta por múltiplas instâncias independentes que
cooperam para atender às requisições;
comunicação via rede: o cliente enviará imagens para a API por meio de requisições HTTP;
balanceamento de carga: as requisições serão distribuídas entre diferentes instâncias;
escalabilidade horizontal: novas instâncias poderão ser adicionadas para aumentar a
capacidade de processamento;
paralelismo: diferentes imagens poderão ser processadas simultaneamente;
disponibilidade: múltiplas instâncias reduzem a dependência de um único ponto de
processamento;
containers: a aplicação será empacotada em containers para facilitar a replicação e execução
dos serviços;
computação em nuvem: a arquitetura representa um modelo comum de aplicações modernas
implantadas em ambientes de nuvem.
•
•
•
•
•
•
•
•
•
•
•
•
•
•
4
9. O que será abordado no artigo
O artigo será estruturado para apresentar o problema, a base teórica, a arquitetura proposta, a
aplicação desenvolvida e os resultados da comparação entre os cenários.
9.1 Introdução
Na introdução, será apresentado o crescimento de aplicações baseadas em dados visuais e inteligência
artificial, especialmente em contextos como cidades inteligentes, trânsito urbano e monitoramento por
câmeras. Também será explicado o desafio de processar grandes volumes de imagens em tempo
adequado.
9.2 Fundamentação teórica
Nesta seção, serão abordados os principais conceitos necessários para entender o trabalho:
computação distribuída;
computação em nuvem;
visão computacional;
inferência de modelos de inteligência artificial;
containers;
balanceamento de carga;
escalabilidade horizontal;
disponibilidade e desempenho.
9.3 Problema estudado
Será descrito o problema de processar muitas imagens simultaneamente em uma arquitetura
centralizada, explicando os riscos de gargalo, lentidão e indisponibilidade.
9.4 Arquitetura proposta
Será apresentada a arquitetura distribuída da aplicação, composta por um simulador de carga, um
balanceador de carga e múltiplas instâncias da API de inferência.
9.5 Aplicação prática desenvolvida
Nesta seção, será descrita a implementação da aplicação, incluindo as tecnologias utilizadas, os
endpoints disponíveis, o funcionamento da inferência e a forma de execução com containers.
9.6 Experimentos e resultados
Serão apresentados os testes realizados comparando a aplicação com uma única instância e com
múltiplas instâncias. Os resultados poderão ser apresentados em tabelas e gráficos simples,
destacando tempo médio de resposta, vazão e quantidade de falhas.
9.7 Relação com Computação Distribuída
Será feita uma ligação direta entre o experimento e os conceitos da disciplina, mostrando como a
aplicação demonstra comunicação entre serviços, paralelismo, escalabilidade e balanceamento de
carga.
•
•
•
•
•
•
•
•
5
9.8 Conclusão
A conclusão irá retomar o problema inicial e discutir como a arquitetura distribuída contribuiu para
melhorar o processamento de imagens em alta demanda. Também serão mencionadas limitações da
aplicação e possíveis melhorias futuras.
10. Tecnologias previstas
As tecnologias previstas para a aplicação são:
Python ou Node.js para desenvolvimento da API;
FastAPI caso a implementação seja feita em Python;
modelo YOLO leve ou inferência simulada para visão computacional;
Docker para containerização;
Docker Compose para orquestrar os serviços localmente;
Nginx como balanceador de carga;
Locust, k6 ou script personalizado para simulação de carga;
Postman ou navegador para testes manuais.
11. Escopo da implementação
Para manter o trabalho viável, o projeto não terá como objetivo criar um sistema completo de
fiscalização de trânsito. O cenário de trânsito inteligente será utilizado como motivação e contexto do
problema.
A aplicação prática será uma versão reduzida, focada em demonstrar o processamento distribuído de
imagens. Portanto, não serão implementadas funcionalidades complexas como leitura real de placas,
detecção precisa de avanço de sinal vermelho, integração com câmeras reais ou armazenamento
massivo de imagens.
O foco será demonstrar:
recebimento de imagens;
execução de inferência ou simulação de inferência;
balanceamento entre múltiplas instâncias;
testes de carga;
comparação de desempenho entre arquitetura centralizada e distribuída.
12. Resultado esperado
Espera-se demonstrar que a arquitetura distribuída apresenta melhor capacidade de processamento
em comparação com a arquitetura centralizada, especialmente quando a aplicação recebe muitas
requisições simultâneas.
Mesmo em um ambiente local e simplificado, o experimento deverá evidenciar que a adição de
múltiplas instâncias permite dividir a carga de trabalho, reduzir o tempo médio de resposta e aumentar
a quantidade de imagens processadas por segundo.
•
•
•
•
•
•
•
•
•
•
•
•
•
6
Além disso, o trabalho deverá mostrar que sistemas baseados em visão computacional, quando
aplicados a cenários de grande escala, dependem de soluções distribuídas para atingir desempenho,
disponibilidade e escalabilidade adequados.
13. Possível estrutura dos slides
A apresentação poderá ser organizada em aproximadamente oito slides:
Título, integrantes e tema do trabalho.
Problema central: processamento massivo de imagens em sistemas de trânsito inteligente.
Conceitos principais: computação distribuída, visão computacional e escalabilidade.
Arquitetura proposta: cliente, balanceador e múltiplas instâncias.
Aplicação desenvolvida: API de inferência de imagens.
Testes realizados: cenário centralizado versus cenário distribuído.
Resultados e análise de desempenho.
Conclusão e relação com Computação Distribuída.
14. Resumo da proposta
Este trabalho propõe o estudo e desenvolvimento de uma arquitetura distribuída para processamento
de imagens utilizando visão computacional. A aplicação será inspirada em sistemas inteligentes de
trânsito, nos quais diversas câmeras podem enviar imagens para análise automatizada.
A solução prática consistirá em uma API de inferência executada em múltiplas instâncias, com
requisições distribuídas por um balanceador de carga. A partir de testes simulando alta demanda, será
feita uma comparação entre uma arquitetura centralizada e uma arquitetura distribuída.
O objetivo é demonstrar, de forma prática e mensurável, como conceitos de Computação Distribuída,
como balanceamento de carga, escalabilidade horizontal, paralelismo e disponibilidade, podem ser
aplicados para melhorar o desempenho de aplicações modernas baseadas em inteligência artificial.