# Money

Money é um sistema de controle financeiro pessoal e de investimentos. Nele é possível cadastrar contas (corrente, poupança, cartão de crédito e investimento), registrar lançamentos e transferências entre elas e organizar um plano de contas.

Na parte de investimentos, o sistema permite cadastrar ativos (ações, FIIs, ETFs, BDRs e Fiagro), montar carteiras e registrar compras e vendas. Ele calcula o preço médio, mostra a posição da carteira, acompanha os proventos e ajuda na decisão dos próximos aportes com base no percentual planejado para cada ativo. As cotações, informações, proventos e documentos dos ativos são buscados em fontes públicas da internet, por isso algumas dessas atualizações podem parar de funcionar se os sites mudarem.

Para subir o sistema é preciso ter o Docker e o Docker Compose instalados. Depois de clonar o repositório, copie o arquivo .env.example para um arquivo chamado .env e preencha o campo DJANGO_SECRET_KEY com um texto longo e aleatório. Se for acessar o sistema de outro computador da rede, inclua o IP da máquina em DJANGO_ALLOWED_HOSTS.

Em seguida, dentro da pasta do projeto, execute o comando "docker compose up -d --build". Na primeira vez, crie o banco de dados com o comando "docker compose exec web python money/manage.py migrate" e crie o seu usuário administrador com o comando "docker compose exec web python money/manage.py createsuperuser".

Com tudo pronto, acesse http://localhost:8001 no navegador. A área administrativa fica em http://localhost:8001/admin e a API em http://localhost:8001/api. Para parar o sistema, execute "docker compose down".

Também é possível importar dados de uma planilha e, opcionalmente, de extratos no formato OFX, com o comando "sh upload.sh planilha.xlsx pasta_ofx". A planilha precisa seguir o formato esperado pelo sistema, com as abas Carteira, Aux e uma aba para cada ativo, e os nomes da carteira e das contas devem estar configurados no arquivo .env. O script roda fora do Docker, então antes é necessário instalar o Python 3.12 e as bibliotecas do arquivo requirements.txt.

Existe ainda o script clear.sh, que apaga o banco de dados e cria tudo novamente com os dados iniciais. Use com cuidado, pois as informações apagadas não podem ser recuperadas.
